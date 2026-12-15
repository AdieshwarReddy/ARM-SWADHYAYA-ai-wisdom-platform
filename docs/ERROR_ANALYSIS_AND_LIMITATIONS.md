# ADHI TATTVA — Error Analysis & Known Engineering Limitations

All failure modes and limitations documented below are directly observed from automated benchmarks, held-out ML experiments, local load tests, and environment checks.

---

## 1. Retrieval Error Analysis

### A. Verse Retrieval Lags Story Retrieval (`0.6000` vs `0.8889` R@1)
- **Observed Metric (`evaluation/phase2_benchmark_results.json`):** On 45 queries across 51 verses and 23 stories, `hybrid_rrf` reached `0.8889` Story Recall@1 (`0.9093` Story MRR) but `0.6000` Verse Recall@1 (`0.6981` Verse MRR).
- **Root Cause:** Individual verses are much shorter texts than rich story summaries (`summary`, `central_conflict`, `modern_applications`), and related verses inside the same chapter (e.g., `bg_02_062` vs `bg_02_063`, or `bg_02_047` vs `bg_02_048`) tie or swap positions at Rank 1 even when `Recall@5` reaches `0.8222`.
- **Mitigation Applied:** Linking every verse back to its verified `related_story_ids` and rendering all `supporting_verse_ids` inside the retrieved story ensures both passages reach the user together cleanly.

### B. Telugu & Hindi Cross-Script Verse Lookup Gap Under Offline LSA
- **Observed Metric (`evaluation/phase2_benchmark_results.json`):** `hybrid_rrf` Verse R@1 scored `0.4667` EN / `0.6667` TE / `0.6667` HI, while `dense` (`tfidf_svd_lsa`) Verse MRR scored `0.7167` TE vs `0.5722` HI and `0.5444` EN.
- **Root Cause:** Without `intfloat/multilingual-e5-small` cached locally in the offline environment, `DenseSemanticIndex` falls back to `TruncatedSVD` over character n-gram TF-IDF matrices. Cross-lingual conceptual queries depend on curated multilingual meanings (`meanings.en/te/hi`) rather than shared cross-script Sanskrit semantics.

---

## 2. Custom PyTorch Training Error Analysis (Phase 7)

### A. Negative Experimental Result: From-Scratch Contrastive Projection (`0.3346` Held-Out MRR)
- **Observed Metric (`ml/experiments/phase7_test_evaluation.json`):** Training `DualMetricProjectionNet` (`3072 -> 128 -> 64`) from scratch with InfoNCE on 189 training queries achieved `0.4742` Validation MRR but dropped to `0.3346` Held-Out Test MRR (`0.4430` EN, `0.2776` TE, `0.2832` HI) across the 7 unseen test `paraphrase_group_id`s.
- **Root Cause:** Randomly initialized linear projections from sparse TF-IDF cannot learn unseen Indic vocabulary synonyms across completely held-out story groups with limited training groups. Keeping random-split leakage would artificially inflate this score; strict `paraphrase_group_id` grouping exposed the failure honestly.
- **Engineering Resolution:** Disabled `contrastive_trained` in production inference, retained it cleanly as an empirical negative baseline in `MODEL_CARD.md`, and shipped `PairwiseRerankerMLP` (`0.9163` held-out MRR across 63 unseen queries) alongside `ml/training/train_e5_contrastive_hf.py` for GPU fine-tuning of a pretrained multilingual backbone.

### B. Unreranked Hybrid RRF (`0.8413` R@1) vs. Reranked RRF (`0.8571` R@1)
- Fixed unweighted Reciprocal Rank Fusion (`k=60`) diluted strong lexical TF-IDF signals on held-out English queries (`0.8095` EN R@1). The trained `PairwiseRerankerMLP` lifted `hybrid_rrf` from `0.8413` -> `0.8571` Recall@1 (`0.9132` -> `0.9163` MRR in `9.19 ms`), while hybrid fusion strengthened unseen Hindi queries (`0.8095` R@1 vs `0.7619` R@1 lexical baselines).

---

## 3. Multimodal, Scale & Environment Limitations (Observed)

1. **Handwriting OCR & Speech Native Dependencies:** `tesseract.exe`, `opencv-python`, and `faster-whisper` are not installed in this local Windows sandbox; calls to those engines truthfully return `engine_unavailable` rather than guessing text. Handwritten **Telugu (`తెలుగు`)** and **Hindi (`हिन्दी`)** script recognition remain open R&D tasks requiring TrOCR/IndicCRNN fine-tuning and native Tesseract traineddata (`tel`, `hin`, `san`) before measuring production CER/WER.
2. **Corpus Breadth vs. Complete Editions:** The verified seed corpus holds **51 verses** and **23 stories** covering all 18 Gita chapters, 7 Ramayana Kandas, core Mahabharata Parvas, and all 5 Mahakavyas; full 700-verse Gita / ~24k Ramayana / ~100k Mahabharata bulk ingestion awaits downloading and human-reviewing complete public-domain / SARIT sources via `ml/preprocessing/corpus_ingestor.py`.
3. **Extractive Fallback Default (No Paid Cloud LLM):** Unless a local loopback OpenAI-compatible runtime (`http://127.0.0.1:11434/v1` Ollama / LM Studio) is active, generation safely uses `extractive_grounded` synthesis (`1.0` citation validity, `0.0` hallucination rate) rather than generative rewriting.
4. **Single-Worker Concurrency Ceiling (`load_testing/local_load_test_results.json`):** One Uvicorn worker handles `100` concurrent users at `0.0%` error (`479.01 RPS` cached reads / `31.04 RPS` guidance), but `500` simultaneous uncached guidance bursts trigger client exceptions (`54.2%`) before full recovery (`post_burst_recovery_ok: true`). Reaching 99,000 simultaneous users requires the multi-region CDN + Redis + Kubernetes architecture documented in `docs/SCALABILITY_ARCHITECTURE_99K.md`.
5. **Visual Browser Audit Pending Chrome Remote Debugging:** `AppTest` verifies all 10 Streamlit screens deterministically in Python (`Light`/`Dark` + `Large Text` + Telugu), while live Chromium remote inspection (`320px`/`360px`/`390px`) awaits enabling Chrome DevTools (`chrome://inspect/#remote-debugging`) by the user.

