"""Central configuration for ADHI TATTVA Phase 1."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_args: object, **_kwargs: object) -> bool:
        return False

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class AppConfig:
    """Immutable runtime settings with zero-budget and privacy-first defaults."""

    app_name: str = "ADHI TATTVA"
    sanskrit_name: str = "तत्त्व"
    telugu_name: str = "తత్త్వం"
    tagline: str = "Ancient Wisdom. Modern Intelligence."
    version: str = "0.2.0-phase3"
    default_language: str = os.getenv("DEFAULT_LANGUAGE", "en")
    supported_languages: tuple[str, ...] = ("en", "te", "hi")
    data_dir: Path = BASE_DIR / "data"
    gita_path: Path = BASE_DIR / "data" / "bhagavad_gita" / "gita_sample.jsonl"
    ramayana_path: Path = BASE_DIR / "data" / "ramayana" / "ramayana_sample.jsonl"
    mahabharata_path: Path = BASE_DIR / "data" / "mahabharata" / "mahabharata_sample.jsonl"
    mahakavyas_path: Path = (
        BASE_DIR / "data" / "pancha_mahakavyas" / "mahakavyas_sample.jsonl"
    )
    stories_path: Path = BASE_DIR / "data" / "stories" / "stories_sample.jsonl"
    sources_path: Path = BASE_DIR / "data" / "sources.json"
    session_db_path: Path = BASE_DIR / os.getenv(
        "SESSION_DB_PATH", "data/tmp/adhi_tattva_sessions.db"
    )
    session_retention_days: int = int(os.getenv("SESSION_RETENTION_DAYS", "7"))
    max_query_chars: int = 2000
    generation_mode: str = "extractive_grounded"


CONFIG = AppConfig()

