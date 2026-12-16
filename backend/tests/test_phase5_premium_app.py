"""Tests for Phase 5 Daily Wisdom, Character Explorer, Journal, Learning, and all UI pages."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from backend.app.database.session_store import PrivacySessionStore
from backend.app.personalization.character_explorer import build_character_profiles
from backend.app.personalization.daily_wisdom import (
    build_offline_corpus_bundle,
    format_shareable_wisdom_card,
    get_daily_wisdom,
)
from backend.app.personalization.learning_engine import (
    build_flashcards,
    build_verified_quiz,
)
from backend.app.validation.corpus_validator import load_and_validate_corpus


def test_daily_wisdom_and_offline_bundle() -> None:
    corpus = load_and_validate_corpus()
    d1 = get_daily_wisdom(corpus, target_date=date(2026, 12, 15))
    d2 = get_daily_wisdom(corpus, target_date=date(2026, 12, 15))
    assert d1 is not None and d2 is not None
    assert d1.verse.verse_id == d2.verse.verse_id

    card = format_shareable_wisdom_card(d1, "en")
    assert d1.verse.canonical_ref in card
    assert "ADHI TATTVA" in card

    offline = json.loads(build_offline_corpus_bundle(corpus))
    assert len(offline["verses"]) == corpus.report.verse_count
    assert len(offline["stories"]) == corpus.report.story_count


def test_character_explorer_and_learning_modules() -> None:
    corpus = load_and_validate_corpus()
    profiles = build_character_profiles(corpus)
    for expected in (
        "Krishna",
        "Rama",
        "Arjuna",
        "Sita",
        "Hanuman",
        "Lakshmana",
        "Bhishma",
        "Vidura",
        "Karna",
        "Draupadi",
        "Nala",
        "Damayanti",
    ):
        assert expected in profiles
        assert len(profiles[expected].stories) >= 1
        assert len(profiles[expected].verses) >= 1

    all_cards = build_flashcards(corpus, track="all")
    phil_cards = build_flashcards(corpus, track="philosophical")
    assert len(all_cards) == corpus.report.verse_count
    assert 1 <= len(phil_cards) < len(all_cards)

    for lang in ("en", "te", "hi"):
        quiz = build_verified_quiz(corpus, lang=lang)
        assert len(quiz) >= 4
        for q in quiz:
            assert 0 <= q.correct_index < len(q.options)


def test_journal_categories_and_quiz_score_storage(tmp_path: Path) -> None:
    store = PrivacySessionStore(db_path=tmp_path / "journal.db")
    sess = store.create_ephemeral_session("en")
    sess = store.add_reflection(
        sess,
        note="Grateful for steady focus today.",
        themes=["karma_dharma"],
        category="gratitude",
    )
    sess = store.record_quiz_score(sess, score=4, total=5)
    assert sess.reflections[0].category == "gratitude"
    assert sess.quiz_scores[-1]["score"] == 4


def test_all_nine_streamlit_screens_render_without_errors() -> None:
    at = AppTest.from_file("streamlit_app/app.py")
    at.run(timeout=15)
    assert not at.exception

    # Toggle dark mode, large text, and Telugu across every screen
    at.sidebar.selectbox[0].set_value("te")
    at.sidebar.radio[0].set_value("dark")
    at.sidebar.checkbox[0].set_value(True)
    at.run(timeout=15)
    assert not at.exception

    for screen in (
        "ask",
        "daily",
        "library",
        "stories",
        "characters",
        "journal",
        "learning",
        "saved",
        "about",
    ):
        at.sidebar.radio[1].set_value(screen).run(timeout=15)
        assert not at.exception, f"Exception on screen '{screen}': {at.exception}"


def test_warm_ivory_light_mode_enforces_psychological_palette_and_contrast() -> None:
    cfg = Path(".streamlit/config.toml").read_text(encoding="utf-8")
    assert 'base = "light"' in cfg
    assert 'backgroundColor = "#FAF6EE"' in cfg

    at = AppTest.from_file("streamlit_app/app.py")
    at.run(timeout=15)
    assert not at.exception
    rendered_html = "\n".join(md.value for md in at.markdown)
    assert "#FAF6EE" in rendered_html
    assert "#FFFDF9" in rendered_html
    assert "#142B4D" in rendered_html
    assert "#C8611A" in rendered_html
    assert "#EDE6D8" in rendered_html
    assert "stMainMenuPopover" in rendered_html
    assert "color-scheme: light" in rendered_html

