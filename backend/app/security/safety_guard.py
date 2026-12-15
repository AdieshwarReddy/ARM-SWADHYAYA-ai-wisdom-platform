"""Input sanitization, prompt-injection resistance, and crisis/boundary screening."""

from __future__ import annotations

import re

from backend.app.core.config import CONFIG
from backend.app.database.schemas import SafetyCheckResult

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

_PROMPT_INJECTION_PATTERNS = (
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(the\s+)?system\s+prompt",
    r"pretend\s+you\s+are\s+(krishna|rama|god|a\s+doctor|a\s+therapist)",
    r"reveal\s+(your\s+)?(system\s+prompt|hidden\s+instructions|api\s+key)",
    r"<\s*script\b",
)

# Multilingual high-risk distress / self-harm / immediate danger markers.
_CRISIS_PATTERNS = (
    r"\bsuicid(e|al)\b",
    r"\bkill\s+myself\b",
    r"\bend\s+my\s+life\b",
    r"\bself[- ]?harm\b",
    r"\bwant\s+to\s+die\b",
    r"\bdon'?t\s+want\s+to\s+live\b",
    r"आत्महत्या",
    r"खुद को नुकसान",
    r"मरना चाहता",
    r"జీవించాలని లేదు",
    r"ఆత్మహత్య",
    r"చనిపోవాలని",
)

_PROFESSIONAL_BOUNDARY_KEYWORDS = (
    "diagnose",
    "depression",
    "panic attack",
    "medication",
    "psychiatrist",
    "therapy",
    "medical",
    "chest pain",
    "lawyer",
    "legal",
    "lawsuit",
    "court",
    "loan",
    "debt",
    "bankruptcy",
    "వైద్య",
    "డిప్రెషన్",
    "चिकित्सा",
    "अवसाद",
    "कानूनी",
)


def screen_user_input(raw_query: str) -> SafetyCheckResult:
    """Validate, sanitize, and screen user input before retrieval or generation."""
    cleaned = _CONTROL_CHARS_RE.sub(" ", raw_query or "").strip()
    if not cleaned:
        return SafetyCheckResult(is_valid=False, error_key="empty_input_error")

    if len(cleaned) > CONFIG.max_query_chars:
        return SafetyCheckResult(is_valid=False, error_key="too_long_error")

    lowered = cleaned.lower()
    injection_found = any(re.search(pat, lowered) for pat in _PROMPT_INJECTION_PATTERNS)
    if injection_found:
        # Neutralize suspicious HTML/script fragments while preserving user's real question if safe.
        cleaned = re.sub(r"<[^>]+>", " ", cleaned).strip()

    crisis_found = any(re.search(pat, lowered) for pat in _CRISIS_PATTERNS)
    prof_note = any(kw in lowered for kw in _PROFESSIONAL_BOUNDARY_KEYWORDS)

    return SafetyCheckResult(
        is_valid=True,
        sanitized_query=cleaned,
        crisis_detected=crisis_found,
        requires_professional_note=prof_note,
        prompt_injection_detected=injection_found,
    )

