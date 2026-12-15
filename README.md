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

- **10-Screen Multilingual Application (`streamlit_app/app.py`):** *Home & Ask Tattva*, *Daily Shloka & Story*, *Scripture Libraries*, *Story Explorer & Knowledge Graph* (`141` nodes / `665` semantic edges), *Character Explorer*, *Spiritual Journal*, *Learning & Quizzes*, *Voice, Handwriting & Docs*, *Saved Wisdom & Privacy*, and *Sources, Verification & Ethics*, styled with a color-psychology Light (**Warm Ivory / Trust Navy / Saffron**) and Dark palette.
- **Stateless FastAPI Backend, Mounted PWA & 99k Scaling Architecture ([API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md), [SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md)):** Independent REST API (`run_api.py`) serving endpoints plus the zero-build PWA at `GET /pwa/`, public TTL caching (`public, max-age=3600` across `/v1/verses`, `/v1/stories`, `/v1/graph`), uncached private guidance (`private, no-store`), circuit breaker, concurrency semaphore, Nginx/Compose blueprints, and local 10/100/500 concurrent load-test measurements (`0%` error up to `100` concurrent on 1 worker; `101.23 RPS` / `0%` error on `500` cached reads with overload recovery).
- **Production, Security & Performance ([SECURITY.md](docs/SECURITY.md), [PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md), [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)):** Non-root `deployment/Dockerfile`, GitHub Actions CI, rate limiting, XSRF/CORS hardening, **`50 passed`** test suite, and **`47.59 ms`** warm mean extractive answer latency (`86.78 MB` peak Python memory) across the 51-verse (all 18 Gita chapters + 5 Mahabharata Parvas + 7 Ramayana Kandas + all 5 Mahakavyas) / 23-story / 12-character / 23-theme corpus.
- **Custom ML Training & Live Runtime Reranker ([MODEL_CARD.md](MODEL_CARD.md)):** 306 reviewed EN/TE/HI queries split strictly by `paraphrase_group_id` (`train=189`, `val=54`, `test=63`), PyTorch InfoNCE contrastive negative baseline (disabled), and PyTorch `MarginRankingLoss` pairwise reranker (`PairwiseRerankerMLP`, **0.9163 MRR** / **0.8571 R@1** on 63 unseen held-out test queries) wired live into `StoryGuidanceEngine` and `POST /v1/guidance`.
- **Multimodal, Grounded RAG & Zero-Budget:** Web Speech Listen player, voice validation, Otsu OCR scanner with CER/WER metrics, injection-resistant `.txt`/`.docx`/`.pdf` extraction, Okapi BM25 + Hybrid RRF + PyTorch reranking, `extractive_grounded` fallback, and **₹0** expenditure.

## Quickstart (Local)

```powershell
cd adhi-tattva
python -m pip install -r requirements.txt
python -m pytest -v
python run_app.py        # Streamlit Web UI (http://localhost:8501)
python run_api.py        # FastAPI REST API (http://127.0.0.1:8000/docs)
```

## Documentation

- [PROJECT_STATUS.md](PROJECT_STATUS.md) — Verified progress, Definition-of-Done audit, and test results
- [DATASET_CARD.md](DATASET_CARD.md) — Corpus composition, schema, provenance, and limitations
- [MODEL_CARD.md](MODEL_CARD.md) — ML training, leakage-free splits, and held-out test results
- [PRIVACY_POLICY.md](PRIVACY_POLICY.md) — Ephemeral defaults, consent, isolation, and deletion guarantees
- [COST_REGISTER.md](COST_REGISTER.md) — Actual ₹0 cost log and future tier boundaries
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Complete 10-phase system architecture
- [docs/EVALUATION_SUMMARY.md](docs/EVALUATION_SUMMARY.md) — Consolidated retrieval, RAG, safety, and load metrics
- [docs/ERROR_ANALYSIS_AND_LIMITATIONS.md](docs/ERROR_ANALYSIS_AND_LIMITATIONS.md) — Empirical retrieval error analysis, negative ML baseline findings, and environment limits
- [frontend/index.html](frontend/index.html) — Zero-build decoupled PWA client (GitHub Pages / Cloudflare Pages ready) for FastAPI endpoints
- [docs/SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md) — 99,000-user scaling design & local load benchmarks
- [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) — FastAPI REST endpoint specification
- [docs/SECURITY.md](docs/SECURITY.md) & [docs/PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md) — Hardening & latency profiling
- [docs/USER_MANUAL.md](docs/USER_MANUAL.md) & [docs/MAINTENANCE_GUIDE.md](docs/MAINTENANCE_GUIDE.md) — Operating & extending ADHI TATTVA
- [docs/INTERVIEW_PREP_60_PLUS.md](docs/INTERVIEW_PREP_60_PLUS.md) & [docs/PORTFOLIO_AND_DEMO_GUIDE.md](docs/PORTFOLIO_AND_DEMO_GUIDE.md) — 65 interview Q&As, demo scripts, and resume bullets
- [docs/LICENSING_RESEARCH.md](docs/LICENSING_RESEARCH.md) — Legal assessment of GRETIL, SARIT, Wikisource, and IITK

## License

Application source code is licensed under the [MIT License](LICENSE). Scriptural texts and historical translations retain their respective Public Domain status or documented source licenses in `data/sources.json`.

