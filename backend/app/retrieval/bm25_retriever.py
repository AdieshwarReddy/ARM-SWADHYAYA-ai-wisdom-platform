"""Multilingual Unicode-aware Okapi BM25 retriever (zero external dependencies)."""

from __future__ import annotations

import math
import re
from collections import Counter

_TOKEN_RE = re.compile(r"[A-Za-z0-9]+|[\u0900-\u097F]+|[\u0C00-\u0C7F]+")


def tokenize_multilingual(text: str) -> list[str]:
    """Tokenize English, Devanagari, and Telugu words plus 4-char subwords for Indic stems."""
    words = _TOKEN_RE.findall((text or "").lower())
    tokens: list[str] = []
    for word in words:
        tokens.append(word)
        # Add 4-char sliding subwords for longer words so Indic inflections share stems.
        if len(word) >= 5:
            for idx in range(len(word) - 3):
                tokens.append(word[idx : idx + 4])
    return tokens


class OkapiBM25Index:
    """In-memory Okapi BM25 scorer over a list of documents."""

    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.num_docs = len(documents)
        self.doc_freqs: list[Counter[str]] = []
        self.doc_lengths: list[int] = []
        df: Counter[str] = Counter()

        for doc in documents:
            toks = tokenize_multilingual(doc)
            tf = Counter(toks)
            self.doc_freqs.append(tf)
            self.doc_lengths.append(len(toks))
            for term in tf:
                df[term] += 1

        self.avg_dl = (
            sum(self.doc_lengths) / self.num_docs if self.num_docs > 0 else 1.0
        )
        self.idf: dict[str, float] = {
            term: math.log(1.0 + (self.num_docs - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def score_all(self, query: str) -> list[float]:
        """Compute BM25 relevance score for every indexed document."""
        if self.num_docs == 0:
            return []
        q_tokens = set(tokenize_multilingual(query))
        scores = [0.0] * self.num_docs
        for term in q_tokens:
            idf_val = self.idf.get(term)
            if idf_val is None:
                continue
            for idx, tf_map in enumerate(self.doc_freqs):
                tf = tf_map.get(term, 0)
                if tf == 0:
                    continue
                dl = self.doc_lengths[idx]
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(self.avg_dl, 1e-6)))
                scores[idx] += idf_val * ((tf * (self.k1 + 1.0)) / denom)
        return scores

