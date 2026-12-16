# ADHI TATTVA (तत्त्व • తత్త్వం)

**Ancient Wisdom. Modern Intelligence.**  
*Parent Initiative:* **ADHI**  
*Mission:* Making timeless Indian wisdom accessible to everyone through responsible artificial intelligence.  
*Core Values:* Knowledge, Dharma, Technology, Compassion, Integrity, and Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Phase: Phase 10 — Engineering Complete (Phases 1–10 Verified Locally)

- **React + TypeScript + Tailwind CSS Web App (`frontend_react/`, mounted at `/app/`):** Dedicated modern SPA featuring the `#101A29` / `#FAF5E9` / `#C6A064` / `#D68B42` / `#426B58` palette, bespoke non-watermarked artwork, ChatGPT-simple Ask composer with inline scan/voice controls, mobile bottom bar, SVG Knowledge Graph, Spiritual Journal, Quizzes, and privacy-safe System Telemetry.
- **10-Screen Streamlit App (`streamlit_app/app.py`):** *Home & Ask Tattva*, *Daily Shloka & Story*, *Scripture Libraries*, *Story Explorer & Knowledge Graph* (`141` nodes / `665` semantic edges), *Character Explorer*, *Spiritual Journal*, *Learning & Quizzes*, *Voice, Handwriting & Docs*, *Saved Wisdom & Privacy*, and *Sources, Verification & Ethics*.
- **Stateless FastAPI Backend, Mounted PWA & 99k Scaling Architecture ([API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md), [SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md)):** Independent REST API (`run_api.py`) serving endpoints plus `/app/` (React) and `/pwa/` (fixed zero-build PWA), public TTL caching (`public, max-age=3600`), uncached private guidance & sessions (`private, no-store`), active thread-safe `CircuitBreaker`, SQLite WAL opt-in store, concurrency semaphore, Nginx/Compose blueprints, and local 10/100/500 concurrent load benchmarks (`0%` error up to `100` concurrent on 1 worker).
- **Production, Security & Performance ([SECURITY.md](docs/SECURITY.md), [PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md), [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)):** Non-root `deployment/Dockerfile`, GitHub Actions CI, rate limiting, XSRF/CORS hardening, **`51 passed`** test suite, and **`47.59 ms`** warm mean extractive answer latency (`86.78 MB` peak Python memory) across the 51-verse / 23-story / 12-character / 23-theme corpus.
- **Custom ML Training & Live Runtime Reranker ([MODEL_CARD.md](MODEL_CARD.md)):** 306 reviewed EN/TE/HI queries split strictly by `paraphrase_group_id` (`train=189`, `val=54`, `test=63`), PyTorch InfoNCE contrastive negative baseline (disabled), and PyTorch `MarginRankingLoss` pairwise reranker (`PairwiseRerankerMLP`, **0.9163 MRR** / **0.8571 R@1** on 63 unseen held-out test queries) wired live into `StoryGuidanceEngine` and `POST /v1/guidance`.
- **Multimodal, Grounded RAG & Zero-Budget:** Web Speech Listen player, voice validation, Otsu OCR scanner with CER/WER metrics, injection-resistant `.txt`/`.docx`/`.pdf` extraction, Okapi BM25 + Hybrid RRF + PyTorch reranking, `extractive_grounded` fallback, and **₹0** expenditure.

## Quickstart (Local)

```powershell
cd adhi-tattva
python -m pip install -r requirements.txt
npm --prefix frontend_react install
npm --prefix frontend_react run build
python -m pytest -v
python run_api.py        # FastAPI + React UI (http://127.0.0.1:8000/app/) & PWA (/pwa/)
python run_app.py        # Streamlit Web UI (http://127.0.0.1:8501)
```

## Documentation & Audit Reports

- [CHATGPT_HANDOVER.md](CHATGPT_HANDOVER.md) — 32-section self-contained technical handover for independent AI review
- [PROJECT_AUDIT_REPORT.md](PROJECT_AUDIT_REPORT.md) & [FEATURE_STATUS.md](FEATURE_STATUS.md) — Full workspace audit, Section 16 live probe results, and 21-row feature completion matrix
- [CURRENT_TECH_STACK.md](CURRENT_TECH_STACK.md), [DATASET_AND_MODEL_REPORT.md](DATASET_AND_MODEL_REPORT.md), [ARCHITECTURE_REPORT.md](ARCHITECTURE_REPORT.md), [UI_UX_AUDIT.md](UI_UX_AUDIT.md), [SECURITY_AND_SCALABILITY_REPORT.md](SECURITY_AND_SCALABILITY_REPORT.md) — Deep component audits
- [PROJECT_STATUS.md](PROJECT_STATUS.md) — Verified progress, Definition-of-Done audit, and test results
- [DATASET_CARD.md](DATASET_CARD.md) — Corpus composition, schema, provenance, and limitations
- [MODEL_CARD.md](MODEL_CARD.md) — ML training, leakage-free splits, and held-out test results
- [PRIVACY_POLICY.md](PRIVACY_POLICY.md) — Ephemeral defaults, consent, isolation, and deletion guarantees
- [COST_REGISTER.md](COST_REGISTER.md) — Actual ₹0 cost log and future tier boundaries
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Complete 10-phase system architecture
- [docs/EVALUATION_SUMMARY.md](docs/EVALUATION_SUMMARY.md) — Consolidated retrieval, RAG, safety, and load metrics
- [docs/ERROR_ANALYSIS_AND_LIMITATIONS.md](docs/ERROR_ANALYSIS_AND_LIMITATIONS.md) — Empirical retrieval error analysis, negative ML baseline findings, and environment limits
- [frontend_react/](frontend_react/src/App.tsx) & [frontend/index.html](frontend/index.html) — React + TypeScript + Tailwind SPA (`/app/`) and zero-build decoupled PWA (`/pwa/`)
- [docs/SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md) — 99,000-user scaling design & local load benchmarks
- [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) — FastAPI REST endpoint specification
- [docs/SECURITY.md](docs/SECURITY.md) & [docs/PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md) — Hardening & latency profiling
- [docs/USER_MANUAL.md](docs/USER_MANUAL.md) & [docs/MAINTENANCE_GUIDE.md](docs/MAINTENANCE_GUIDE.md) — Operating & extending ADHI TATTVA
- [docs/INTERVIEW_PREP_60_PLUS.md](docs/INTERVIEW_PREP_60_PLUS.md) & [docs/PORTFOLIO_AND_DEMO_GUIDE.md](docs/PORTFOLIO_AND_DEMO_GUIDE.md) — 65 interview Q&As, demo scripts, and resume bullets
- [docs/LICENSING_RESEARCH.md](docs/LICENSING_RESEARCH.md) — Legal assessment of GRETIL, SARIT, Wikisource, and IITK

## License

Application source code is licensed under the [MIT License](LICENSE). Scriptural texts and historical translations retain their respective Public Domain status or documented source licenses in `data/sources.json`.

