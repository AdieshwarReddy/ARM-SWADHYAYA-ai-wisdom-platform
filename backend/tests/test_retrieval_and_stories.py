"""Tests for multilingual retrieval, story guidance engine, and Streamlit UI."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus


def _engine() -> StoryGuidanceEngine:
    return StoryGuidanceEngine(load_and_validate_corpus())


def test_english_interview_fear_retrieves_grounded_story_and_citations() -> None:
    engine = _engine()
    resp = engine.answer_problem(
        "I am preparing for interviews, but I am afraid that I will fail. Everyone around me is getting jobs.",
        language="en",
        mode="detailed",
    )
    assert resp.status == "ok"
    assert resp.citations_verified is True
    assert resp.primary_story is not None
    assert "fear_of_failure" in resp.detected_themes
    assert len(resp.supporting_verses) >= 1
    assert resp.primary_story.story.story_id in (
        "story_arjuna_despair_kurukshetra",
        "story_hanuman_anirveda_lanka",
    )


def test_telugu_anger_query_retrieves_krodha_story() -> None:
    engine = _engine()
    resp = engine.answer_problem(
        "కుటుంబ చర్చల్లో నాకు త్వరగా కోపం వస్తోంది, తర్వాత బాధపడేలా మాట్లాడుతున్నాను.",
        language="te",
        mode="concise",
    )
    assert resp.status == "ok"
    assert resp.primary_story is not None
    assert resp.primary_story.story.story_id == "story_krodha_chain_gita"
    assert "anger" in resp.detected_themes


def test_hindi_restless_mind_query_retrieves_abhyasa_story() -> None:
    engine = _engine()
    resp = engine.answer_problem(
        "पढ़ाई करते समय मेरा मन भटकता रहता है और मैं हर काम टालता रहता हूँ।",
        language="hi",
        mode="detailed",
    )
    assert resp.status == "ok"
    assert resp.primary_story is not None
    assert resp.primary_story.story.story_id == "story_arjuna_restless_mind_abhyasa"


def test_ramayana_filter_restricts_results_to_valmiki_ramayana() -> None:
    engine = _engine()
    resp = engine.answer_problem(
        "I keep failing my exams and feel like giving up.",
        language="en",
        work_filter="Valmiki Ramayana",
    )
    assert resp.status == "ok"
    assert resp.primary_story is not None
    assert resp.primary_story.story.source_work == "Valmiki Ramayana"


def test_streamlit_app_renders_and_processes_user_query() -> None:
    at = AppTest.from_file("streamlit_app/app.py")
    at.run(timeout=15)
    assert not at.exception
    assert len(at.text_area) == 1
    query = "I am afraid of failing my upcoming interview and keep comparing myself to peers."
    at.text_area[0].set_value(query)
    submit_btn = next(b for b in at.button if "Guidance" in b.label)
    submit_btn.click()
    at.run(timeout=15)
    assert not at.exception

    # Verify privacy-safe copy/share card excludes private query, and feedback + regenerate work
    assert any("Bhagavad Gita" in c.value and query not in c.value for c in at.code)
    helpful_btn = next(b for b in at.button if "Helpful" in b.label)
    helpful_btn.click()
    at.run(timeout=15)
    assert not at.exception
    assert len(at.session_state["quality_feedback"]) == 1
    assert at.session_state["quality_feedback"][0]["rating"] == "helpful"

    regen_btn = next(b for b in at.button if "Regenerate" in b.label)
    regen_btn.click()
    at.run(timeout=15)
    assert not at.exception

