"""Multi-turn conversational follow-up resolution for ADHI TATTVA."""

from __future__ import annotations

import re

from backend.app.database.schemas import ConversationTurn
from backend.app.retrieval.query_understanding import QueryAnalysis, analyze_query

_FOLLOWUP_CUES_RE = re.compile(
    r"\b(more|explain|elaborate|meaning|practically|practice|apply|another|follow\s*up|"
    r"that\s+story|this\s+verse|this\s+shloka|why\s+did|based\s+on\s+this|every\s+morning|"
    r"what\s+should\s+i\s+practice|how\s+can\s+i\s+apply)\b|"
    r"(మరింత|వివరించండి|అర్థం|ఆ\s+కథ|ఈ\s+శ్లోకం|అందులో|దీని\s*ఆధారంగా)|"
    r"(और\s+बताएँ|विस्तार|अर्थ|उस\s+कथा|इस\s+श्लोक|क्यों|इसके\s+आधार\s+पर)",
    re.IGNORECASE,
)


def is_followup_query(raw_query: str, history: list[ConversationTurn]) -> bool:
    """Detect whether the user is continuing an active conversation turn."""
    if not history:
        return False
    cleaned = (raw_query or "").strip()
    if _FOLLOWUP_CUES_RE.search(cleaned):
        return True
    # Very short questions (< 6 words) right after an answer are likely follow-ups.
    return len(cleaned.split()) <= 5


def enrich_followup_analysis(
    raw_query: str,
    history: list[ConversationTurn],
) -> tuple[QueryAnalysis, bool]:
    """Analyze the current query and carry forward prior themes/characters on follow-ups."""
    base = analyze_query(raw_query)
    followup = is_followup_query(raw_query, history)
    if not followup or not history:
        return base, False

    last_turn = history[-1]
    merged_themes = list(base.detected_themes)
    for t in last_turn.themes:
        if t not in merged_themes:
            merged_themes.append(t)

    merged_query = base.normalized_query
    if not base.detected_themes and not base.mentioned_characters and last_turn.story_id:
        merged_query = f"{base.normalized_query} ({last_turn.story_id.replace('_', ' ')})"

    enriched = QueryAnalysis(
        normalized_query=merged_query,
        detected_language=base.detected_language,
        intent=base.intent,
        detected_themes=merged_themes[:4],
        mentioned_characters=base.mentioned_characters,
    )
    return enriched, True

