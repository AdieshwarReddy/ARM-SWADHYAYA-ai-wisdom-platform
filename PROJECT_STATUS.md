# ADHI TATTVA — Project Status

**Last Updated:** 2026-12-15  
**Current Phase:** Phase 8 — Free Deployment (**Completed & Verified Locally; Public Publishing Pending User Approval**)  
**Next Milestone:** Phase 9 — Scalability (Independent FastAPI Backend, Caching, Async Processing, Local Load Testing, 99,000-User Production Architecture)

---

## 1. Completed Phases Summary

- **Phases 1–7:** Foundation, Hybrid RRF core intelligence, 4-collection verified corpus (27 verses / 14 stories + catalogs + SARIT TEI ingestor), Grounded RAG + safety/citation guards, 9-screen responsive UI, Multimodal OCR/Voice/Web Speech TTS, and 153-query EN/TE/HI dataset + PyTorch Pairwise Reranker (`0.9361` MRR).
- **Phase 8 — Free Deployment:**
  1. **Security Hardening & Rate Limiting:** `.streamlit/config.toml` (`enableXsrfProtection = true`, `enableCORS = true`, `maxUploadSize = 5`), `SlidingWindowRateLimiter`, parameterized SQLite, zero raw-problem logging, loopback-only LLM policy, and `docs/SECURITY.md`.
  2. **Container & CI/CD Readiness:** Non-root `deployment/Dockerfile` with healthcheck, `deployment/.dockerignore`, `.github/workflows/ci.yml`, and `docs/DEPLOYMENT_GUIDE.md`.
  3. **Performance Profiling (`evaluation/profile_performance.py`, `docs/PERFORMANCE_REPORT.md`):** Measured `2,072.44 ms` cold start, `< 0.01 ms` lookup, `11.35 ms` hybrid retrieval, `63.69 ms` full extractive answer, `46.89 ms` image preprocessing, and `41.55 MB` peak traced memory.

---

## 2. Verified Commands & Test Results

| Check | Command | Observed Result |
| --- | --- | --- |
| Full Pytest Suite (Phases 1–8) | `python -m pytest -v` | **`39 passed`** (verified after final edits) |
| Performance Profiler | `python evaluation/profile_performance.py` | Cold start `2.07 s` \| Full answer `63.69 ms` \| Peak `41.55 MB` |
| Live Production Launch Probe | `python run_app.py --server.port 8518` | `HEALTH: 200 ok` |

---

## 3. Known Limitations & Approval Gate

- **Public Deployment Approval Gate:** Per zero-budget and governance rules, external accounts and public hosting (Streamlit Community Cloud / Hugging Face Spaces) have **not** been published yet and await explicit user approval.
- **Cost Expenditure:** **₹0** (`COST_REGISTER.md`).

---

## 4. Next Milestone (Phase 9 — Scalability)

1. Build an independent stateless **FastAPI** service (`backend/app/api/`) exposing `/health`, `/v1/guidance`, `/v1/verses`, `/v1/stories`, and `/v1/daily` with async concurrency controls, caching, and circuit breakers.
2. Run controlled local load tests (`10` -> `100` -> `500` synthetic users) and document actual measured capacity alongside the **99,000-concurrent-user** horizontal production architecture.
