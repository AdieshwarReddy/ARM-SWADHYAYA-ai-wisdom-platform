"""Verified Scripture Library collection metadata and honest completeness metrics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from backend.app.retrieval.hybrid_retriever import _matches_work_filter
from backend.app.validation.corpus_validator import VerifiedCorpus


@dataclass(frozen=True)
class CollectionSpec:
    """Static scholarly attribution and canonical expected totals."""

    key: str
    title: str
    attribution: str
    edition_note: str
    description: str
    expected_sections_total: int
    section_label: str
    expected_verses_total: Optional[int]
    license: str


_COLLECTION_SPECS: tuple[CollectionSpec, ...] = (
    CollectionSpec(
        key="Bhagavad Gita",
        title="Bhagavad Gita",
        attribution="Sage Vyasa (Mahabharata Bhishma Parva)",
        edition_note="Telang (1882) / Arnold (1885) Public Domain + CC-BY-4.0 Seed Meanings",
        description="Dialogue between Arjuna and Krishna on duty, equanimity, action, and self-knowledge across 18 chapters.",
        expected_sections_total=18,
        section_label="Chapters",
        expected_verses_total=700,
        license="Public Domain + CC-BY-4.0",
    ),
    CollectionSpec(
        key="Valmiki Ramayana",
        title="Valmiki Ramayana",
        attribution="Sage Valmiki",
        edition_note="Griffith (1874) Public Domain + CC-BY-4.0 Seed Meanings",
        description="Itihasa epic tracing dharma, devotion, endurance, and counsel across seven traditional Kandas.",
        expected_sections_total=7,
        section_label="Kandas",
        expected_verses_total=None,
        license="Public Domain + CC-BY-4.0",
    ),
    CollectionSpec(
        key="Mahabharata",
        title="Mahabharata",
        attribution="Sage Vyasa",
        edition_note="Kisari Mohan Ganguli (1896) Public Domain + CC-BY-4.0 Seed Meanings",
        description="Vast eighteen-Parva epic examining ethics, resilience, statesmanship, consequences, and moksha.",
        expected_sections_total=18,
        section_label="Parvas",
        expected_verses_total=None,
        license="Public Domain + CC-BY-4.0",
    ),
    CollectionSpec(
        key="Pancha Mahakavyas",
        title="Sanskrit Pancha Mahakavyas",
        attribution="Kalidasa, Bharavi, Magha, Sriharsha",
        edition_note="Public Domain Mahakavya selections + CC-BY-4.0 Seed Meanings",
        description="Classical poetic canon: Raghuvamsha, Kumarasambhava, Kiratarjuniya, Shishupala Vadha, and Naishadha Charita.",
        expected_sections_total=5,
        section_label="Works",
        expected_verses_total=None,
        license="Public Domain + CC-BY-4.0",
    ),
)


def build_library_collections(corpus: VerifiedCorpus) -> list[dict[str, Any]]:
    """Build factual per-collection counts and honest partial-corpus completeness info."""
    collections: list[dict[str, Any]] = []
    for spec in _COLLECTION_SPECS:
        verses = [
            v
            for v in corpus.verses
            if _matches_work_filter(v.work, v.work_category, spec.key)
        ]
        stories = [
            s
            for s in corpus.stories
            if _matches_work_filter(s.source_work, None, spec.key)
        ]
        sections_seen: dict[str, dict[str, Any]] = {}
        for v in verses:
            sec_key = v.section_name or v.section_number
            entry = sections_seen.setdefault(
                sec_key,
                {
                    "section_number": v.section_number,
                    "section_name": v.section_name,
                    "verse_count": 0,
                },
            )
            entry["verse_count"] += 1

        pct: Optional[float] = None
        if spec.expected_verses_total:
            pct = round((len(verses) / spec.expected_verses_total) * 100.0, 1)

        collections.append(
            {
                "key": spec.key,
                "title": spec.title,
                "attribution": spec.attribution,
                "edition_note": spec.edition_note,
                "description": spec.description,
                "section_label": spec.section_label,
                "expected_sections_total": spec.expected_sections_total,
                "covered_sections_count": len(sections_seen),
                "sections": list(sections_seen.values()),
                "verified_verses": len(verses),
                "expected_verses_total": spec.expected_verses_total,
                "completeness_pct": pct,
                "verified_stories": len(stories),
                "languages": ["sa", "en", "te", "hi"],
                "license": spec.license,
                "verification_status": (
                    "complete"
                    if spec.expected_verses_total and len(verses) >= spec.expected_verses_total
                    else "partial_starter_corpus"
                ),
            }
        )
    return collections
