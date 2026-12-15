"""Story-based grounded guidance orchestration engine (Phase 2 Hybrid RRF)."""

from __future__ import annotations

import time
from typing import Literal

from backend.app.database.schemas import GuidanceResponse, RetrievalExplanation
from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.security.safety_guard import screen_user_input
from backend.app.validation.corpus_validator import VerifiedCorpus


class StoryGuidanceEngine:
    """Executes safety screening, query understanding, hybrid RRF retrieval, and citation validation."""

    def __init__(self, corpus: VerifiedCorpus, prefer_transformer: bool = False) -> None:
        self.corpus = corpus
        self.retriever = HybridRetriever(corpus, prefer_transformer=prefer_transformer)

    def answer_problem(
        self,
        raw_query: str,
        language: Literal["en", "te", "hi"] = "en",
        mode: Literal["detailed", "concise", "story_only"] = "detailed",
        work_filter: str = "all",
    ) -> GuidanceResponse:
        """Run safety guard, query analysis, hybrid retrieval, cross-scripture check, and citation verification."""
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

        analysis = analyze_query(safety.sanitized_query)
        story_signals = self.retriever.retrieve_stories_with_signals(
            analysis=analysis,
            work_filter=work_filter,
            strategy="hybrid_rrf",
            top_k=3,
        )
        top_signal = story_signals[0] if story_signals else None

        if not self.retriever.has_sufficient_signal(analysis, top_signal):
            return GuidanceResponse(
                status="no_match",
                language=language,
                mode=mode,
                detected_themes=analysis.detected_themes,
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

        # Cross-scripture enrichment across Gita, Ramayana, Mahabharata, and Mahakavyas.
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
        citations_ok = self.corpus.validate_response_citations(
            story_id=top_story.story.story_id,
            verse_ids=all_cited_ids,
        )
        if not citations_ok:
            return GuidanceResponse(
                status="no_match",
                language=language,
                mode=mode,
                detected_themes=analysis.detected_themes,
                citations_verified=False,
                response_latency_ms=_elapsed_ms(started),
            )

        explanation = RetrievalExplanation(
            detected_language=analysis.detected_language,
            intent=analysis.intent,
            mentioned_characters=analysis.mentioned_characters,
            retrieval_strategy="hybrid_rrf",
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
            detected_themes=analysis.detected_themes or top_story.story.themes[:2],
            primary_story=top_story,
            supporting_verses=supporting_verses,
            additional_verses=additional_verses,
            cross_scripture_verses=cross_verses,
            explanation=explanation,
            requires_professional_note=safety.requires_professional_note,
            citations_verified=True,
            response_latency_ms=_elapsed_ms(started),
        )


def _elapsed_ms(start_perf: float) -> float:
    return round((time.perf_counter() - start_perf) * 1000.0, 2)
