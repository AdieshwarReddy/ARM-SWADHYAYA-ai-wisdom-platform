---
title: ARM SWADHYAYA AI
emoji: 🕉️
colorFrom: indigo
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

# ARM SWADHYAYA AI (`ADHI TATTVA` · स्वाध्याय · స్వాధ్యాయం)

**Ancient Wisdom. Modern Intelligence.**  
*Discover Yourself Through Ancient Wisdom.*  
*Core Values:* Knowledge · Dharma · Self-Discovery · Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Stage: Milestones 1–9 Complete (Verified Locally, ₹0 Cost)

- **React + TypeScript + Tailwind CSS Web App (`frontend_react/`, mounted at `/app/`):** Dedicated modern SPA featuring the `#101A29` / `#FAF5E9` / `#C6A064` / `#D68B42` / `#426B58` palette, bespoke non-watermarked artwork, ChatGPT-style Home `QuestionComposer`, multi-turn conversation thread with `AbortController` Stop, inline `MultimodalReviewPanel` (`Camera`/`Upload` rotation + Otsu, pure-Python `pypdf`/`.txt`/`.docx`/`.webp` sanitization, `MediaRecorder` mic + Web Speech STT), `AudioPlayerBar` narration controls, Scripture Library completeness cards (`Bhagavad Gita 32/700 = 4.6%`, partial epic labels) & chapter filters, Story Explorer + Character Explorer KG Dossiers, Cross-Scripture Research Comparison (`/v1/research/cross-scripture`), interactive Flip Flashcards & Verified Quiz explanations, Saved Wisdom resolution, Individual Journal reflection CRUD, mobile bottom bar, and Dark/Light + Large Text modes.
- **10-Screen Streamlit App (`streamlit_app/app.py`):** Preserved alternative interface covering *Home & Ask Tattva*, *Daily Shloka & Story*, *Scripture Libraries*, *Story Explorer & Knowledge Graph* (`155` nodes / `775` edges), *Character Explorer*, *Spiritual Journal*, *Learning & Quizzes*, *Voice, Handwriting & Docs*, *Saved Wisdom & Privacy*, and *Sources, Verification & Ethics*.
- **Stateless FastAPI Backend, Offline PWA & 99k Scaling Blueprint ([API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md), [SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md)):** Independent REST API (`run_api.py`, split React vendor chunks) serving `/v1/*` endpoints plus `/app/` (React) and `/pwa/` (`frontend/sw.js` stale-while-revalidate strictly for public endpoints), public TTL caching (`public, max-age=3600`), uncached private guidance & sessions (`private, no-store`), active thread-safe `CircuitBreaker`, `max_concurrent_inference=12` backpressure, encrypted opt-in SQLite WAL store, and local 10/100/500 concurrent benchmarks (`770.23 RPS` cached reads / `42.81 RPS` guidance at `100` concurrent `0.0%` error; single-worker GIL ceiling documented at `500` bursts).
- **Security & Privacy Encryption ([SECURITY.md](docs/SECURITY.md), [PRIVACY_POLICY.md](PRIVACY_POLICY.md)):** Anonymous RAM-only default sessions (`0` bytes on disk), **Fernet (`ENC1:` AES-128-CBC + HMAC-SHA256) encryption at rest** for opted-in SQLite sessions, decoded upload caps (`413` over `5 MB` doc/img or `10 MB` audio), strict session-token regex validation + IP flood limiter, `Referrer-Policy`/`Permissions-Policy`/`nosniff`/`DENY` headers, and **`77 passed`** automated tests.
- **Custom ML Training & Live Runtime Reranker ([MODEL_CARD.md](MODEL_CARD.md)):** `378` reviewed EN/TE/HI `v2` queries (`126/126/126`) split strictly by `paraphrase_group_id` (`train=225`, `val=72`, `test=81`, zero leakage; `306` v1 preserved), plus Roman Telugu & Hinglish phrase normalization (`expand_roman_indic_hints`), PyTorch InfoNCE contrastive negative baseline (disabled), and **PyTorch `PairwiseRerankerMLP-v2`** (`reranker_v2.pt`, `193` params, **`0.9403 MRR` / `0.8889 R@1` / `0.9877 R@3` / `11.62 ms`** on 81 unseen held-out test queries) wired live into `StoryGuidanceEngine` and `POST /v1/guidance`. Ready-to-run Colab notebook at [ARM_SWADHYAYA_Colab_FineTune_E5.ipynb](ml/training/ARM_SWADHYAYA_Colab_FineTune_E5.ipynb).
- **Free Deployment Manifests ([FREE_DEPLOYMENT_GUIDE.md](deployment/FREE_DEPLOYMENT_GUIDE.md), [COST_REGISTER.md](COST_REGISTER.md)):** Single-container Hugging Face Spaces Dockerfile ([Dockerfile.hf-spaces](deployment/Dockerfile.hf-spaces), port `7860`, non-root), CPU-only Streamlit Cloud manifest ([requirements-cloud.txt](deployment/requirements-cloud.txt)), `CORS_ALLOW_ORIGINS` env support for split static Pages, and **₹0** expenditure.

## Unified Architecture (No Manual Linking Needed)

Frontend, Backend, and Database already run **together inside one process** on port `8000`:

1. **Frontend + Backend (`run_api.py`):** FastAPI serves both the `/v1/*` AI endpoints and the built React SPA at `http://127.0.0.1:8000/app/` (`frontend_react/dist/`) using relative same-origin API calls (`""`), so there is zero CORS configuration or separate frontend server linking needed.
2. **Database (`data/*` + `data/tmp/adhi_tattva_sessions.db`):** Public scriptures & stories load automatically from versioned JSONL files (`data/`). User sessions stay ephemeral in RAM by default and automatically use embedded **SQLite WAL + Fernet (`ENC1:`) encryption at rest** when consent is enabled — **zero external database server (MySQL/Postgres) setup is required** for single-node local or free MVP hosting.

## One-Click Quickstart (Local)

- **Easiest (Windows double-click or terminal):** Double-click [START_ARM_SWADHYAYA.bat](START_ARM_SWADHYAYA.bat) or run:
  ```powershell
  cd adhi-tattva
  python start_arm_swadhyaya.py
  ```
  This automatically detects if the server is already running (avoiding duplicate port errors), builds the React SPA if needed, starts the unified server (`127.0.0.1:8000`), waits for `/ready`, and opens `http://127.0.0.1:8000/app/` immediately.

- **Manual / Development Commands:**
  ```powershell
  cd adhi-tattva
  python -m pip install -r requirements.txt
  npm --prefix frontend_react install
  npm --prefix frontend_react run build
  python -m pytest -v
  python run_api.py        # FastAPI + React UI (http://127.0.0.1:8000/app/) & PWA (/pwa/)
  python run_app.py        # Alternative Streamlit UI (http://127.0.0.1:8501)
  ```

## How to Deploy Free (₹0)

Full details live in [deployment/FREE_DEPLOYMENT_GUIDE.md](deployment/FREE_DEPLOYMENT_GUIDE.md):

- **Option 1 — Render Web Service (Docker, Recommended Full-Stack React UI, ₹0 No Card):** Sign in at `https://render.com` with GitHub → **New + → Web Service** → select this repository (`ARM-SWADHYAYA-ai-wisdom-platform`). Render reads [render.yaml](render.yaml) & [Dockerfile](Dockerfile) (`plan: free`, `512 MB RAM`, no credit card required), builds the **ARM SWADHYAYA AI** React SPA + FastAPI backend, and opens `/` straight into `/app/`. *(Note: Hugging Face Docker Spaces now require a paid PRO plan; Streamlit Cloud below remains ₹0 for the Streamlit UI.)*
- **Option 2 — Streamlit Community Cloud:** Connect GitHub repo → set **Main file path** to `streamlit_app/app.py` (root `requirements.txt` supports Python 3.11–3.14 via `--extra-index-url https://download.pytorch.org/whl/cpu`).
- **Option 3 — Cloudflare Pages + External Backend:** Static hosts cannot run Python/FastAPI; build `frontend_react` with `VITE_API_BASE_URL=https://<your-backend-url>` and set `CORS_ALLOW_ORIGINS=https://<your-pages-url>` on the backend.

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

