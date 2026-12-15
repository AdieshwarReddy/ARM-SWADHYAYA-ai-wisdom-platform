"""Tests for Section 16 Wisdom Knowledge Graph construction, SVG rendering, and API endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.personalization.knowledge_graph import (
    build_knowledge_graph,
    render_knowledge_graph_svg,
)
from backend.app.validation.corpus_validator import load_and_validate_corpus


def test_knowledge_graph_integrity_and_relationships() -> None:
    corpus = load_and_validate_corpus()
    kg = build_knowledge_graph(corpus)
    summary = kg.summary()

    for required_type in ("scripture", "story", "verse", "character", "theme", "concept"):
        assert summary["node_counts"].get(required_type, 0) >= 1

    # Verify zero dangling edges
    for edge in kg.edges:
        assert edge.source in kg.nodes
        assert edge.target in kg.nodes

    # Verify Krishna neighborhood & cross-work bridges
    nb = kg.neighborhood("char:krishna", max_edges=25)
    assert nb["center"] is not None
    assert nb["center"]["label"] == "Krishna"
    assert len(nb["edges"]) >= 5

    bridges = kg.cross_work_bridges("fear_of_failure")
    works = {b["work"] for b in bridges if b["work"]}
    assert len(works) >= 2

    svg_light = render_knowledge_graph_svg(nb, dark_mode=False)
    svg_dark = render_knowledge_graph_svg(nb, dark_mode=True)
    assert "<svg" in svg_light and "Krishna" in svg_light
    assert "<svg" in svg_dark


def test_knowledge_graph_api_endpoints_cached_publicly() -> None:
    with TestClient(app) as client:
        ov = client.get("/v1/graph?node_type=concept")
        assert ov.status_code == 200
        assert "public" in ov.headers.get("cache-control", "")
        data = ov.json()
        assert data["summary"]["total_nodes"] >= 90
        assert len(data["nodes"]) >= 5

        nb = client.get("/v1/graph/neighborhood/char:sita")
        assert nb.status_code == 200
        assert nb.json()["center"]["label"] == "Sita"
        assert len(nb.json()["edges"]) >= 1

        missing = client.get("/v1/graph/neighborhood/char:does_not_exist")
        assert missing.status_code == 404

