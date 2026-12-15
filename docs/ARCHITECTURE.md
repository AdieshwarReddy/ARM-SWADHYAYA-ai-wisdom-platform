# ADHI TATTVA — System Architecture

**Tagline:** Ancient Wisdom. Modern Intelligence.  
**Current Stage:** Phase 1 — Foundation (Verified Seed Corpus, Schemas, Story-Based Retrieval Prototype, Privacy-First Sessions, Multilingual Foundations)

## 1. Architectural Principles

1. **Zero-Hallucination Canonical Grounding:** Original Sanskrit verses, IAST transliterations, and public-domain historical translations are stored in a verified corpus and validated by `verse_id` / `canonical_ref`. Language models never generate or alter canonical shlokas.
2. **Separation of Provenance Layers:** Original Sanskrit text, public-domain historical translation, traditional context, and project-authored multilingual meanings/practical guidance are stored in distinct schema fields with explicit license and verification metadata.
3. **Privacy-First Anonymous Sessions:** No mandatory login. User interactions default to ephemeral in-memory state; local SQLite persistence requires explicit opt-in consent and provides one-click export and permanent deletion.
4. **Incremental Modular Evolution:** Core domain logic (`backend/app/`) is strictly decoupled from the Phase 1 UI (`streamlit_app/app.py`) so future phases (FastAPI REST API, FAISS/E5 hybrid retrieval, OCR, speech, React frontend) reuse the exact same backend modules.
5. **Zero-Budget Operation:** Phase 1 runs 100% locally with zero paid API calls or external cloud dependencies.

## 2. Phase 1 End-to-End Request Flow

```mermaid
flowchart TD
    U["User Problem Input (EN / TE / HI)"] --> SG["Safety Guard (Distress / Medical / Boundary Check)"]
    SG -->|High-Risk Distress| SR["Prioritized Safety Support & Helplines"]
    SG -->|Safe Reflective Query| TD["Theme & Situation Classifier (Multi-Label)"]
    TD --> RE["Story & Verse Retriever (TF-IDF + Theme Overlap)"]
    RE --> CV["Citation Validator (Verify IDs Against Corpus)"]
    CV --> RB["Grounded Response Builder (Concise / Detailed / Story-Only)"]
    RB --> UI["Multilingual Streamlit UI + Session Controls"]
```

## 3. Target Platform Evolution (Phases 1 → 9)

```mermaid
flowchart LR
    P1["Phase 1: Verified Seed + TF-IDF Retriever + Streamlit"] --> P2["Phase 2-3: Full Corpus + BM25/Dense Hybrid + Cross-Scripture"]
    P2 --> P4["Phase 4-6: Grounded RAG + OCR + Speech + Audio TTS"]
    P4 --> P7["Phase 7-8: Contrastive Retrieval Fine-Tuning + Free MVP Deploy"]
    P7 --> P9["Phase 9: FastAPI + Redis + Postgres + CDN (99k Target Design)"]
```

## 4. Module Responsibilities

| Module | Path | Responsibility |
| --- | --- | --- |
| Configuration | `backend/app/core/config.py` | Central settings, paths, zero-budget & safety defaults |
| Internationalization | `backend/app/core/i18n.py` | Modular UI dictionary for English (`en`), Telugu (`te`), Hindi (`hi`) |
| Schemas | `backend/app/database/schemas.py` | Pydantic v2 validation models matching JSON schemas |
| Privacy Session Store | `backend/app/database/session_store.py` | Ephemeral-by-default and consented SQLite storage with isolation, export, and delete |
| Safety Guard | `backend/app/security/safety_guard.py` | Input sanitization, prompt-injection stripping, distress/medical boundary detection |
| Corpus Validator | `backend/app/validation/corpus_validator.py` | Duplicate detection, Unicode/identifier checks, citation verification |
| Retriever | `backend/app/retrieval/phase1_retriever.py` | Multi-label theme classification + TF-IDF & keyword scoring across stories and verses |
| Story Engine | `backend/app/stories/story_engine.py` | Composes verified story + shloka + citation + practical guidance in chosen mode & language |
| Streamlit App | `streamlit_app/app.py` | Calm Deep Navy / Warm Ivory / Gold UI with theme toggle, large-text mode, and library explorer |

