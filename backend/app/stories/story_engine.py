"""Story-based grounded guidance orchestration engine."""

from __future__ import annotations

import time
from typing import Literal

from backend.app.database.schemas import GuidanceResponse
from backend.app.retrieval.phase1_retriever import (
    Phase1Retriever,
    classify_problem_themes,
)
from backend.app.security.safety_guard import screen_user_input
from backend.app.validation.corpus_validator import VerifiedCorpus


class StoryGuidanceEngine:
    """Executes the Phase 1 workflow from user situation to citation-verified guidance."""

    def __init__(self, corpus: VerifiedCorpus) -> None:
        self.corpus = corpus
        self.retriever = Phase1Retriever(corpus)

    def answer_problem(
        self,
        raw_query: str,
        language: Literal["en", "te", "hi"] = "en",
        mode: Literal["detailed", "concise", "story_only"] = "detailed",
        work_filter: str = "all",
    ) -> GuidanceResponse:
        """Run safety screening, theme detection, retrieval, and citation validation."""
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

        query = safety.sanitized_query
        themes = classify_problem_themes(query)
        story_candidates = self.retriever.retrieve_stories(
            query=query,
            detected_themes=themes,
            work_filter=work_filter,
            top_k=3,
        )
        top_story = story_candidates[0] if story_candidates else None

        if not self.retriever.has_sufficient_signal(themes, top_story):
            return GuidanceResponse(
                status="no_match",
                language=language,
                mode=mode,
                detected_themes=themes,
                requires_professional_note=safety.requires_professional_note,
                response_latency_ms=_elapsed_ms(started),
            )

        assert top_story is not None
        supporting_verses = [
            v
            for vid in top_story.story.supporting_verse_ids
            if (v := self.corpus.get_verse(vid)) is not None
        ]
        supporting_ids = {v.verse_id for v in supporting_verses}

        additional_candidates = self.retriever.retrieve_verses(
            query=query,
            detected_themes=themes,
            work_filter=work_filter,
            exclude_ids=supporting_ids,
            top_k=2,
        )
        additional_verses = [item.verse for item in additional_candidates if item.score > 0.03]

        all_cited_ids = [v.verse_id for v in [*supporting_verses, *additional_verses]]
        citations_ok = self.corpus.validate_response_citations(
            story_id=top_story.story.story_id,
            verse_ids=all_cited_ids,
        )
        if not citations_ok:
            return GuidanceResponse(
                status="no_match",
                language=language,
                mode=mode,
                detected_themes=themes,
                citations_verified=False,
                response_latency_ms=_elapsed_ms(started),
            )

        return GuidanceResponse(
            status="ok",
            language=language,
            mode=mode,
            detected_themes=themes or top_story.story.themes[:2],
            primary_story=top_story,
            supporting_verses=supporting_verses,
            additional_verses=additional_verses,
            requires_professional_note=safety.requires_professional_note,
            citations_verified=True,
            response_latency_ms=_elapsed_ms(started),
        )


def _elapsed_ms(start_perf: float) -> float:
    return round((time.perf_counter() - start_perf) * 1000.0, 2)

