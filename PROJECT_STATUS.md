# ADHI TATTVA — Project Status

**Last Updated:** 2026-12-15  
**Current Phase:** Phase 6 — Multimodal Intelligence (**Completed & Verified Locally**)  
**Next Milestone:** Phase 7 — Custom Training (Reviewed Annotation Dataset, Contrastive E5-Small Retrieval Fine-Tuning, Reranking Experiments, Error Analysis)

---

## 1. Completed Phases Summary

- **Phase 1 — Foundation:** Modular architecture, licensing research, formal schemas, privacy-first sessions, safety guard, and Streamlit MVP.
- **Phase 2 — Core Intelligence:** Script language detection, query understanding, Okapi BM25 with Indic subwords, dense semantic index (HF E5-Small / offline SVD-LSA), Hybrid RRF ranking, and 45-query EN/TE/HI benchmark.
- **Phase 3 — Complete Knowledge Expansion:** 4-collection verified corpus (27 verses across Bhagavad Gita, 7-Kanda Ramayana, Mahabharata, and 5 Pancha Mahakavyas; 14 stories), structural catalogs, SARIT TEI-XML license-gated ingestor, and Gita–Mahabharata deduplication.
- **Phase 4 — AI Answer Generation:** Grounded RAG context builder, loopback local LLM adapter + deterministic `extractive_grounded` fallback, post-generation citation & safety guards, multi-turn follow-ups, and Research Mode.
- **Phase 5 — Premium Application:** 9-screen responsive multilingual UI (Daily Wisdom, Character Explorer, 6-category Spiritual Journal, Flashcards & Quizzes, Offline JSON Corpus Export, Accessibility CSS).
- **Phase 6 — Multimodal Intelligence:**
  1. **Audio Narration (`audio_tts.py`):** Client-side Web Speech API player (`en-IN`, `te-IN`, `hi-IN`) with Play/Pause/Stop/Replay, speed control, Story vs Meaning switch, and device-voice detection.
  2. **Voice Input (`voice_input.py`):** `st.audio_input` capture, 60s/10MB validation, `faster-whisper` hook, zero audio retention.
  3. **Image Preprocessing & Handwriting OCR (`image_preprocessor.py`, `handwriting_ocr.py`, `ocr_metrics.py`):** EXIF fix, Otsu binarization (`pillow_numpy` + optional `cv2`), honest engine detection (`tesseract` / cached `trocr`), mandatory human confirmation UI, and Levenshtein CER/WER utilities.
  4. **Untrusted Document Extraction (`document_processor.py`):** `.txt`, `.docx` (stdlib XML + zip-bomb guard), `.pdf` (magic-byte + fallback), 5 MB limit, and HTML/prompt-injection stripping.

---

## 2. Verified Commands & Test Results

| Check | Command | Observed Result |
| --- | --- | --- |
| Full Pytest Suite (Phases 1–6) | `python -m pytest -v` | **`33 passed` in 34.77s** |
| Live HTTP Server Probe | `python run_app.py --server.port 8517` | `HEALTH: 200 ok` |

---

## 3. Known Limitations & Cost Register

- **Optional Native Binaries Not Installed Locally:** `tesseract.exe`, `opencv-python`, `pypdf`/`pymupdf`, and `faster-whisper` are not installed in this Python environment (`tesseract_available=False`, `faster_whisper_available=False`); the app reports availability honestly, runs Pillow+NumPy preprocessing and `.txt`/`.docx` extraction out of the box, and lets the user review/edit text before submission.
- **Cost Expenditure:** **₹0** (`COST_REGISTER.md`).

---

## 4. Next Milestone (Phase 7 — Custom Training)

1. Build a curated, leakage-free annotation dataset (`data/annotations/`) with hard negatives across English, Telugu, and Hindi (`train` / `val` / `test` split by `paraphrase_group_id`).
2. Implement reproducible contrastive retrieval fine-tuning (`ml/training/`) with InfoNCE/ranking loss, checkpoints, random seeds, training curves, and reranking experiments (`evaluation/`).
