"""Tests for privacy-first anonymous session storage, consent, and isolation."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.database.session_store import PrivacySessionStore


def test_ephemeral_session_does_not_write_to_disk(tmp_path: Path) -> None:
    db_file = tmp_path / "sessions.db"
    store = PrivacySessionStore(db_path=db_file)
    session = store.create_ephemeral_session("en")
    session = store.save_verse(session, "bg_02_047")
    session = store.add_reflection(session, "Focus on effort today.", ["fear_of_failure"])

    assert not db_file.exists()
    assert "bg_02_047" in session.saved_verse_ids
    assert len(session.reflections) == 1


def test_consented_storage_isolation_export_and_deletion(tmp_path: Path) -> None:
    db_file = tmp_path / "sessions.db"
    store = PrivacySessionStore(db_path=db_file)

    sess_a = store.create_ephemeral_session("te")
    sess_a = store.set_consent(sess_a, True)
    sess_a = store.save_story(sess_a, "story_hanuman_anirveda_lanka")

    sess_b = store.create_ephemeral_session("hi")
    sess_b = store.set_consent(sess_b, True)
    sess_b = store.save_story(sess_b, "story_krodha_chain_gita")

    # Fresh store simulates restart: verify persistence and strict isolation
    reloaded_store = PrivacySessionStore(db_path=db_file)
    loaded_a = reloaded_store.get_session(sess_a.session_id)
    loaded_b = reloaded_store.get_session(sess_b.session_id)
    assert loaded_a is not None and loaded_b is not None
    assert loaded_a.saved_story_ids == ["story_hanuman_anirveda_lanka"]
    assert loaded_b.saved_story_ids == ["story_krodha_chain_gita"]

    exported = json.loads(reloaded_store.export_session_json(loaded_a))
    assert exported["session_id"] == sess_a.session_id
    assert "story_krodha_chain_gita" not in exported["saved_story_ids"]

    reloaded_store.delete_session(sess_a.session_id)
    assert reloaded_store.get_session(sess_a.session_id) is None
    assert reloaded_store.get_session(sess_b.session_id) is not None

