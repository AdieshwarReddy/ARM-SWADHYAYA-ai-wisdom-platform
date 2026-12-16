"""Story-based grounded RAG guidance orchestration engine (Phase 4)."""

from __future__ import annotations

import time
from typing import Literal, Optional

from backend.app.database.schemas import (
    ConversationTurn,
    GuidanceResponse,
    RetrievalExplanation,
)
from backend.app.generation.context_builder import build_grounded_context
from backend.app.generation.rag_generator import (
    GroundedRAGGenerator,
    build_extractive_narrative,
)
from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.security.safety_guard import screen_user_input
from backend.app.stories.conversation_manager import enrich_followup_analysis
from backend.app.validation.corpus_validator import VerifiedCorpus
from backend.app.validation.response_validator import validate_generated_output


class StoryGuidanceEngine:
    """Executes safety screening, follow-up analysis, hybrid retrieval, RAG synthesis, and validation."""

    def __init__(
        self,
        corpus: VerifiedCorpus,
        prefer_transformer: bool = False,
        generator: Optional[GroundedRAGGenerator] = None,
        use_reranker: bool = True,
    ) -> None:
        self.corpus = corpus
        self.retriever = HybridRetriever(corpus, prefer_transformer=prefer_transformer)
        self.generator = generator or GroundedRAGGenerator()
        self.use_reranker = use_reranker

    def answer_problem(
        self,
        raw_query: str,
        language: Literal["en", "te", "hi"] = "en",
        mode: Literal["detailed", "concise", "story_only", "research"] = "detailed",
        work_filter: str = "all",
        conversation_history: Optional[list[ConversationTurn]] = None,
    ) -> GuidanceResponse:
        """Run full RAG pipeline with strict post-generation citation & safety validation."""
        started = time.perf_counter()
        safety = screen_user_input(raw_query)

        if not safety.is_valid:
            return GuidanceResponse(
                status="invalid_input",
                language=language,
                mode=mode,
                error_key=safety.error_key,
                response_latency_ms=_elapsed_ms(started),
            )

        if safety.crisis_detected:
            return GuidanceResponse(
                status="crisis_priority",
                language=language,
                mode=mode,
                crisis_detected=True,
                requires_professional_note=True,
                response_latency_ms=_elapsed_ms(started),
            )

        history = conversation_history or []
        analysis, is_followup = enrich_followup_analysis(safety.sanitized_query, history)

        if analysis.requested_verse_refs:
            has_matching_verse = any(
                ref in v.canonical_ref or f"{v.section_number}.{v.verse_number}" == ref
                for ref in analysis.requested_verse_refs
                for v in self.corpus.verses
            )
            if not has_matching_verse:
                return GuidanceResponse(
                    status="no_match",
                    language=language,
                    mode=mode,
                    detected_themes=analysis.detected_themes,
                    error_key="unknown_verse_ref",
                    is_followup=is_followup,
                    requires_professional_note=safety.requires_professional_note,
                    citations_verified=True,
                    response_latency_ms=_elapsed_ms(started),
                )

        effective_strategy = (
            "hybrid_rrf_reranked"
            if (self.use_reranker and self.retriever.reranker_available)
            else "hybrid_rrf"
        )

        story_signals = self.retriever.retrieve_stories_with_signals(
            analysis=analysis,
            work_filter=work_filter,
            strategy=effective_strategy,
            top_k=3,
        )
        top_signal = story_signals[0] if story_signals else None

        if not self.retriever.has_sufficient_signal(analysis, top_signal):
            return GuidanceResponse(
                status="no_match",
                language=language,
                mode=mode,
                detected_themes=analysis.detected_themes,
                is_followup=is_followup,
                requires_professional_note=safety.requires_professional_note,
                response_latency_ms=_elapsed_ms(started),
            )

        assert top_signal is not None
        top_story = top_signal.retrieved
        supporting_verses = [
            v
            for vid in top_story.story.supporting_verse_ids
            if (v := self.corpus.get_verse(vid)) is not None
        ]
        supporting_ids = {v.verse_id for v in supporting_verses}

        additional_candidates = self.retriever.retrieve_verses(
            analysis=analysis,
            work_filter=work_filter,
            exclude_ids=supporting_ids,
            strategy="hybrid_rrf",
            top_k=2,
        )
        additional_verses = [item.verse for item in additional_candidates]

        cross_verses = []
        if work_filter == "all":
            candidate_works = [
                w
                for w in (
                    "Bhagavad Gita",
                    "Valmiki Ramayana",
                    "Mahabharata",
                    "Pancha Mahakavyas",
                )
                if w != top_story.story.source_work
            ]
            theme_set = set(analysis.detected_themes or top_story.story.themes)
            used_ids = supporting_ids | {v.verse_id for v in additional_verses}
            for other_work in candidate_works:
                cross_candidates = self.retriever.retrieve_verses(
                    analysis=analysis,
                    work_filter=other_work,
                    exclude_ids=used_ids,
                    strategy="hybrid_rrf",
                    top_k=1,
                )
                for cand in cross_candidates:
                    if theme_set.intersection(cand.verse.themes):
                        cross_verses.append(cand.verse)
                        used_ids.add(cand.verse.verse_id)
                        break
                if len(cross_verses) >= 2:
                    break

        all_cited_ids = [
            v.verse_id
            for v in [*supporting_verses, *additional_verses, *cross_verses]
        ]
        if not self.corpus.validate_response_citations(
            story_id=top_story.story.story_id,
            verse_ids=all_cited_ids,
        ):
            return GuidanceResponse(
                status="no_match",
                language=language,
                mode=mode,
                detected_themes=analysis.detected_themes,
                citations_verified=False,
                response_latency_ms=_elapsed_ms(started),
            )

        effective_themes = analysis.detected_themes or top_story.story.themes[:2]
        history_dicts = [
            {"role": t.role, "content": t.content} for t in history[-4:]
        ]
        grounded_ctx = build_grounded_context(
            user_query=safety.sanitized_query,
            language=language,
            mode=mode,
            primary_story=top_story,
            supporting_verses=supporting_verses,
            additional_verses=additional_verses,
            cross_scripture_verses=cross_verses,
            conversation_history=history_dicts,
        )
        draft = self.generator.generate(
            context=grounded_ctx,
            language=language,
            mode=mode,
            detected_themes=effective_themes,
            primary_story=top_story,
            supporting_verses=supporting_verses,
            is_followup=is_followup,
        )

        # Post-generation citation and safety validation; fall back safely if violated.
        out_check = validate_generated_output(
            generated_text=draft.narrative_text,
            allowed_canonical_refs=grounded_ctx.allowed_refs,
        )
        final_text = draft.narrative_text
        gen_mode = draft.generation_mode
        used_fallback = draft.used_fallback
        fallback_reason = draft.fallback_reason

        if not out_check.passed:
            final_text = build_extractive_narrative(
                language=language,
                mode=mode,
                detected_themes=effective_themes,
                primary_story=top_story,
                supporting_verses=supporting_verses,
                is_followup=is_followup,
            )
            gen_mode = "extractive_grounded"
            used_fallback = True
            fallback_reason = (
                "post_gen_citation_guard"
                if not out_check.citations_valid
                else "post_gen_safety_guard"
            )

        explanation = RetrievalExplanation(
            detected_language=analysis.detected_language,
            intent=analysis.intent,
            mentioned_characters=analysis.mentioned_characters,
            retrieval_strategy=effective_strategy,
            semantic_backend=self.retriever.semantic_backend_name,
            bm25_rank=top_signal.bm25_rank,
            semantic_rank=top_signal.semantic_rank,
            tfidf_rank=top_signal.tfidf_rank,
            theme_overlap_count=top_signal.theme_overlap_count,
            character_matched=top_signal.character_matched,
            rrf_score=top_story.score,
        )

        return GuidanceResponse(
            status="ok",
            language=language,
            mode=mode,
            detected_themes=effective_themes,
            primary_story=top_story,
            supporting_verses=supporting_verses,
            additional_verses=additional_verses,
            cross_scripture_verses=cross_verses,
            explanation=explanation,
            generated_synthesis=final_text,
            generation_mode=gen_mode,  # type: ignore[arg-type]
            used_fallback=used_fallback,
            fallback_reason=fallback_reason,
            safety_output_passed=out_check.passed,
            is_followup=is_followup,
            requires_professional_note=safety.requires_professional_note,
            citations_verified=True,
            response_latency_ms=_elapsed_ms(started),
        )


def _elapsed_ms(start_perf: float) -> float:
    return round((time.perf_counter() - start_perf) * 1000.0, 2)
