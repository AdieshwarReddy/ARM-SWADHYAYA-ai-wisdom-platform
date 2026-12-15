"""Deterministic Daily Shloka and Daily Story selector grounded in verified corpus."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from typing import Optional

from backend.app.database.schemas import StoryRecord, VerseRecord
from backend.app.validation.corpus_validator import VerifiedCorpus


@dataclass(frozen=True)
class DailyWisdomBundle:
    """Verified daily verse, accompanying story, and safe shareable card text."""

    day_iso: str
    verse: VerseRecord
    story: Optional[StoryRecord]


def get_daily_wisdom(
    corpus: VerifiedCorpus, target_date: Optional[date] = None
) -> Optional[DailyWisdomBundle]:
    """Select a deterministic verified verse and matching story for the calendar day."""
    if not corpus.verses:
        return None
    day = target_date or date.today()
    ordinal = day.toordinal()
    verse = corpus.verses[ordinal % len(corpus.verses)]

    story: Optional[StoryRecord] = None
    if verse.related_story_ids:
        story = corpus.get_story(verse.related_story_ids[0])
    if story is None and corpus.stories:
        story = corpus.stories[ordinal % len(corpus.stories)]

    return DailyWisdomBundle(
        day_iso=day.isoformat(),
        verse=verse,
        story=story,
    )


def format_shareable_wisdom_card(bundle: DailyWisdomBundle, lang: str) -> str:
    """Format a safe shareable wisdom card containing zero private user data."""
    meaning = getattr(bundle.verse.meanings, lang, bundle.verse.meanings.en)
    practical = getattr(
        bundle.verse.practical_application, lang, bundle.verse.practical_application.en
    )
    lines = [
        f"ADHI TATTVA — Daily Wisdom ({bundle.day_iso})",
        f"[{bundle.verse.canonical_ref}]",
        "",
        bundle.verse.sanskrit_devanagari,
        bundle.verse.transliteration_iast,
        "",
        f"Meaning: {meaning}",
        f"Practice: {practical}",
        "",
        f"Source License: {bundle.verse.license}",
    ]
    return "\n".join(lines)


def build_offline_corpus_bundle(corpus: VerifiedCorpus) -> str:
    """Export public verified scriptures and stories for offline study (no user PII)."""
    payload = {
        "app": "ADHI TATTVA",
        "exported_on": date.today().isoformat(),
        "license_notice": "Scriptural texts retain their documented Public Domain / CC-BY-4.0 licenses.",
        "verses": [v.model_dump() for v in corpus.verses],
        "stories": [s.model_dump() for s in corpus.stories],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)
