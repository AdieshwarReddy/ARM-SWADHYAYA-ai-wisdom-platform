# ADHI TATTVA — Dataset & AI/ML Model Audit Report

**Audit Date:** 2026-12-15  
**Scope:** Curated datasets, licensing records, ML checkpoints, training reproducibility, and held-out evaluations inside `adhi-tattva/`.  
**Audit Method:** Direct file size/line counts, JSONL inspection, PyTorch checkpoint tensor inspection, and live evaluation execution.

---

## 1. Scripture & Literature Dataset Audit

### Summary Assessment
ADHI TATTVA currently contains **a high-quality, manually curated starter/demonstration corpus** (**51 verses** and **23 stories**), **NOT** complete canonical texts. Structural JSON metadata catalogs exist for all 18 Gita chapters, 7 Ramayana Kandas, 18 Mahabharata Parvas, and 5 Mahakavyas, and bulk SARIT TEI ingestion tooling exists (`corpus_ingestor.py`, `scripts/ingest_corpus.py`), **but no bulk ingestion has been executed** (`data/raw/` and `data/processed/` do not exist).

### Collection-by-Collection Verification

| Collection / Work | File Path & Size | Format | Expected Edition Count | Actual Verses | Actual Stories | Coverage & Gaps | Verification Status | Source & Translation | License & Redistribution |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Bhagavad Gita** | `data/bhagavad_gita/gita_sample.jsonl` (`105,030 B`) | JSONL | **700 verses** across 18 chapters (Standard Gita Vulgate) | **26** (`3.71%` of 700 verses) | **7** (`stories_sample.jsonl`) | **18 / 18 chapters** represented with at least 1 verse each (`bg_01_001`..`bg_18_066`); 674 verses absent. Linked to Mahabharata Bhishma Parva via `parent_work_ref` without duplicate Mahabharata verse entries. | `verified_public_domain` & `reviewed_phase1_seed` | Canonical Sanskrit + K. T. Telang (1882) via `pd_sanskrit_canonical` / `pd_gita_telang_1882`; EN/TE/HI summaries authored in-project | Sanskrit/Telang: `Public Domain`; Summaries: `CC-BY-4.0`. Redistribution: **Yes** |
| **Valmiki Ramayana** | `data/ramayana/ramayana_sample.jsonl` (`33,488 B`) | JSONL | ~24,000 verses (7 Kandas) | **8** (~`0.03%`) | **6** | **7 / 7 Kandas** covered (`1.1`, `2.105`, `3.37`, `4.1`, `5.12`, `5.21`, `6.18`, `7.91`; Uttara Kanda editorial notes present). Sparse Sargas/verses compared to full epic. | `reviewed_phase1_seed` | Canonical Sanskrit (`pd_sanskrit_canonical`) + authored EN/TE/HI summaries; Griffith (1874) registered in `sources.json` | Sanskrit: `Public Domain`; Narratives: `CC-BY-4.0`. Redistribution: **Yes** |
| **Mahabharata** | `data/mahabharata/mahabharata_sample.jsonl` (`41,757 B`) | JSONL | ~100,000 shlokas (18 Parvas, Ganguli 1896 edition) | **10** (~`0.01%`) | **5** | **5 / 18 Parvas** covered (`1` Adi, `3` Vana, `5` Udyoga, `12` Shanti, `13` Anushasana). **13 / 18 Parvas have 0 verse records** (`2, 4, 6–11, 14–18`; Gita acts as Bhishma Parva link). Vidura Niti, Yaksha Prashna, Bhishma teachings seeded. | `reviewed_phase1_seed` | K. M. Ganguli (1896, `pd_mahabharata_ganguli`) + `pd_sanskrit_canonical` (1 verse) | Sanskrit/Ganguli: `Public Domain`; Summaries: `CC-BY-4.0`. Redistribution: **Yes** |
| **Sanskrit Pancha Mahakavyas** | `data/pancha_mahakavyas/mahakavyas_sample.jsonl` (`29,029 B`) | JSONL | Multiple Sargas across 5 works (full verse counts vary by critical edition — total expected not computed) | **7** (*Raghuvamsha* 2, *Kumarasambhava* 2, *Kiratarjuniya* 1, *Shishupala Vadha* 1, *Naishadha Charita* 1) | **5** (1 per Mahakavya) | **5 / 5 works** represented in both verses and stories (`classical_mahakavya` distinguished from `scripture`); full cantos absent. | `reviewed_phase1_seed` | Canonical Sanskrit (`pd_sanskrit_canonical`) + authored EN/TE/HI literary summaries | Sanskrit: `Public Domain`; Narratives: `CC-BY-4.0`. Redistribution: **Yes** |
| **Stories Dataset** | `data/stories/stories_sample.jsonl` (`225,785 B`) | JSONL | N/A | N/A (references `supporting_verse_ids` in corpus) | **23 total** | Covers all 12 Section 16 characters and all 23 Section 3 problem themes; `is_fictional: false` on all 23. | `reviewed_phase1_seed` | Referenced `Public Domain` sources + project-authored EN/TE/HI summaries | `CC-BY-4.0` + Public Domain refs |
| **Future Collections** | `data/future_collections.json` | JSON | 9 planned traditions | **0** | **0** | Metadata-only catalog (`vedas`, `upanishads`, `brahma_sutras`, `srimad_bhagavatam`, `yoga_sutras`, `ashtavakra_gita`, `acharya_commentaries`, `telugu_classics` = `planned_future`; `swadhyay_licensed` = `blocked_requires_explicit_license`). | Metadata only | N/A | Blocked until license verification |

### Language Coverage & Data Quality Findings
1. **Available Languages Across Every Active Record:** Original Devanagari Sanskrit, Roman IAST transliteration, English (`en`), Telugu (`te`), and Hindi (`hi`).
2. **Validation & Quality (`scripts/audit_corpus.py`, `corpus_validator.py`):**
   - `missing_source_ids: []`, `disallowed_source_ids: []`, `dangling_edges: 0`, `errors: []`, zero duplicate IDs, zero corrupt Unicode (`\ufffd`).
   - **Data Quality / License Caveats Identified in Audit:**
     - `data/sources.json` accurately blocks GRETIL (`ref_gretil_noncommercial`) and IITK Gita Supersite (`ref_iitk_gita_supersite`) from redistribution (`redistribution_permitted: false`), and marks SARIT (`ref_sarit_tei`) as `commercial_use_permitted: false` (`CC BY-SA`). **Bug/Gap:** `ml/preprocessing/corpus_ingestor.py` sets `_ALLOWED_OPEN_LICENSES = ("cc-by", "cc by", "public domain", "cc0")`, whose substring check would allow `CC-BY-NC` or `CC-BY-SA` despite commercial-use rules, and `parse_sarit_tei_xml` outputs placeholder text `"[Pending IAST transliteration]"` and `"[Pending verified translation]"`.
     - Minor JSON Schema vs Pydantic model drift exists (`data/schemas/scripture_schema.json` requires 18 keys while `VerseRecord` in `schemas.py` requires additional fields like `reviewer` and `edition`).

---

## 2. ML Training Dataset Audit (`retrieval_annotations_v1.jsonl`)

- **Location & Size:** `data/annotations/retrieval_annotations_v1.jsonl` (`228,878 B`), generated reproducibly by `ml/training/build_annotations.py`.
- **Counts:** **306 reviewed records** (`102` English, `102` Telugu, `102` Hindi) grouped into **34 `paraphrase_group_id`s** (`9` queries/group: 3 EN, 3 TE, 3 HI), each with `positive_story_id`, `positive_verse_ids`, and mined `hard_negative_story_ids`.
- **Leakage-Free Splits (`ml/training/dataset_splitter.py`):** Partitioned deterministically by SHA-256 hash of `paraphrase_group_id` (`seed=42`):
  - **Train:** `189` queries
  - **Validation:** `54` queries
  - **Held-Out Test:** `63` queries (`7` completely unseen paraphrase groups)
  - Zero cross-split paraphrase or exact query overlap (`verify_no_leakage()` passes).
- **Important Caveat:** The 306 queries are curated/authored seed templates (`"reviewed_phase7_seed"`) mapping onto the 23-story corpus — valuable for verifiable local cross-lingual benchmarking, **not** crowdsourced organic user traffic at the long-term 3,000-query target.

---

## 3. Complete AI/ML Model Inventory & Honest Answers

### Model 1: `PairwiseRerankerMLP` (`PairwiseRerankerMLP-v1`) — **ACTIVE IN PRODUCTION**
- **Provider / Author:** ADHI TATTVA custom PyTorch model (`backend/app/retrieval/reranker.py`, `ml/training/train_reranker.py`)
- **Architecture:** 2-layer MLP (`Linear(6, 24) -> ReLU -> Dropout(0.1) -> Linear(24, 1)`)
- **Verified Parameters:** **193** (`6*24 + 24 + 24*1 + 1`)
- **Checkpoint:** `ml/checkpoints/reranker_v1.pt` (`3,333 B`, license: MIT code)
- **Input / Output:** Input = 6 normalized cross-retriever signals (`bm25_rank`, `tfidf_rank`, `semantic_rank`, `theme_overlap_count`, `character_matched`, `rrf_score * 10`); Output = scalar relevance logit per `(query, candidate_story)`.
- **Languages:** Multilingual via language-agnostic fusion ranks across EN/TE/HI.
- **Training:** `MarginRankingLoss(margin=0.25)`, `AdamW(lr=5e-3, weight_decay=1e-2)`, `360` `(positive, hard_negative)` training pairs, `30` epochs, `6.68s` on `CPU (torch 2.14.1+cpu)`, Best Epoch `30`, Best Val MRR **`0.9055`**.
- **Hardware & Runtime:** Local CPU only, `<1 MB` RAM, no GPU, no API key, no external network.
- **Held-Out Test Metrics (`63` unseen queries, `evaluation/evaluate_phase7_models.py`):**
  - Overall (`63`): R@1 **`0.8571`**, R@3 **`0.9683`**, MRR **`0.9163`**, nDCG@3 **`0.9252`**, Mean Latency **`6.23 ms`** (`9.19 ms` in initial log)
  - English (`21`): R@1 `0.8571`, R@3 `0.9524`, MRR `0.9167`
  - Telugu (`21`): R@1 `0.9048`, R@3 `1.0000`, MRR `0.9524`
  - Hindi (`21`): R@1 `0.8095`, R@3 `0.9524`, MRR `0.8798`
  - Comparison baselines (`63` unseen): `hybrid_rrf` (`0.8413` R@1, `0.9132` MRR), `tfidf` (`0.8730` R@1, `0.9250` MRR overall, `0.7619` HI R@1), `bm25` (`0.8730` R@1, `0.9209` MRR overall, `0.7619` HI R@1). Note honestly that while neural reranking improved over unreranked `hybrid_rrf` (`0.8413 -> 0.8571` R@1) and boosted unseen Hindi R@1 (`0.8095` vs `0.7619`), standalone `tfidf` still led on exact-phrase English held-out queries (`0.9762` vs `0.9167` MRR).

### Model 2: `DualMetricProjectionNet` (`DualMetricProjectionNet-InfoNCE-v1`) — **TRAINED NEGATIVE BASELINE (DISABLED IN RUNTIME)**
- **Provider / Author:** ADHI TATTVA custom PyTorch model (`ml/training/train_contrastive_retriever.py`, runtime `TrainedContrastiveScorer` in `reranker.py`)
- **Architecture:** `Linear(3072, 128) -> LayerNorm(128) -> GELU -> Dropout(0.15) -> Linear(128, 64)` + L2 norm over 3,072-D char `3–5`-gram TF-IDF features.
- **Verified Parameters:** **401,856** (`3072*128 + 128 + 128 + 128 + 128*64 + 64`)
- **Checkpoint:** `ml/checkpoints/contrastive_proj_v1.pt` (`1,844,901 B`)
- **Training:** Symmetric InfoNCE (`temperature=0.12`), `AdamW`, `CosineAnnealingLR`, `35` epochs, `4.87s` CPU, Best Epoch `5`, Best Val MRR `0.4742`.
- **Held-Out Test (`63` unseen queries):** R@1 **`0.1905`**, R@3 **`0.3492`**, MRR **`0.3346`**, nDCG@3 `0.274` (`1.15 ms`). Train MRR hit `1.0` by epoch 4 -> severe overfitting on 189 random-init projections. Honestly retained as an evaluation baseline only; **not** used in runtime `HybridRetriever` or `StoryGuidanceEngine`.

### Model 3: `DenseSemanticIndex` (`tfidf_svd_lsa`) — **ACTIVE CLASSICAL ML BASELINE**
- **Provider / Type:** scikit-learn `TfidfVectorizer(char_wb 3–5)` + `TruncatedSVD(n_components <= 64)` + L2 norm (`backend/app/retrieval/semantic_retriever.py`). Not neural deep learning (`tfidf_svd_lsa` linear dimensionality reduction).

### Models NOT Installed / NOT Trained / Hook-Only
1. **`intfloat/multilingual-e5-small`** (`transformers` MIT): Hook exists in `semantic_retriever.py` (`prefer_transformer=False` everywhere, `local_files_only=True`) and `scripts/precompute_embeddings.py`, plus fine-tuning script `ml/training/train_e5_contrastive_hf.py` -> **UNRUN** (`ml/embeddings/` and `ml/checkpoints/e5_small_finetuned/` do not exist).
2. **Generative LLM (`qwen2.5:1.5b` / local OpenAI-compatible endpoint):** `GroundedRAGGenerator` (`rag_generator.py`) supports loopback `LOCAL_LLM_ENDPOINT`, which is blank in `.env.example`. **No LLM was trained or fine-tuned**; runtime uses deterministic `extractive_grounded` templates.
3. **Speech (`faster-whisper` / `openai-whisper`) & OCR (`Tesseract`, `microsoft/trocr-base-handwritten`):** All missing/uncached locally (`engine_unavailable`).

### Direct Answers to Core AI/ML Audit Questions
- **Is this a genuinely trained domain-specific model?** **Partially yes, at small scale:** A custom PyTorch pairwise reranker (`PairwiseRerankerMLP`, 193 params) and an experimental contrastive projection network (`DualMetricProjectionNet`, 401,856 params) were trained cleanly in PyTorch with leakage-free splits, checkpoints, and curves. However, no large transformer backbone (`multilingual-e5-small`), ASR model, OCR model, or generative LLM was fine-tuned locally.
- **Is it primarily a RAG application?** **Yes** — specifically a **citation-verified hybrid retrieval + extractive RAG** platform (combining BM25, char TF-IDF, SVD LSA, RRF, the trained 193-parameter PyTorch MLP reranker, grounded context assembly, and post-generation citation/safety checks).
- **Is it a wrapper around an external AI API?** **No.** Zero external AI API calls or keys are used anywhere; everything executes locally at ₹0.
- **Can training be reproduced?** **Yes.** Running `python ml/training/build_annotations.py`, `python ml/training/train_contrastive_retriever.py`, `python ml/training/train_reranker.py`, and `python evaluation/evaluate_phase7_models.py` (`seed=42`) reproduces both `.pt` checkpoints, JSON training curves, and held-out metrics on local CPU in ~15 seconds.

