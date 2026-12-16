# ADHI TATTVA — Cost Register

**Currency:** INR (₹) / USD ($)  
**Zero-Budget Policy:** Target **₹0** additional expenditure for development and initial deployment.

## 1. Actual Expenditure (Phases 1 → 10 & Milestones 1 → 8 Complete)

| Date | Item | Provider / Tool | Cost (INR) | Notes |
| --- | --- | --- | --- | --- |
| 2026-12-16 | Local Python, Git, Streamlit, FastAPI, Uvicorn, PyTorch (CPU), scikit-learn, Cryptography (Fernet), SQLite | Open-Source / Local Machine | ₹0 | All Phases 1–10 and Milestones 1–8 development, training, load testing, encryption, and pytest checks run locally |
| 2026-12-16 | Public-domain Sanskrit & historical translation corpus (`60` verses, `27` stories, `378` v2 + `306` v1 EN/TE/HI annotations) | Wikisource / Internet Archive / Project-Authored CC-BY-4.0 Summaries | ₹0 | Zero paid datasets or paid LLM/OCR/Speech APIs used |
| 2026-12-16 | Split React SPA (`frontend_react/dist/`, `2.38 MB`), PWA (`frontend/`), pure-Python `pypdf`, & HF Spaces/Cloudflare manifests | React/Vite/Tailwind + Pure-Python OSS | ₹0 | Compatible with free HF Spaces Docker (`7860`), Streamlit Cloud (`deployment/requirements-cloud.txt`), and static Pages + `VITE_API_BASE_URL` |
| **Total Actual Spend** | | | **₹0** | **100% Zero-Budget Compliant (No External Paid Hosting Activated)** |

## 2. Potential Future Infrastructure Costs (Informational Only — Not Activated)

| Phase / Scale Target | Component | Free Tier Option | Potential Paid Tier (If Ever Scaled) | Status |
| --- | --- | --- | --- | --- |
| Phase 7 (Training) | Retrieval / LoRA Fine-Tuning | Google Colab / Kaggle Free GPU Quotas | Paid cloud GPU | Not activated |
| Phase 8 (MVP Hosting) | Web App Hosting | Streamlit Community Cloud / HF Spaces (within free limits) | Dedicated cloud VM | Not activated |
| Phase 9 (99,000 Concurrent Target) | Distributed FastAPI + Postgres + Redis + CDN + Load Testing | Architecture & local benchmark only | Multi-region Kubernetes cluster + Managed DB | Architecture only; requires explicit user approval & budget |

