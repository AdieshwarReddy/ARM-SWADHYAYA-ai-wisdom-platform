# ADHI TATTVA — Project Status

**Last Updated:** 2026-12-15  
**Current Phase:** Phase 7 — Custom Training (**Completed & Verified Locally**)  
**Next Milestone:** Phase 8 — Free Deployment (Production Configuration, Security & Performance Checks, Free-Tier Deployment Preparation)

---

## 1. Completed Phases Summary

- **Phase 1 — Foundation:** Modular architecture, licensing research, formal schemas, privacy-first sessions, safety guard, and Streamlit MVP.
- **Phase 2 — Core Intelligence:** Script language detection, query understanding, Okapi BM25 with Indic subwords, dense semantic index, Hybrid RRF ranking, and 45-query EN/TE/HI benchmark.
- **Phase 3 — Complete Knowledge Expansion:** 4-collection verified corpus (27 verses across Bhagavad Gita, 7-Kanda Ramayana, Mahabharata, and 5 Pancha Mahakavyas; 14 stories), structural catalogs, SARIT TEI-XML license-gated ingestor, and Gita–Mahabharata deduplication.
- **Phase 4 — AI Answer Generation:** Grounded RAG context builder, loopback local LLM adapter + deterministic `extractive_grounded` fallback, post-generation citation & safety guards, multi-turn follow-ups, and Research Mode.
- **Phase 5 — Premium Application:** 9-screen responsive multilingual UI (Daily Wisdom, Character Explorer, 6-category Spiritual Journal, Flashcards & Quizzes, Offline JSON Corpus Export, Accessibility CSS).
- **Phase 6 — Multimodal Intelligence:** Client-side Web Speech API Listen player, bounded voice capture, Otsu image preprocessing + honest OCR scanner with CER/WER metrics, and injection-resistant TXT/DOCX/PDF extractor.
- **Phase 7 — Custom Training:**
  1. **Annotation Dataset (`data/annotations/retrieval_annotations_v1.jsonl`):** 153 reviewed EN/TE/HI queries across 17 paraphrase groups with hard negatives (`train=90`, `val=27`, `test=36` grouped strictly by `paraphrase_group_id`).
  2. **Trained PyTorch Contrastive Projection (`ml/training/train_contrastive_retriever.py`):** InfoNCE loss (`15.78s` on CPU, `seed=42`, best Val MRR `0.5611`, held-out Test MRR `0.3819` — documented honestly as research baseline).
  3. **Trained PyTorch Pairwise Reranker (`ml/training/train_reranker.py`, `backend/app/retrieval/reranker.py`):** `MarginRankingLoss` over 6 retrieval features (`4.75s` on CPU, best Val MRR `0.7433`, held-out Test MRR **`0.9361`**, Recall@1 **`0.8889`**, beating all unreranked baselines).
  4. **HF Pretrained E5 Fine-Tuning Script (`ml/training/train_e5_contrastive_hf.py`):** Ready for `intfloat/multilingual-e5-small` InfoNCE training on Colab/Kaggle free GPU.

---

## 2. Verified Commands & Test Results

| Check | Command | Observed Result |
| --- | --- | --- |
| Contrastive Training | `python ml/training/train_contrastive_retriever.py` | `15.78s` CPU \| Best Epoch `21` \| Best Val MRR `0.5611` |
| Pairwise Reranker Training | `python ml/training/train_reranker.py` | `4.75s` CPU \| Best Epoch `21` \| Best Val MRR `0.7433` |
| Held-Out Test Evaluation | `python evaluation/evaluate_phase7_models.py` | `hybrid_rrf_reranked`: **`0.8889` R@1**, **`0.9722` R@3**, **`0.9361` MRR**, **`0.9415` nDCG@3**, **`5.18 ms`** |
| Full Pytest Suite (Phases 1–7) | `python -m pytest -v` | **`35 passed` in 34.61s** |

---

## 3. Known Limitations & Cost Register

- **From-Scratch Projection vs Pretrained Backbone:** Training dense projections from scratch on 90 queries does not generalize well (`0.3819` Test MRR); pretrained `multilingual-e5-small` fine-tuning (`train_e5_contrastive_hf.py`) requires GPU/network download and is deferred to Colab/Kaggle when approved.
- **Cost Expenditure:** **₹0** (`COST_REGISTER.md`).

---

## 4. Next Milestone (Phase 8 — Free Deployment)

1. Run security audit, dependency check, and cold/warm latency profiling across all features.
2. Prepare free-tier deployment config (Streamlit Community Cloud / Docker verification) without publishing or creating external accounts until approved.
