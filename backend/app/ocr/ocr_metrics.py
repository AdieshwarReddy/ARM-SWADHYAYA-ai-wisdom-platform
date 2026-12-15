"""Exact Character Error Rate (CER) and Word Error Rate (WER) evaluation utilities."""

from __future__ import annotations

import unicodedata


def _levenshtein(seq_a: list[str] | str, seq_b: list[str] | str) -> int:
    len_a, len_b = len(seq_a), len(seq_b)
    if len_a == 0:
        return len_b
    if len_b == 0:
        return len_a

    prev = list(range(len_b + 1))
    for i in range(1, len_a + 1):
        curr = [i] + [0] * len_b
        ch_a = seq_a[i - 1]
        for j in range(1, len_b + 1):
            cost = 0 if ch_a == seq_b[j - 1] else 1
            curr[j] = min(
                curr[j - 1] + 1,       # insertion
                prev[j] + 1,           # deletion
                prev[j - 1] + cost,    # substitution
            )
        prev = curr
    return prev[len_b]


def compute_cer(reference: str, hypothesis: str) -> float:
    """Compute normalized Character Error Rate on NFC-normalized text."""
    ref = unicodedata.normalize("NFC", (reference or "").strip())
    hyp = unicodedata.normalize("NFC", (hypothesis or "").strip())
    if not ref:
        return 0.0 if not hyp else 1.0
    return round(_levenshtein(ref, hyp) / len(ref), 4)


def compute_wer(reference: str, hypothesis: str) -> float:
    """Compute normalized Word Error Rate on whitespace-split NFC tokens."""
    ref_words = unicodedata.normalize("NFC", (reference or "").strip()).split()
    hyp_words = unicodedata.normalize("NFC", (hypothesis or "").strip()).split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0
    return round(_levenshtein(ref_words, hyp_words) / len(ref_words), 4)

