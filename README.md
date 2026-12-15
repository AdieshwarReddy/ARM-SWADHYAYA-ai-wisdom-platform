# ADHI TATTVA (तत्त्व • తత్త్వం)

**Ancient Wisdom. Modern Intelligence.**  
*Parent Initiative:* **ADHI**  
*Mission:* Making timeless Indian wisdom accessible to everyone through responsible artificial intelligence.  
*Core Values:* Knowledge, Dharma, Technology, Compassion, Integrity, and Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Phase: Phase 3 — Complete Knowledge Expansion

- **Multi-Collection Corpus & Structural Catalogs:** Covers **Bhagavad Gita** (18-chapter / 700-verse map + 11 verified verses), **Valmiki Ramayana** (all 7 Kandas + edition-notes catalog), **Mahabharata** (18-Parva catalog + Yaksha Prashna, Vidura Niti, Bhishma teachings), and **Sanskrit Pancha Mahakavyas** (*Raghuvamsha*, *Kumarasambhava*, *Kiratarjuniya*, *Shishupala Vadha*, *Naishadha Charita*), plus **14 structured authentic stories** in **English**, **Telugu (తెలుగు)**, and **Hindi (हिन्दी)**.
- **License-Enforced Ingestion & Deduplication (`ml/preprocessing/corpus_ingestor.py`):** SARIT TEI-XML `<teiHeader>` license check, `unverified_draft` safety gate, and Mahabharata–Bhagavad Gita fingerprint deduplication.
- **Automated Validation (`backend/app/validation/corpus_validator.py`):** Duplicate IDs, canonical refs, Unicode NFC, Gita-in-Mahabharata duplication, and citation verification.
- **Hybrid Retrieval Stack:** Script language detector (`language_detector.py`), query understanding & character extraction (`query_understanding.py`), Okapi BM25 with Indic subwords (`bm25_retriever.py`), pluggable dense semantic index (`semantic_retriever.py`), and weighted Reciprocal Rank Fusion (`hybrid_retriever.py`).
- **Safety & Privacy:** Input/crisis/boundary guard (`safety_guard.py`) and ephemeral-default, opt-in SQLite session manager (`session_store.py`).
- **Multilingual Streamlit App (`streamlit_app/app.py`):** Warm Ivory / Deep Navy themes, Large Text accessibility mode, cross-collection filters, structural catalog viewer, and retrieval ranking transparency.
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

