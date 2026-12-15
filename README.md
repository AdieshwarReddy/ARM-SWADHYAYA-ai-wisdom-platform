# ADHI TATTVA (तत्त्व • తత్త్వం)

**Ancient Wisdom. Modern Intelligence.**  
*Parent Initiative:* **ADHI**  
*Mission:* Making timeless Indian wisdom accessible to everyone through responsible artificial intelligence.  
*Core Values:* Knowledge, Dharma, Technology, Compassion, Integrity, and Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Phase: Phase 2 — Core Intelligence

- Verified seed corpus: **8 Bhagavad Gita** verses and **4 Valmiki Ramayana** verses with **7 structured authentic stories**, separated into original Sanskrit, IAST transliteration, public-domain / literal English translations, and project-authored meanings in **English**, **Telugu (తెలుగు)**, and **Hindi (हिन्दी)**.
- Formal JSON & Pydantic v2 schemas for scriptures, stories, and privacy-first anonymous sessions.
- Source license registry (`data/sources.json`) and legal/licensing research (`docs/LICENSING_RESEARCH.md`).
- Automated corpus integrity and citation validation (`backend/app/validation/corpus_validator.py`).
- **Phase 2 Hybrid Retrieval Stack:** Script language detector (`language_detector.py`), query understanding & character extraction (`query_understanding.py`), Okapi BM25 with Indic subwords (`bm25_retriever.py`), pluggable dense semantic index (`semantic_retriever.py`), and weighted Reciprocal Rank Fusion (`hybrid_retriever.py`).
- **Benchmark Verified (`evaluation/evaluate_retrieval.py`):** Across 45 EN/TE/HI queries, `hybrid_rrf` achieves **0.9333 Story R@1**, **0.9481 Story MRR**, and **0.7907 Verse MRR** (vs. `0.8889` / `0.9285` / `0.7341` TF-IDF baseline).
- Safety guard (`backend/app/security/safety_guard.py`) and privacy-first session manager (`backend/app/database/session_store.py`).
- Multilingual Streamlit application (`streamlit_app/app.py`) with Warm Ivory (light) and Deep Navy (dark) themes, Large Text accessibility mode, cross-scripture perspective, and retrieval ranking transparency.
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

