# ADHI TATTVA — Project Status

**Last Updated:** 2026-12-15  
**Current Phase:** Phase 3 — Complete Knowledge Expansion (**Completed & Verified Locally**)  
**Next Milestone:** Phase 4 — AI Answer Generation (Grounded RAG, Conversational Follow-Ups, Safety Validation, Extractive Fallback)

---

## 1. Completed Phases Summary

- **Phase 1 — Foundation:** Modular architecture, licensing research, formal schemas, privacy-first sessions, safety guard, and Streamlit MVP.
- **Phase 2 — Core Intelligence:** Script language detection, query understanding, Okapi BM25 with Indic subwords, dense semantic index (HF E5-Small / offline SVD-LSA), Hybrid RRF ranking, and 45-query EN/TE/HI benchmark.
- **Phase 3 — Complete Knowledge Expansion:**
  1. **Four-Collection Verified Corpus (27 verses, 14 stories):**
     - Bhagavad Gita (11 verses + 18-chapter / 700-verse structural catalog)
     - Valmiki Ramayana (7 verses spanning all 7 Kandas + Baroda CE/Vulgate edition notes)
     - Mahabharata (4 verses covering Yaksha Prashna, Vidura Niti, Bhishma's teachings + 18-Parva catalog)
     - Sanskrit Pancha Mahakavyas (5 verses covering *Raghuvamsha*, *Kumarasambhava*, *Kiratarjuniya*, *Shishupala Vadha*, *Naishadha Charita* + literary metadata)
  2. **Future Expansion Manifest (`data/future_collections.json`):** Plugin-ready catalog for Vedas, Upanishads, Brahma Sutras, Yoga Sutras, Telugu classics, and permission-gated Swadhyay teachings.
  3. **SARIT TEI-XML & Bulk Ingestion Pipeline (`ml/preprocessing/corpus_ingestor.py`):** Open-license enforcement in `<teiHeader>` + `unverified_draft` gating + Gita-in-Mahabharata fingerprint deduplication.
  4. **Cross-Scripture Search & Streamlit Library Upgrade:** Filter by any of the 4 collections, view full structural catalogs, and clearly distinguish `Classical Mahakavya Literature` from `Scripture / Itihasa`.

---

## 2. Verified Commands & Test Results

| Check | Command | Observed Result |
| --- | --- | --- |
| Full Pytest Suite (Phases 1–3) | `python -m pytest -v` | **`21 passed` in 13.20s** (schema validation, deduplication, TEI license check, cross-collection filters, multilingual retrieval, privacy isolation, Streamlit UI) |
| Benchmark on Expanded 27-Verse / 14-Story Corpus | `python evaluation/evaluate_retrieval.py` | **45 queries**: `hybrid_rrf` achieved **0.8889 Story R@1**, **0.9556 Story R@3**, **0.9267 Story MRR**, **0.6667 Verse R@1**, **0.7607 Verse MRR** (outperforming `tfidf` 0.8667, `bm25` 0.8444, `dense` 0.8667) |
| Live HTTP Server Probe | `python run_app.py --server.port 8514` | `HEALTH: 200 ok` |

---

## 3. Known Limitations & Cost Register

- **Representative Seed Depth vs Full Text Volume:** Structural catalogs cover all 18 Gita chapters (700-verse map), 7 Ramayana Kandas, 18 Mahabharata Parvas, and 5 Pancha Mahakavyas, while verified JSONL records currently contain **27 verses** and **14 stories** pending bulk verified PD imports via `corpus_ingestor.py`.
- **Offline Dense Mode:** Runs `tfidf_svd_lsa` offline unless `intfloat/multilingual-e5-small` is cached via `scripts/precompute_embeddings.py`.
- **Cost Expenditure:** **₹0** (`COST_REGISTER.md`).

---

## 4. Next Milestone (Phase 4 — AI Answer Generation)

1. Implement grounded RAG synthesis (with pluggable free/local open-weight LLM adapter + guaranteed `extractive_grounded` fallback when generative inference is unavailable).
2. Add multi-turn conversational follow-up memory (ephemeral/consented) and strict post-generation citation & safety validation.
