"""Milestone 7 tests for SQLite at-rest encryption, upload caps, security headers, and chunking."""

from __future__ import annotations

import base64
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.database.session_store import PrivacySessionStore


def test_consented_sqlite_session_is_encrypted_at_rest(tmp_path: Path) -> None:
    db_file = tmp_path / "encrypted_sessions.db"
    store = PrivacySessionStore(db_path=db_file)
    secret_note = "PRIVATE_SENSITIVE_JOURNAL_PROBLEM_98765"

    sess = store.create_ephemeral_session("en")
    sess = store.add_reflection(sess, secret_note, ["anxiety_overthinking"])
    # Ephemeral default must leave zero DB or key files on disk
    assert not db_file.exists()
    assert not (tmp_path / ".session_fernet.key").exists()

    sess = store.set_consent(sess, True)
    assert db_file.exists()
    assert (tmp_path / ".session_fernet.key").exists()

    with closing(sqlite3.connect(str(db_file))) as conn:
        raw_payload = conn.execute(
            "SELECT payload_json FROM user_sessions WHERE session_id = ?",
            (sess.session_id,),
        ).fetchone()[0]
    assert raw_payload.startswith("ENC1:")
    assert secret_note not in raw_payload

    reloaded = PrivacySessionStore(db_path=db_file).get_session(sess.session_id)
    assert reloaded is not None
    assert reloaded.reflections[0].note == secret_note

    # Corrupt ciphertext -> safely returns None rather than raising InvalidToken
    with closing(sqlite3.connect(str(db_file))) as conn:
        conn.execute(
            "UPDATE user_sessions SET payload_json = ? WHERE session_id = ?",
            ("ENC1:tampered_invalid_ciphertext", sess.session_id),
        )
        conn.commit()
    assert PrivacySessionStore(db_path=db_file).get_session(sess.session_id) is None

    # Revoking consent purges persisted record cleanly
    store.set_consent(sess, False)
    assert store.get_session(sess.session_id) is not None
    with closing(sqlite3.connect(str(db_file))) as conn:
        row = conn.execute(
            "SELECT payload_json FROM user_sessions WHERE session_id = ?",
            (sess.session_id,),
        ).fetchone()
    assert row is None


def test_api_security_headers_upload_caps_and_encryption_telemetry() -> None:
    with TestClient(app) as client:
        h = client.get("/health")
        assert h.status_code == 200
        assert h.headers.get("referrer-policy") == "no-referrer"
        assert "geolocation=()" in h.headers.get("permissions-policy", "")
        assert h.headers.get("x-content-type-options") == "nosniff"
        assert h.headers.get("x-frame-options") == "DENY"

        telem = client.get("/v1/admin/telemetry").json()
        assert telem["runtime"]["session_encryption_at_rest"] == "fernet_aes128_hmac_sha256"

        # > 5 MB decoded upload must be rejected cleanly with HTTP 413
        oversized = base64.b64encode(b"x" * (5 * 1024 * 1024 + 128)).decode("ascii")
        too_big = client.post(
            "/v1/multimodal/document",
            json={"filename": "huge.txt", "content_base64": oversized},
        )
        assert too_big.status_code == 413
