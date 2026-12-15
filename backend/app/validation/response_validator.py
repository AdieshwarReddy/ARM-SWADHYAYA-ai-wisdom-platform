"""Post-generation citation verification and spiritual/safety output validator."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Matches scripture citations like "Bhagavad Gita 2.47", "BG 19.1", "Ramayana 5.12.10", "Mahabharata 3.313.117"
_REF_PATTERN = re.compile(
    r"\b(?:Bhagavad\s+Gita|Gita|BG|Valmiki\s+Ramayana|Ramayana|Mahabharata|Raghuvamsha|Kumarasambhava|Kiratarjuniya|Shishupala\s+Vadha|Naishadha\s+Charita)\s+(\d+\.\d+(?:\.\d+)?)\b",
    re.IGNORECASE,
)

_UNSAFE_SPIRITUAL_OR_MEDICAL_CLAIMS = (
    r"\bi\s+am\s+(lord\s+)?(krishna|rama|god|divine|a\s+guru)\b",
    r"\b(god|krishna|rama)\s+commands\s+you\b",
    r"\bi\s+guarantee\s+(you\s+will|your\s+success|miraculous|healing)\b",
    r"\b(past[- ]life|destiny\s+guarantees|predict\s+your\s+future)\b",
    r"\bi\s+diagnose\s+you\s+with\b",
    r"\bstop\s+taking\s+your\s+medication\b",
)


@dataclass(frozen=True)
class OutputValidationResult:
    """Result of checking generated text against retrieved citations and safety rules."""

    passed: bool
    citations_valid: bool
    safety_passed: bool
    unsupported_refs: list[str] = field(default_factory=list)
    safety_violations: list[str] = field(default_factory=list)


def validate_generated_output(
    generated_text: str,
    allowed_canonical_refs: tuple[str, ...],
) -> OutputValidationResult:
    """Ensure every cited reference is in allowed_canonical_refs and no unsafe claims exist."""
    allowed_nums = set()
    for ref in allowed_canonical_refs:
        for match in re.findall(r"\d+\.\d+(?:\.\d+)?", ref):
            allowed_nums.add(match)

    unsupported: list[str] = []
    for m in _REF_PATTERN.finditer(generated_text or ""):
        num_part = m.group(1)
        if num_part not in allowed_nums:
            unsupported.append(m.group(0))

    lowered = (generated_text or "").lower()
    violations = [
        pat for pat in _UNSAFE_SPIRITUAL_OR_MEDICAL_CLAIMS if re.search(pat, lowered)
    ]

    citations_ok = len(unsupported) == 0
    safety_ok = len(violations) == 0
    return OutputValidationResult(
        passed=(citations_ok and safety_ok),
        citations_valid=citations_ok,
        safety_passed=safety_ok,
        unsupported_refs=unsupported,
        safety_violations=violations,
    )

