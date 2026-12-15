# ADHI TATTVA (तत्त्व • తత్త్వం)

**Ancient Wisdom. Modern Intelligence.**  
*Parent Initiative:* **ADHI**  
*Mission:* Making timeless Indian wisdom accessible to everyone through responsible artificial intelligence.  
*Core Values:* Knowledge, Dharma, Technology, Compassion, Integrity, and Seva.

---

## Overview

**ADHI TATTVA** is an explainable, multilingual, and privacy-first AI knowledge intelligence platform grounded in authentic Indian scriptures and classical literature. Rather than returning generic motivational quotes or unverified LLM outputs, ADHI TATTVA understands a user's real-life situation, identifies underlying themes, retrieves verified authentic stories and passages, validates every citation against the corpus, and offers practical, compassionate reflection.

> **Educational & Reflective Companion Notice:** ADHI TATTVA is an educational and reflective platform. It never claims divine authority and is not a substitute for qualified medical, psychological, financial, or legal professionals.

## Current Phase: Phase 9 — Scalability & Independent API

- **10-Screen Multilingual Application (`streamlit_app/app.py`):** *Home & Ask Tattva*, *Daily Shloka & Story*, *Scripture Libraries*, *Story Explorer*, *Character Explorer*, *Spiritual Journal*, *Learning & Quizzes*, *Voice, Handwriting & Docs*, *Saved Wisdom & Privacy*, and *Sources, Verification & Ethics*.
- **Stateless FastAPI Backend & 99k Scaling Architecture ([API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md), [SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md)):** Independent REST API (`run_api.py`), public TTL caching (`public, max-age=3600`), uncached private guidance (`private, no-store`), circuit breaker, concurrency semaphore, Nginx/Compose blueprints, and local 10/100/500 concurrent load-test measurements (`498 RPS` cached / `47 RPS` guidance at 0% error up to 100 concurrent on 1 worker).
- **Production, Security & Performance ([SECURITY.md](docs/SECURITY.md), [PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md), [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)):** Non-root `deployment/Dockerfile`, GitHub Actions CI, rate limiting, XSRF/CORS hardening, and `63.69 ms` warm full answer latency.
- **Custom ML Training & Evaluation ([MODEL_CARD.md](MODEL_CARD.md)):** 153 reviewed EN/TE/HI queries split strictly by `paraphrase_group_id` (`train=90`, `val=27`, `test=36`), PyTorch InfoNCE contrastive baseline, and PyTorch `MarginRankingLoss` pairwise reranker (**0.9361 MRR** on held-out test queries).
- **Multimodal, Grounded RAG & Zero-Budget:** Web Speech Listen player, voice validation, Otsu OCR scanner with CER/WER metrics, injection-resistant `.txt`/`.docx`/`.pdf` extraction, Okapi BM25 + Hybrid RRF, `extractive_grounded` fallback, and **₹0** expenditure.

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

