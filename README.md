# ADHI TATTVA (तत्त्व • తత్త్వం)

**Ancient Wisdom. Modern Intelligence.**  
*Parent Initiative:* **ADHI**  
*Mission:* Making timeless Indian wisdom accessible to everyone through responsible artificial intelligence.  
*Core Values:* Knowledge, Dharma, Technology, Compassion, Integrity, and Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Phase: Phase 6 — Multimodal Intelligence

- **10-Screen Multilingual Application (`streamlit_app/app.py`):** *Home & Ask Tattva*, *Daily Shloka & Story*, *Scripture Libraries*, *Story Explorer*, *Character Explorer*, *Spiritual Journal*, *Learning & Quizzes*, *Voice, Handwriting & Docs*, *Saved Wisdom & Privacy*, and *Sources, Verification & Ethics*.
- **Multimodal & Audio Intelligence (`backend/app/ocr/`, `backend/app/speech/`):** Client-side Web Speech API Listen player (`en-IN`, `te-IN`, `hi-IN`), duration-bounded voice capture (`<= 60s`), in-memory image preprocessing (Otsu binarization) + OCR scanner with mandatory user review and CER/WER metrics, and injection-resistant `.txt`/`.docx`/`.pdf` extraction (`<= 5 MB`).
- **Multi-Collection Corpus & Ingestion:** 27 verified verses across Bhagavad Gita, 7-Kanda Valmiki Ramayana, Mahabharata, and 5 Sanskrit Pancha Mahakavyas + 14 authentic stories, SARIT TEI-XML license gating, and Gita–Mahabharata deduplication (`corpus_ingestor.py`).
- **Hybrid Retrieval & Grounded RAG:** Okapi BM25 + dense semantic index + Hybrid RRF (`hybrid_retriever.py`), loopback-only local LLM support with `extractive_grounded` fallback (`rag_generator.py`), post-generation citation/safety guards (`response_validator.py`), and multi-turn follow-ups (`conversation_manager.py`).
- **Privacy & Accessibility:** Ephemeral-default / opt-in SQLite session store (`session_store.py`), Warm Ivory / Deep Navy themes, Large Text mode, and mobile-safe CSS wrapping.
- **Zero-Budget Compliant:** ₹0 expenditure; zero paid APIs.

## Quickstart (Local)

```powershell
cd adhi-tattva
python -m pip install -r requirements.txt
python -m pytest -v
python -m streamlit run streamlit_app/app.py
```

## Documentation

- [PROJECT_STATUS.md](PROJECT_STATUS.md) — Verified progress, commands, test results, and next milestone
- [DATASET_CARD.md](DATASET_CARD.md) — Corpus composition, schema, provenance, and limitations
- [PRIVACY_POLICY.md](PRIVACY_POLICY.md) — Ephemeral defaults, consent, isolation, and deletion guarantees
- [COST_REGISTER.md](COST_REGISTER.md) — Actual ₹0 cost log and future tier boundaries
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — System design and Phase 1 → 9 roadmap
- [docs/LICENSING_RESEARCH.md](docs/LICENSING_RESEARCH.md) — Legal assessment of GRETIL, SARIT, Wikisource, and IITK
- [docs/PHASE1_LEARNING_GUIDE.md](docs/PHASE1_LEARNING_GUIDE.md) — Interview & engineering walkthrough of Phase 1

## License

Application source code is licensed under the [MIT License](LICENSE). Scriptural texts and historical translations retain their respective Public Domain status or documented source licenses in `data/sources.json`.

