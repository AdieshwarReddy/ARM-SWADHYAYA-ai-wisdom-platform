# ADHI TATTVA (तत्त्व • తత్త్వం)

**Ancient Wisdom. Modern Intelligence.**  
*Parent Initiative:* **ADHI**  
*Mission:* Making timeless Indian wisdom accessible to everyone through responsible artificial intelligence.  
*Core Values:* Knowledge, Dharma, Technology, Compassion, Integrity, and Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Phase: Phase 1 — Foundation

- Verified Phase 1 seed corpus: **8 Bhagavad Gita** verses and **4 Valmiki Ramayana** verses with **7 structured authentic stories**, separated into original Sanskrit, IAST transliteration, public-domain / literal English translations, and project-authored meanings in **English**, **Telugu (తెలుగు)**, and **Hindi (हिन्दी)**.
- Formal JSON & Pydantic v2 schemas for scriptures, stories, and privacy-first anonymous sessions.
- Source license registry (`data/sources.json`) and legal/licensing research (`docs/LICENSING_RESEARCH.md`).
- Automated corpus integrity and citation validation (`backend/app/validation/corpus_validator.py`).
- Multi-label problem-theme classifier + TF-IDF character/word retriever (`backend/app/retrieval/phase1_retriever.py`).
- Safety guard for input sanitization, prompt-injection resistance, and crisis-support prioritization (`backend/app/security/safety_guard.py`).
- Privacy-first session manager: ephemeral by default with explicit opt-in SQLite storage, strict session isolation, JSON export, and permanent delete (`backend/app/database/session_store.py`).
- Multilingual Streamlit application (`streamlit_app/app.py`) with Warm Ivory (light) and Deep Navy (dark) themes and Large Text accessibility mode.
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
