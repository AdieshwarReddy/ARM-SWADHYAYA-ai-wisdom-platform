"""Tests for Phase 9 FastAPI endpoints, caching, circuit breaker, and load-test artifacts."""

from __future__ import annotations

import base64
import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.api.resilience import CircuitBreaker, PublicTTLCache
from backend.app.core.config import CONFIG


def test_public_ttl_cache_and_circuit_breaker() -> None:
    cache = PublicTTLCache(max_items=2, ttl_seconds=10.0)
    cache.set("k1", {"v": 1}, now=100.0)
    cache.set("k2", {"v": 2}, now=100.0)
    assert cache.get("k1", now=101.0) == {"v": 1}
    # Adding k3 evicts LRU (k2)
    cache.set("k3", {"v": 3}, now=102.0)
    assert cache.get("k2", now=103.0) is None
    # Expired entry returns None
    assert cache.get("k1", now=115.0) is None

    cb = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=15.0)
    assert cb.allow(now=10.0) is True
    cb.record_failure(now=10.0)
    assert cb.state == "closed"
    cb.record_failure(now=11.0)
    assert cb.state == "open"
    assert cb.allow(now=12.0) is False
    assert cb.allow(now=30.0) is True
    assert cb.state == "half_open"
    cb.record_success()
    assert cb.state == "closed"


def test_fastapi_endpoints_cache_headers_and_privacy_isolation() -> None:
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        ready = client.get("/ready")
        assert ready.status_code == 200
        assert ready.json()["verses"] >= 60

        v_resp = client.get("/v1/verses?work=Bhagavad%20Gita")
        assert v_resp.status_code == 200
        assert "public" in v_resp.headers.get("cache-control", "")
        assert v_resp.headers.get("x-content-type-options") == "nosniff"
        assert v_resp.headers.get("x-frame-options") == "DENY"

        single = client.get("/v1/verses/bg_02_047")
        assert single.status_code == 200
        assert single.json()["canonical_ref"] == "Bhagavad Gita 2.47"

        assert client.get("/v1/stories").status_code == 200
        assert client.get("/v1/daily").status_code == 200

        g_resp = client.post(
            "/v1/guidance",
            json={
                "query": "I am afraid of failing my job interview.",
                "language": "en",
                "mode": "concise",
            },
            headers={"X-Session-Token": "test_api_sess_001"},
        )
        assert g_resp.status_code == 200
        assert g_resp.headers.get("cache-control") == "private, no-store"
        body = g_resp.json()
        assert body["status"] == "ok"
        assert body["citations_verified"] is True


def test_local_load_test_results_recorded() -> None:
    res_path = CONFIG.data_dir.parent / "load_testing" / "local_load_test_results.json"
    assert res_path.exists()
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["post_burst_recovery_ok"] is True
    concurrencies = {t["concurrency"] for t in data["tiers"]}
    assert concurrencies == {10, 100, 500}


def test_p0_fixes_and_extended_react_api_endpoints() -> None:
    with TestClient(app) as client:
        # Unknown canonical verse reference must return honest no_match + unknown_verse_ref
        unk = client.post(
            "/v1/guidance",
            json={"query": "Explain Bhagavad Gita 99.99 verse in detail.", "language": "en"},
        )
        assert unk.status_code == 200
        assert unk.json()["status"] == "no_match"
        assert unk.json()["error_key"] == "unknown_verse_ref"

        # Characters, flashcards, quizzes, sources, and privacy-safe admin telemetry
        chars = client.get("/v1/characters")
        assert chars.status_code == 200 and chars.json()["total"] >= 12
        assert client.get("/v1/learning/flashcards?track=philosophical").status_code == 200
        assert client.get("/v1/learning/quiz?lang=te").status_code == 200
        assert client.get("/v1/sources").status_code == 200

        # Base64 document sanitizer endpoint
        doc_b64 = base64.b64encode(b"I feel anxious about exams.").decode("ascii")
        doc_ok = client.post(
            "/v1/multimodal/document",
            json={"filename": "notes.txt", "content_base64": doc_b64},
        )
        assert doc_ok.status_code == 200 and doc_ok.json()["ok"] is True

        # Anonymous session lifecycle + explicit delete (zero private leakage in telemetry)
        sess = client.post("/v1/session/create", json={"language": "en"}).json()
        sid = sess["session_id"]
        assert client.post(f"/v1/session/{sid}/consent", json={"granted": False}).status_code == 200
        assert client.post(
            f"/v1/session/{sid}/bookmark",
            json={"kind": "story", "item_id": "story_arjuna_despair_kurukshetra", "action": "add"},
        ).status_code == 200
        assert client.delete(f"/v1/session/{sid}").status_code == 200
        assert client.get(f"/v1/session/{sid}").status_code == 404

        assert client.post("/v1/feedback", json={"helpful": True}).json()["recorded"] is True
        telem = client.get("/v1/admin/telemetry").json()
        assert telem["cost_inr"] == 0
        assert telem["corpus"]["verses"] >= 60

        # Built React + Tailwind bundle mounted at /app/
        react_root = client.get("/app/")
        assert react_root.status_code == 200
        assert "ARM SWADHYAYA AI" in react_root.text
        assert client.get("/app/assets/hero-temple-light.jpg").status_code == 200

