"""Milestone 9 tests for Roman Telugu/Hinglish expansion, cross-scripture compare, and PWA privacy."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.core.config import CONFIG
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus


def test_roman_telugu_and_hinglish_retrieval() -> None:
    q_te = analyze_query("naaku bhayam ga undi udyogam ravatam ledu")
    assert q_te.roman_indic_expanded is True
    assert "fear_of_failure" in q_te.detected_themes
    assert "career_confusion" in q_te.detected_themes

    q_hi = analyze_query("mujhe pariksha ka dar lag raha hai aur gussa bhi aata hai")
    assert q_hi.roman_indic_expanded is True
    assert "fear_of_failure" in q_hi.detected_themes
    assert "anger" in q_hi.detected_themes

    engine = StoryGuidanceEngine(load_and_validate_corpus())
    res_te = engine.answer_problem("naaku exam bhayam ga undi", language="te")
    assert res_te.status == "ok" and res_te.citations_verified is True

    res_hi = engine.answer_problem("mujhe gussa aur naukri ki chinta hai", language="hi")
    assert res_hi.status == "ok" and res_hi.citations_verified is True


def test_cross_scripture_research_and_offline_pwa_privacy() -> None:
    with TestClient(app) as client:
        resp = client.get("/v1/research/cross-scripture?theme=fear_of_failure")
        assert resp.status_code == 200
        assert "public" in resp.headers.get("cache-control", "")
        data = resp.json()
        assert data["theme"] == "fear_of_failure"
        assert len(data["stories_by_work"]) >= 2

        quiz = client.get("/v1/learning/quiz?lang=en")
        assert quiz.status_code == 200 and quiz.json()["total"] >= 4
        assert all(q["explanation"] and q["canonical_ref"] for q in quiz.json()["items"])

    sw_txt = (CONFIG.data_dir.parent / "frontend" / "sw.js").read_text(encoding="utf-8")
    for blocked in ("/v1/guidance", "/v1/session", "/v1/multimodal", "/v1/admin"):
        assert blocked in sw_txt
    assert "/v1/verses" in sw_txt
    assert "/v1/offline-bundle" in sw_txt
