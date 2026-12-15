# ADHI TATTVA — Phase 1 Technical Learning & Interview Guide

This guide helps you independently understand, modify, and explain everything built in Phase 1 during technical interviews.

## 1. What We Built in Phase 1

1. **Separated Data & Provenance Architecture (`data/`):** Instead of mixing raw Sanskrit shlokas, historical translations, and AI-friendly summaries into a single blob, `scripture_schema.json` enforces separate fields with explicit licenses and verification statuses.
2. **Automated Corpus & Citation Validation (`corpus_validator.py`):** Every verse and story is validated on startup for duplicate IDs, broken references, and corrupt Unicode. `validate_response_citations()` ensures no response can ever cite a non-existent shloka.
3. **Multilingual Theme + TF-IDF Retriever (`phase1_retriever.py`):** Uses a `char_wb` n-gram (3–5) TF-IDF matrix across English, Telugu, and Hindi fields combined with a multi-label problem lexicon (`classify_problem_themes`).
4. **Safety & Responsible AI Guard (`safety_guard.py`):** Screens inputs for control characters, length limits, prompt-injection HTML/instructions, medical/legal boundary cues, and crisis/self-harm keywords *before* retrieval runs.
5. **Privacy-First Anonymous Session Store (`session_store.py`):** Defaults to in-memory `ephemeral` storage. Disk persistence in SQLite requires explicit opt-in consent, uses random URL-safe tokens, enforces per-session isolation, and supports JSON export and permanent deletion.

## 2. Why These Technology Choices?

- **`TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))` in Phase 1:** Works immediately on CPU with zero downloaded weights and handles agglutinative Telugu (`తెలుగు`) and inflected Hindi (`हिन्दी`) morphology without needing custom stemmers—while giving us a clean baseline to benchmark against Multilingual E5 / BGE embeddings in Phase 2 & 7.
- **Pydantic v2 + JSON Schema:** Gives both cross-language contract definitions (`data/schemas/*.json`) and strict runtime Python validation.
- **Streamlit + Decoupled `backend/app/`:** Allows rapid interactive demonstration in Phase 1 while keeping retrieval, safety, and storage reusable when FastAPI + React are introduced in Phase 9.

## 3. Recommended Hands-On Exercise for You

1. Add one new verified Bhagavad Gita verse (e.g., BG 2.14 or 3.19) to `data/bhagavad_gita/gita_sample.jsonl` following `scripture_schema.json`.
2. Link it to a new or existing story in `data/stories/stories_sample.jsonl`.
3. Run `python -m pytest -v` to confirm your addition passes schema, Unicode, and citation validation.
4. Experiment with weighting (`0.45 * tfidf_score + theme_bonus`) in `phase1_retriever.py` and observe how rankings change for ambiguous queries.

