"""Tests for corpus loading, schema validation, and citation integrity."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.validation.corpus_validator import load_and_validate_corpus


def test_real_phase1_corpus_validates_cleanly() -> None:
    corpus = load_and_validate_corpus()
    assert corpus.report.is_valid, f"Unexpected errors: {corpus.report.errors}"
    assert corpus.report.verse_count >= 60
    assert corpus.report.story_count >= 27
    gita_chapters = {int(v.section_number) for v in corpus.verses if v.work == "Bhagavad Gita"}
    assert gita_chapters == set(range(1, 19))
    from backend.app.retrieval.phase1_retriever import THEME_KEYWORDS
    story_themes = {t for s in corpus.stories for t in s.themes}
    assert set(THEME_KEYWORDS).issubset(story_themes)

    sources_path = Path("data/sources.json")
    sources = {
        s["source_id"]: s
        for s in json.loads(sources_path.read_text(encoding="utf-8"))["sources"]
    }
    for v in corpus.verses:
        assert v.source_id in sources, f"Unregistered source_id: {v.source_id}"
        assert sources[v.source_id].get("redistribution_permitted") is True
    assert corpus.get_verse("bg_02_047") is not None
    assert corpus.get_verse("vr_05_012_010") is not None
    assert corpus.get_verse("mb_03_297_001") is not None
    assert corpus.get_verse("km_kira_02_030") is not None
    assert corpus.validate_response_citations(
        "story_arjuna_despair_kurukshetra", ["bg_02_007", "bg_02_047"]
    )
    assert not corpus.validate_response_citations(
        "story_arjuna_despair_kurukshetra", ["bg_99_999"]
    )


def test_validator_catches_duplicate_ids_and_broken_story_refs(tmp_path: Path) -> None:
    gita_raw = Path("data/bhagavad_gita/gita_sample.jsonl").read_text(encoding="utf-8").splitlines()
    first_verse = json.loads(gita_raw[0])

    dup_file = tmp_path / "dup_verses.jsonl"
    dup_file.write_text(
        json.dumps(first_verse) + "\n" + json.dumps(first_verse) + "\n",
        encoding="utf-8",
    )

    bad_story = {
        "story_id": "story_bad_ref",
        "title": {"en": "T", "te": "టి", "hi": "टी"},
        "source_work": "Bhagavad Gita",
        "edition": "Seed",
        "section": "Ch 2",
        "supporting_verse_ids": ["non_existent_verse"],
        "characters": ["Arjuna"],
        "situation": {"en": "S", "te": "ఎస్", "hi": "एस"},
        "central_conflict": {"en": "C", "te": "సి", "hi": "सी"},
        "decisions_taken": {"en": "D", "te": "డి", "hi": "डी"},
        "consequences": {"en": "Q", "te": "క్యూ", "hi": "क्यू"},
        "themes": ["fear_of_failure"],
        "summary": {"en": "Sum", "te": "సమ్", "hi": "सम"},
        "traditional_interpretation": {"en": "TI", "te": "టిఐ", "hi": "टीआई"},
        "modern_applications": {"en": "MA", "te": "ఎంఏ", "hi": "एमए"},
        "practical_actions": {"en": ["A"], "te": ["ఎ"], "hi": ["अ"]},
        "reflection_question": {"en": "R?", "te": "ఆర్?", "hi": "आर?"},
        "is_fictional": False,
        "source_license": "CC-BY-4.0",
        "verification_status": "reviewed_phase1_seed",
        "reviewer": "Test",
    }
    bad_story_file = tmp_path / "bad_stories.jsonl"
    bad_story_file.write_text(json.dumps(bad_story) + "\n", encoding="utf-8")

    corpus = load_and_validate_corpus(
        verse_paths=[dup_file],
        stories_path=bad_story_file,
    )
    assert not corpus.report.is_valid
    assert any("Duplicate verse_id" in err for err in corpus.report.errors)
    assert any("unknown verse_ids" in err for err in corpus.report.errors)

