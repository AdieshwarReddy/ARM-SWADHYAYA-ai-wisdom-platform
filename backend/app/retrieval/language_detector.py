"""Lightweight script & language detection for English, Telugu, and Hindi."""

from __future__ import annotations

import re
from typing import Literal

DetectedLang = Literal["en", "te", "hi", "mixed"]

_TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_RE = re.compile(r"[A-Za-z]")


def detect_query_language(text: str) -> DetectedLang:
    """Detect primary script/language of a user query using Unicode block counts."""
    if not text or not text.strip():
        return "en"

    te_count = len(_TELUGU_RE.findall(text))
    hi_count = len(_DEVANAGARI_RE.findall(text))
    en_count = len(_LATIN_RE.findall(text))

    counts = {"te": te_count, "hi": hi_count, "en": en_count}
    non_zero = [lang for lang, c in counts.items() if c > 0]
    if not non_zero:
        return "en"

    top_lang = max(counts, key=lambda k: counts[k])
    total = te_count + hi_count + en_count
    # If two scripts both carry meaningful share (>= 25% of letters), mark mixed.
    if len(non_zero) > 1 and counts[top_lang] / max(total, 1) < 0.75:
        return "mixed"
    return top_lang  # type: ignore[return-value]

