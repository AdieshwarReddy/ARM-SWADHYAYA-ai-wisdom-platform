# ADHI TATTVA — Project Status

**Last Updated:** 2026-12-15  
**Current Phase:** Phase 2 — Core Intelligence (**Completed & Verified Locally**)  
**Next Milestone:** Phase 3 — Complete Knowledge Expansion (Full Bhagavad Gita, Valmiki Ramayana, Mahabharata, Sanskrit Pancha Mahakavyas)

---

## 1. Environment Inspection Summary

- **Operating System:** Windows 11 (`Microsoft Windows NT 10.0.26300.0`, AMD64)
- **CPU / Storage:** 12 logical cores; ~250.5 GB free on C:
- **GPU:** CPU-only PyTorch (`torch 2.14.1+cpu`)
- **Python / Node / Git / Docker:** `3.13.7` / `v22.19.0` / `2.51.0.windows.1` / `29.5.2`

---

## 2. Phase 1 & Phase 2 Deliverables Completed

### Phase 1 — Foundation
- Modular repository (`adhi-tattva/`), licensing registry (`data/sources.json`, `docs/LICENSING_RESEARCH.md`), JSON + Pydantic v2 schemas, verified 12-verse + 7-story seed corpus, privacy-first anonymous session manager (`session_store.py`), safety guard (`safety_guard.py`), corpus validator (`corpus_validator.py`), and Streamlit MVP (`streamlit_app/app.py`, `run_app.py`).

### Phase 2 — Core Intelligence
1. **Language Detection (`backend/app/retrieval/language_detector.py`):** Script-level detection for `en`, `te`, `hi`, and `mixed`.
2. **Query Understanding (`backend/app/retrieval/query_understanding.py`):** NFC normalization, intent classification, multilingual character extraction, and multi-label theme classification.
3. **Okapi BM25 Retriever (`backend/app/retrieval/bm25_retriever.py`):** Unicode-aware tokenization + Indic 4-char subwords for English, Telugu, and Hindi.
4. **Dense Semantic Retriever (`backend/app/retrieval/semantic_retriever.py`):** Pluggable `intfloat/multilingual-e5-small` (`transformers` + `torch` + `.npz` cache) with deterministic offline `TruncatedSVD` LSA dense fallback, plus precompute utility `scripts/precompute_embeddings.py`.
5. **Hybrid RRF Ranker & Cross-Scripture Story Engine (`backend/app/retrieval/hybrid_retriever.py`, `backend/app/stories/story_engine.py`):** Weighted Reciprocal Rank Fusion (`k=60`), canonical verse lookup, cross-scripture verse pairing, citation validation, and `RetrievalExplanation` transparency.
6. **Multilingual Evaluation Suite (`evaluation/phase2_eval_queries.jsonl`, `evaluation/evaluate_retrieval.py`):** 45 independent queries (15 EN, 15 TE, 15 HI) comparing `tfidf`, `bm25`, `dense`, and `hybrid_rrf`.
7. **Streamlit UI Enhancements:** Added *Cross-Scripture Perspective* expander, *Retrieval & Ranking Transparency* inspector, and Character + Theme filtering in *Story Explorer*.

---

## 3. Verified Commands & Test Results

| Check | Command | Observed Result |
| --- | --- | --- |
| Pytest Suite (Phase 1 + Phase 2) | `python -m pytest -v` | **`16 passed` in 5.93s** |
| Phase 2 Retrieval Benchmark | `python evaluation/evaluate_retrieval.py` | **45 queries**: `hybrid_rrf` achieved **0.9333 Story R@1**, **0.9778 Story R@3**, **0.9481 Story MRR**, **0.9194 Story nDCG@3**, **0.6889 Verse R@1**, **0.7907 Verse MRR** at **3.88 ms** mean latency (outperforming `tfidf` baseline 0.8889 Story R@1 / 0.7341 Verse MRR) |
| Live HTTP Server Probe | `python run_app.py --server.port 8513` | `HEALTH: 200 ok` |

---

## 4. Known Limitations & Blockers (Phase 2)

1. **Dense Backend in Offline Sandbox:** Benchmark ran with `tfidf_svd_lsa` offline dense vectors; `intfloat/multilingual-e5-small` requires network/local HF cache via `scripts/precompute_embeddings.py`.
2. **Corpus Coverage:** Still operates on the 12-verse, 7-story seed corpus until Phase 3 ingestion.
3. **Generative Layer:** Still operating in `extractive_grounded` mode (RAG generation arrives in Phase 4).
4. **Cost Expenditure:** **₹0** (see `COST_REGISTER.md`).

---

## 5. Next Milestone (Phase 3 — Complete Knowledge Expansion)

1. Design and build verified ingestion pipelines for full Bhagavad Gita (18 chapters, 700 verses), Valmiki Ramayana (7 Kandas), Mahabharata (18 Parvas with Gita cross-references), and Sanskrit Pancha Mahakavyas.
2. Enforce per-source license compliance and automated validation at scale.
3. Expand authentic story records and cross-scripture knowledge links.
