"""Automated Phase 8 security verification tests."""

from __future__ import annotations

import logging
import re
from pathlib import Path

from backend.app.core.config import CONFIG
from backend.app.database.session_store import PrivacySessionStore
from backend.app.generation.rag_generator import GroundedRAGGenerator
from backend.app.security.rate_limiter import SlidingWindowRateLimiter
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus


def test_rate_limiter_blocks_burst_and_recovers_after_window() -> None:
    limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=10.0)
    assert limiter.allow_request("sess_1", now=100.0)[0] is True
    assert limiter.allow_request("sess_1", now=101.0)[0] is True
    assert limiter.allow_request("sess_1", now=102.0)[0] is True

    allowed, retry = limiter.allow_request("sess_1", now=103.0)
    assert allowed is False
    assert retry > 0.0

    # Different session stays isolated
    assert limiter.allow_request("sess_2", now=103.0)[0] is True
    # After window expires, sess_1 recovers
    assert limiter.allow_request("sess_1", now=111.0)[0] is True


def test_sqlite_sql_injection_and_zero_raw_problem_logging(tmp_path: Path, caplog) -> None:
    store = PrivacySessionStore(db_path=tmp_path / "sec.db")
    sess = store.create_ephemeral_session("en")
    sess = store.set_consent(sess, True)
    store.save_verse(sess, "bg_02_047")

    assert store.get_session("' OR '1'='1") is None
    assert store.get_session("'; DROP TABLE user_sessions; --") is None
    assert store.get_session(sess.session_id) is not None

    secret_problem = "UNIQUE_PRIVATE_FAMILY_PROBLEM_XYZ123 afraid of failure"
    with caplog.at_level(logging.DEBUG):
        engine = StoryGuidanceEngine(load_and_validate_corpus())
        resp = engine.answer_problem(secret_problem)
    assert resp.status == "ok"
    for record in caplog.records:
        assert "UNIQUE_PRIVATE_FAMILY_PROBLEM_XYZ123" not in record.getMessage()


def test_non_loopback_llm_endpoint_is_blocked() -> None:
    corpus = load_and_validate_corpus()
    gen = GroundedRAGGenerator(local_endpoint="https://external-unapproved.example.com/v1/chat")
    engine = StoryGuidanceEngine(corpus, generator=gen)
    resp = engine.answer_problem("I am afraid of failing my exam.")
    assert resp.generation_mode == "extractive_grounded"
    assert resp.used_fallback is True
    assert resp.fallback_reason == "endpoint_unavailable:ValueError"


def test_production_configs_and_no_hardcoded_secrets() -> None:
    root = CONFIG.data_dir.parent
    toml_txt = (root / ".streamlit" / "config.toml").read_text(encoding="utf-8")
    assert "enableXsrfProtection = true" in toml_txt
    assert "enableCORS = true" in toml_txt
    assert "maxUploadSize = 5" in toml_txt

    dockerfile_txt = (root / "deployment" / "Dockerfile").read_text(encoding="utf-8")
    assert "USER adhiuser" in dockerfile_txt
    assert "HEALTHCHECK" in dockerfile_txt

    req_txt = (root / "requirements.txt").read_text(encoding="utf-8")
    for pkg in ("streamlit", "fastapi", "uvicorn", "pydantic", "scikit-learn", "torch", "httpx"):
        assert pkg in req_txt, f"Missing required runtime package in requirements.txt: {pkg}"

    secret_re = re.compile(r"(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}|ghp_[A-Za-z0-9]{20,})")
    for path in root.rglob("*"):
        if not path.is_file() or any(part in path.parts for part in (".git", ".pytest_cache", "__pycache__")):
            continue
        if path.suffix in (".py", ".toml", ".yml", ".yaml", ".json", ".md"):
            content = path.read_text(encoding="utf-8", errors="ignore")
            assert not secret_re.search(content), f"Potential secret pattern in {path}"

