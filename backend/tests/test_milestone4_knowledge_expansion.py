"""Milestone 4 tests for expanded verified scripture corpus, stories, and Knowledge Graph."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.api.main import create_app
from backend.app.personalization.knowledge_graph import build_knowledge_graph
from backend.app.validation.corpus_validator import load_and_validate_corpus
from scripts.audit_corpus import run_audit


def test_milestone4_expanded_corpus_and_kg_integrity() -> None:
    report = run_audit()
    assert report["corpus_valid"] is True
    assert report["verse_count"] == 60
    assert report["story_count"] == 27
    assert report["gita_chapters_covered"] == 18
    assert report["ramayana_kandas_covered"] == 7
    assert len(report["mahakavyas_covered"]) == 5
    assert report["dangling_edges"] == 0
    assert report["missing_source_ids"] == []
    assert report["disallowed_source_ids"] == []
    assert report["knowledge_graph"]["total_nodes"] >= 155
    assert report["knowledge_graph"]["total_edges"] >= 775

    corpus = load_and_validate_corpus()
    # Newly added Parva 18, Gita core, and Raghuvamsha 1.2 verses present and non-fictional
    for vid in ("bg_02_014", "bg_02_050", "bg_03_008", "bg_06_026", "bg_12_015", "bg_16_002", "mb_03_313_116", "mb_18_005_049", "km_ragh_01_002"):
        assert corpus.get_verse(vid) is not None

    kg = build_knowledge_graph(corpus)
    assert "story:story_sabha_dharma_draupadi_courage" in kg.nodes
    assert "story:story_bharata_savitri_dharma_artha_kama" in kg.nodes


def test_milestone4_new_verses_and_stories_served_by_api() -> None:
    app = create_app()
    with TestClient(app) as client:
        v1 = client.get("/v1/verses/mb_18_005_049")
        assert v1.status_code == 200
        assert v1.json()["canonical_ref"] == "Mahabharata, Svargarohana Parva 18.5.49"

        v2 = client.get("/v1/verses/bg_02_014")
        assert v2.status_code == 200
        assert v2.json()["canonical_ref"] == "Bhagavad Gita 2.14"

        stories = client.get("/v1/stories").json()
        assert stories["total"] == 27
