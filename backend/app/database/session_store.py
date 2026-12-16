"""Privacy-first anonymous session manager (ephemeral default + consented SQLite)."""

from __future__ import annotations

import json
import os
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken

from backend.app.core.config import CONFIG
from backend.app.database.schemas import (
    ConversationTurn,
    ReflectionNote,
    UserSessionRecord,
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def generate_session_id() -> str:
    """Create a cryptographically random anonymous session identifier."""
    return secrets.token_urlsafe(24)


class PrivacySessionStore:
    """Manages anonymous user sessions with strict opt-in consent, encryption at rest, and isolation."""

    _ENC_PREFIX = "ENC1:"

    def __init__(
        self,
        db_path: Optional[Path] = None,
        retention_days: int = CONFIG.session_retention_days,
        encryption_key: Optional[bytes] = None,
    ) -> None:
        self.db_path = db_path or CONFIG.session_db_path
        self.retention_days = retention_days
        self._explicit_key = encryption_key
        self._fernet: Optional[Fernet] = None
        self._ephemeral_sessions: dict[str, UserSessionRecord] = {}

    def _get_fernet(self) -> Fernet:
        if self._fernet is not None:
            return self._fernet
        key_bytes: Optional[bytes] = self._explicit_key
        if key_bytes is None:
            env_key = os.getenv("ADHI_SESSION_KEY", "").strip()
            if env_key:
                key_bytes = env_key.encode("ascii")
        if key_bytes is None:
            key_path = self.db_path.parent / ".session_fernet.key"
            if key_path.exists():
                key_bytes = key_path.read_bytes().strip()
            else:
                self.db_path.parent.mkdir(parents=True, exist_ok=True)
                key_bytes = Fernet.generate_key()
                key_path.write_bytes(key_bytes)
                try:
                    os.chmod(key_path, 0o600)
                except OSError:
                    pass
        self._fernet = Fernet(key_bytes)
        return self._fernet

    def _encrypt_payload(self, plaintext_json: str) -> str:
        token = self._get_fernet().encrypt(plaintext_json.encode("utf-8")).decode("ascii")
        return f"{self._ENC_PREFIX}{token}"

    def _decrypt_payload(self, stored_payload: str) -> Optional[str]:
        if stored_payload.startswith(self._ENC_PREFIX):
            token = stored_payload[len(self._ENC_PREFIX) :].encode("ascii")
            try:
                return self._get_fernet().decrypt(token).decode("utf-8")
            except InvalidToken:
                return None
        return stored_payload

    def _ensure_db(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=5.0)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_sessions (
                session_id TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                retention_expires_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_user_sessions_expires ON user_sessions(retention_expires_at)"
        )
        conn.commit()
        return conn

    def create_ephemeral_session(
        self, preferred_language: str = "en"
    ) -> UserSessionRecord:
        """Initialize an in-memory session without writing anything to disk."""
        lang = preferred_language if preferred_language in ("en", "te", "hi") else "en"
        record = UserSessionRecord(
            session_id=generate_session_id(),
            storage_mode="ephemeral",
            consent_granted=False,
            preferred_language=lang,  # type: ignore[arg-type]
            created_at=_utc_now_iso(),
        )
        self._ephemeral_sessions[record.session_id] = record
        return record

    def get_session(self, session_id: str) -> Optional[UserSessionRecord]:
        """Fetch only the session matching the exact session_id (strict isolation)."""
        if session_id in self._ephemeral_sessions:
            return self._ephemeral_sessions[session_id]
        if not self.db_path.exists():
            return None
        with closing(self._ensure_db()) as conn:
            row = conn.execute(
                "SELECT payload_json, retention_expires_at FROM user_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if not row:
            return None
        payload_json, expires_at = row
        if expires_at and datetime.fromisoformat(expires_at) < datetime.now(timezone.utc):
            self.delete_session(session_id)
            return None
        plaintext_json = self._decrypt_payload(payload_json)
        if plaintext_json is None:
            return None
        return UserSessionRecord.model_validate_json(plaintext_json)

    def set_consent(self, session: UserSessionRecord, granted: bool) -> UserSessionRecord:
        """Enable or revoke persistent local SQLite storage with explicit consent."""
        if granted:
            expires = (
                datetime.now(timezone.utc) + timedelta(days=self.retention_days)
            ).isoformat()
            updated = session.model_copy(
                update={
                    "consent_granted": True,
                    "storage_mode": "consented_local_sqlite",
                    "consent_timestamp": _utc_now_iso(),
                    "retention_expires_at": expires,
                }
            )
            self._persist_if_consented(updated)
            return updated

        # Revoking consent deletes any persisted SQLite record and reverts to ephemeral.
        self._delete_from_sqlite(session.session_id)
        updated = session.model_copy(
            update={
                "consent_granted": False,
                "storage_mode": "ephemeral",
                "consent_timestamp": None,
                "retention_expires_at": None,
            }
        )
        self._ephemeral_sessions[updated.session_id] = updated
        return updated

    def save_verse(self, session: UserSessionRecord, verse_id: str) -> UserSessionRecord:
        """Bookmark a verified verse ID in the active session."""
        if verse_id in session.saved_verse_ids:
            return session
        updated = session.model_copy(
            update={"saved_verse_ids": [*session.saved_verse_ids, verse_id]}
        )
        return self._save_session_state(updated)

    def save_story(self, session: UserSessionRecord, story_id: str) -> UserSessionRecord:
        """Bookmark a verified story ID in the active session."""
        if story_id in session.saved_story_ids:
            return session
        updated = session.model_copy(
            update={"saved_story_ids": [*session.saved_story_ids, story_id]}
        )
        return self._save_session_state(updated)

    def remove_verse(self, session: UserSessionRecord, verse_id: str) -> UserSessionRecord:
        """Unbookmark a verse ID from the active session."""
        updated = session.model_copy(
            update={"saved_verse_ids": [vid for vid in session.saved_verse_ids if vid != verse_id]}
        )
        return self._save_session_state(updated)

    def remove_story(self, session: UserSessionRecord, story_id: str) -> UserSessionRecord:
        """Unbookmark a story ID from the active session."""
        updated = session.model_copy(
            update={"saved_story_ids": [sid for sid in session.saved_story_ids if sid != story_id]}
        )
        return self._save_session_state(updated)

    def purge_expired_sessions(self) -> int:
        """Actively remove any persisted SQLite sessions past retention_expires_at."""
        if not self.db_path.exists():
            return 0
        now_iso = _utc_now_iso()
        with closing(self._ensure_db()) as conn:
            cur = conn.execute(
                "DELETE FROM user_sessions WHERE retention_expires_at < ?",
                (now_iso,),
            )
            conn.commit()
            return int(cur.rowcount or 0)

    def add_reflection(
        self,
        session: UserSessionRecord,
        note: str,
        themes: list[str],
        matched_story_id: Optional[str] = None,
        category: str = "emotional_reflection",
    ) -> UserSessionRecord:
        """Store a personal reflection note in memory or consented SQLite."""
        cleaned = note.strip()
        if not cleaned:
            return session
        entry = ReflectionNote(
            reflection_id=secrets.token_hex(8),
            created_at=_utc_now_iso(),
            category=category,  # type: ignore[arg-type]
            themes=themes,
            matched_story_id=matched_story_id,
            note=cleaned[:2000],
        )
        updated = session.model_copy(update={"reflections": [*session.reflections, entry]})
        return self._save_session_state(updated)

    def delete_reflection(
        self,
        session: UserSessionRecord,
        reflection_id: str,
    ) -> UserSessionRecord:
        """Delete a single reflection entry from memory or consented SQLite."""
        updated = session.model_copy(
            update={
                "reflections": [
                    r for r in session.reflections if r.reflection_id != reflection_id
                ]
            }
        )
        return self._save_session_state(updated)

    def record_quiz_score(
        self, session: UserSessionRecord, score: int, total: int
    ) -> UserSessionRecord:
        """Record a self-check quiz score in ephemeral or consented session state."""
        updated = session.model_copy(
            update={
                "quiz_scores": [
                    *session.quiz_scores[-9:],
                    {"recorded_at": _utc_now_iso(), "score": score, "total": total},
                ]
            }
        )
        return self._save_session_state(updated)

    def append_conversation_turn(
        self,
        session: UserSessionRecord,
        turn: ConversationTurn,
    ) -> UserSessionRecord:
        """Append a conversational turn to session history (ephemeral or consented SQLite)."""
        updated = session.model_copy(
            update={"conversation_history": [*session.conversation_history[-11:], turn]}
        )
        return self._save_session_state(updated)

    def clear_conversation(self, session: UserSessionRecord) -> UserSessionRecord:
        """Clear conversational turns while preserving bookmarks/settings."""
        updated = session.model_copy(update={"conversation_history": []})
        return self._save_session_state(updated)

    def export_session_json(self, session: UserSessionRecord) -> str:
        """Serialize only this session's own data for user export."""
        return json.dumps(session.model_dump(), ensure_ascii=False, indent=2)

    def delete_session(self, session_id: str) -> None:
        """Permanently delete a session from both memory and SQLite."""
        self._ephemeral_sessions.pop(session_id, None)
        self._delete_from_sqlite(session_id)

    def _save_session_state(self, session: UserSessionRecord) -> UserSessionRecord:
        self._ephemeral_sessions[session.session_id] = session
        if session.consent_granted and session.storage_mode == "consented_local_sqlite":
            self._persist_if_consented(session)
        return session

    def _persist_if_consented(self, session: UserSessionRecord) -> None:
        if not session.consent_granted:
            return
        expires = session.retention_expires_at or (
            datetime.now(timezone.utc) + timedelta(days=self.retention_days)
        ).isoformat()
        with closing(self._ensure_db()) as conn:
            conn.execute(
                """
                INSERT INTO user_sessions (session_id, payload_json, updated_at, retention_expires_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    payload_json = excluded.payload_json,
                    updated_at = excluded.updated_at,
                    retention_expires_at = excluded.retention_expires_at
                """,
                (
                    session.session_id,
                    self._encrypt_payload(session.model_dump_json()),
                    _utc_now_iso(),
                    expires,
                ),
            )
            conn.commit()

    def _delete_from_sqlite(self, session_id: str) -> None:
        if not self.db_path.exists():
            return
        with closing(self._ensure_db()) as conn:
            conn.execute("DELETE FROM user_sessions WHERE session_id = ?", (session_id,))
            conn.commit()

