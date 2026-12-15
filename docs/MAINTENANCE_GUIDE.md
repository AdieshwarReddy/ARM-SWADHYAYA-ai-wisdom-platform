# ADHI TATTVA — Maintenance & Operations Guide

## 1. Routine Verification Commands

```powershell
cd adhi-tattva
# 1. Run full 42-test suite (schemas, retrieval, RAG safety, privacy, API, security)
python -m pytest -v

# 2. Re-run Phase 2 multilingual retrieval benchmark
python evaluation/evaluate_retrieval.py

# 3. Re-run Phase 4 RAG citation & safety audit
python evaluation/evaluate_phase4_generation.py

# 4. Re-run Phase 7 model training & held-out evaluation
python ml/training/train_reranker.py
python evaluation/evaluate_phase7_models.py

# 5. Re-run Phase 8 cold/warm performance profiling
python evaluation/profile_performance.py

# 6. Re-run Phase 9 local synthetic load test (10/100/500 concurrent)
python load_testing/run_load_test.py
```

## 2. Adding New Verified Verses or Stories

1. Verify source license first in `docs/LICENSING_RESEARCH.md` and record the source in `data/sources.json`. Never ingest copyrighted modern translations without written permission.
2. Add records conforming to `data/schemas/scripture_schema.json` or `story_schema.json`.
3. For bulk SARIT TEI-XML ingestion, use `ml/preprocessing/corpus_ingestor.py` (`parse_sarit_tei_xml`), which enforces `<licence>` checks and marks raw imports as `unverified_draft` until reviewed.
4. Run `python -m pytest -v` to verify schema compliance, zero duplicate IDs, zero Mahabharata–Gita duplicates, and valid story-to-verse references.

## 3. Environment Isolation Note

`backend/app/core/env_isolation.py` automatically strips foreign `venv`/`.venv` paths injected via user-site `.pth` files outside `adhi-tattva/`, and `run_app.py` falls back to a local `.streamlit` home inside `data/tmp/` when user profile directories are read-only.

