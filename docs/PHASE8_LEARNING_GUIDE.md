# ADHI TATTVA — Phase 8 Technical Learning & Interview Guide

## 1. What We Built in Phase 8

1. **Production Hardening (`.streamlit/config.toml`, `rate_limiter.py`, `docs/SECURITY.md`):** Enabled Streamlit XSRF protection + strict CORS, 5 MB upload cap, thread-safe per-session sliding-window rate limiting (`25 req / 60s`), parameterized SQLite queries, and zero PII logging.
2. **Container & CI Automation (`deployment/Dockerfile`, `.github/workflows/ci.yml`):** Built a non-root (`USER adhiuser`) slim Python 3.13 container with `/_stcore/health` probe and GitHub Actions workflow running `pytest` + Phase 4 safety validation.
3. **Cold/Warm Profiling (`evaluation/profile_performance.py`, `docs/PERFORMANCE_REPORT.md`):** Measured `2.07 s` cold start, `11.35 ms` warm hybrid retrieval, `63.69 ms` full extractive answer, and `41.55 MB` peak traced memory.

## 2. Interview Talking Points

- **Why test cold-start separately from warm-start?** First-request latency includes reading JSONL files and fitting BM25/TF-IDF/SVD matrices (`2.07 s`), whereas subsequent cached requests run in `11–64 ms`. Separating them prevents misleading P50/P95 benchmarks.
- **Why was `enableCORS=false` incompatible with `enableXsrfProtection=true`?** Streamlit's XSRF cookie protection relies on CORS origin checks; testing the live server caught the override warning so we fixed `enableCORS = true`.

