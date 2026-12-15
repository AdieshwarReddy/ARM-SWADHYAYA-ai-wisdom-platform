# ADHI TATTVA — Project Status

**Last Updated:** 2026-12-15  
**Current Phase:** Phase 1 — Foundation (**Completed & Verified Locally**)  
**Next Milestone:** Phase 2 — Core Intelligence (BM25 + Dense Multilingual Embeddings, Hybrid RRF Ranking, Expanded Story Engine)

---

## 1. Environment Inspection Summary

- **Operating System:** Windows 11 (`Microsoft Windows NT 10.0.26300.0`, AMD64)
- **CPU / Storage:** 12 logical cores; ~250.5 GB free on C:
- **GPU:** Not detected/accessible via sandbox CIM; PyTorch installed as CPU build (`torch 2.14.1+cpu`)
- **Python:** `3.13.7`
- **Node.js:** `v22.19.0`
- **Git:** `2.51.0.windows.1`
- **Docker:** `29.5.2` (client installed)

---

## 2. Phase 1 Deliverables Completed

1. **Repository & Project Structure (`adhi-tattva/`):** Initialized Git repository with modular `backend/app/`, `data/`, `docs/`, and `streamlit_app/` layout.
2. **Source Licensing Research & Registry:** Documented legal terms for GRETIL, SARIT, Sanskrit Documents, IIT Kanpur Gita Supersite, and Public Domain historical editions (`docs/LICENSING_RESEARCH.md`, `data/sources.json`).
3. **Formal Schemas (JSON Schema + Pydantic v2):**
   - `data/schemas/scripture_schema.json` (separating Sanskrit root text, transliteration, PD translations, and project-authored multilingual summaries)
   - `data/schemas/story_schema.json`
   - `data/schemas/user_session_schema.json`
4. **Verified Phase 1 Seed Corpus:**
   - `data/bhagavad_gita/gita_sample.jsonl`: 8 verified Bhagavad Gita verses (Chapters 2, 6, 18) with Mahabharata Bhishma Parva cross-references
   - `data/ramayana/ramayana_sample.jsonl`: 4 verified Valmiki Ramayana verses (Ayodhya, Aranya, Kishkindha, Sundara Kandas)
   - `data/stories/stories_sample.jsonl`: 7 structured authentic stories in English, Telugu (`తెలుగు`), and Hindi (`हिन्दी`)
5. **Core Backend Modules:**
   - `backend/app/core/config.py`, `backend/app/core/i18n.py`, `backend/app/core/env_isolation.py`
   - `backend/app/database/schemas.py`, `backend/app/database/session_store.py` (ephemeral by default, opt-in SQLite persistence, strict session isolation, JSON export & delete)
   - `backend/app/security/safety_guard.py` (input validation, prompt-injection sanitization, crisis/self-harm prioritization, medical/legal boundary screening)
   - `backend/app/validation/corpus_validator.py` (duplicate, Unicode, and citation verification)
   - `backend/app/retrieval/phase1_retriever.py` (multi-label problem theme classifier + `char_wb` TF-IDF retrieval across EN/TE/HI)
   - `backend/app/stories/story_engine.py` (end-to-end grounded response pipeline)
6. **Streamlit Application (`streamlit_app/app.py` + `run_app.py`):**
   - 5 screens: Ask Tattva, Scripture Library, Story Explorer, Saved Wisdom & Privacy, Sources & Verification
   - Deep Navy / Warm Ivory / Gold / Saffron aesthetic with Light & Dark themes and Large Text accessibility toggle
   - Full English, Telugu, and Hindi UI switching

---

## 3. Verified Commands & Test Results

| Check | Command | Observed Result |
| --- | --- | --- |
| Seed Schema Validation | `python -c "... jsonschema.validate ..."` | `OK: 8 Gita, 4 Ramayana, 7 Stories` |
| Pytest Suite | `python -m pytest -v` | `11 passed` (`test_corpus_validation.py`, `test_i18n_and_safety.py`, `test_retrieval_and_stories.py`, `test_session_privacy.py`) |
| Live HTTP Server Probe | `python run_app.py --server.port 8512` | `HEALTH: 200 ok`, `HOME: 200 1522 title_present: True` |
| Multi-Page Streamlit `AppTest` | `AppTest.from_file('streamlit_app/app.py')` | Zero exceptions across Ask, Library (12 expanders), Stories (7 expanders), Saved/Privacy, About, and Telugu Dark Mode |

---

## 4. Known Limitations & Blockers (Phase 1)

1. **Seed Corpus Scope:** Phase 1 includes 12 verses and 7 stories to prove architecture and grounding; full 700-verse Gita, full Valmiki Ramayana, Mahabharata, and Pancha Mahakavyas belong to Phase 3.
2. **Retrieval Method:** Uses lexical `char_wb` TF-IDF + keyword theme classification rather than dense multilingual semantic embeddings (scheduled for Phase 2).
3. **Extractive Grounded Mode:** No generative LLM or paid API is connected yet; responses are composed directly from verified records (`generation_mode: extractive_grounded`).
4. **Hardware / Sandbox Notes:** Running inside a sandboxed environment without GPU acceleration; `run_app.py` isolates foreign user-site `.venv` paths and provides a local `.streamlit` home fallback when user profile directories are read-only.
5. **Cost Expenditure:** **₹0** (see `COST_REGISTER.md`).

---

## 5. Next Milestone (Phase 2 — Core Intelligence)

1. Expand retrieval to support **BM25 + Multilingual Semantic Embeddings (E5-Small / BGE)** with **Reciprocal Rank Fusion (RRF)** benchmarked against the Phase 1 TF-IDF baseline.
2. Expand curated multilingual test queries (English, Telugu, Hindi) and measure Recall@1, Recall@3, MRR, and latency.
3. Deepen cross-scripture story matching and citation validation.
