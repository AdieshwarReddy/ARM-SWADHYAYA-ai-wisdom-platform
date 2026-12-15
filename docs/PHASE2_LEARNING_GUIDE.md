# ADHI TATTVA — Phase 2 Technical Learning & Interview Guide

## 1. What We Built in Phase 2

1. **Unicode Script & Language Detection (`language_detector.py`):** Distinguishes Telugu (`\u0C00-\u0C7F`), Devanagari/Hindi (`\u0900-\u097F`), English (`A-Z`), and `mixed` queries in O(n) character pass with zero external dependencies.
2. **Query Understanding (`query_understanding.py`):** Applies Unicode NFC normalization, intent detection (`life_problem_guidance`, `scripture_lookup`, `story_request`, `character_inquiry`), character entity extraction across EN/TE/HI aliases, and multi-label theme classification.
3. **Okapi BM25 with Indic Subword Tokenization (`bm25_retriever.py`):** Implements exact Okapi BM25 ($k_1=1.5, b=0.75$) over English, Devanagari, and Telugu words plus 4-character sliding subwords so agglutinative Telugu suffixes still share stem matches.
4. **Pluggable Dense Semantic Retriever (`semantic_retriever.py`):** Supports `intfloat/multilingual-e5-small` via `transformers` + `torch` (with `"query: "` / `"passage: "` prefixes and `.npz` caching) and automatically falls back to offline `TruncatedSVD` LSA embeddings when offline.
5. **Reciprocal Rank Fusion (`hybrid_retriever.py`):** Combines BM25, TF-IDF, Dense Semantic, and Theme/Character rankings using $\text{RRF}(d) = \sum \frac{w_r}{60 + \text{rank}_r(d)}$, making score fusion scale-invariant without fragile score normalization.
6. **Cross-Scripture & Explainable Story Engine (`story_engine.py`):** Surfaces complementary Gita/Ramayana verses and returns a full `RetrievalExplanation` payload shown in the Streamlit UI.

## 2. Interview Talking Points

- **Why RRF instead of raw score weighted average?** BM25 produces unbounded positive floats (e.g., 0–25), cosine similarity lies in `[-1, 1]`, and theme overlap is fractional `[0, 1]`. Adding raw scores causes one scale to dominate; RRF converts each ranker to `1 / (60 + rank)`, combining consensus robustly.
- **Why evaluate per language independently?** Aggregate metrics can mask failures in Telugu or Hindi caused by morphological differences from English.

## 3. Recommended Hands-On Exercise

1. Run `python evaluation/evaluate_retrieval.py` and inspect `evaluation/phase2_benchmark_results.json`.
2. Experiment with `rrf_k` (e.g. `20` vs `60`) or weights in `hybrid_retriever.py` and measure the impact on Story MRR and Verse R@1.
3. When on an internet-connected machine, run `python scripts/precompute_embeddings.py` and compare `tfidf_svd_lsa` vs `intfloat/multilingual-e5-small`.

