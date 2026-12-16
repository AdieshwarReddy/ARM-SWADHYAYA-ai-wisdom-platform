# ARM SWADHYAYA AI — Free Deployment Readiness Guide (₹0 Tier)

**Status:** Deployment configurations verified locally. **Do NOT deploy externally or activate billing without explicit project-owner approval.**

## 1. Measured Footprint (Verified on Disk & Runtime)

| Component | Measured Size / Usage | Notes |
| --- | --- | --- |
| Built React SPA (`frontend_react/dist/`) | `2.38 MB` (`8` files) | Includes `vendor-react`, `vendor-icons`, split app JS (`127.12 kB`), CSS, and bespoke artwork |
| Static PWA (`frontend/`) | `23.8 KB` (`5` files) | Zero-build fallback SPA |
| Verified Corpus & Annotations (`data/`) | `0.99 MB` (`16` files) | `60` verses, `27` stories, `378` v2 + `306` v1 EN/TE/HI queries |
| Backend Python Source (`backend/`) | `315.0 KB` (`69` files) | Pure-Python + FastAPI + scikit-learn + PyTorch CPU |
| Production Reranker (`ml/checkpoints/reranker_v2.pt`) | `< 10 KB` (`193` params) | `contrastive_proj_v1.pt` (`1.77 MB`) excluded from Docker builds via `.dockerignore` |
| Traced Benchmark Memory (`milestone5_benchmark_report.json`) | `193.67 MB` / `242.86 MB` peak | Fits comfortably inside `1 GB–16 GB` CPU containers |

---

## 2. Evaluated Free-Tier Platforms (₹0 Expenditure)

### Option A — Hugging Face Spaces (Docker Space, Recommended Full-Stack MVP)
- **Dockerfile:** `deployment/Dockerfile.hf-spaces` (builds React `/app/` + serves FastAPI `/v1/*` + `/pwa/` on port `7860`, non-root `adhiuser`, CPU-only PyTorch).
- **Suitability:** Runs the complete React + FastAPI + SQLite + RerankerV2 stack in one container at `₹0` on free CPU-basic hardware (`2 vCPU`, `16 GB RAM`, ephemeral filesystem unless persistent storage is attached).
- **Caveats:**
  - Free-tier Spaces sleep after inactivity (cold start ~13s measured locally).
  - Container disk resets on Space rebuilds/restarts — set `ADHI_SESSION_KEY` via Space Secrets if temporary opted-in SQLite sessions are used, and disclose ephemeral storage.
  - Tesseract/Whisper native packages are absent unless explicitly added to the Dockerfile `apt-get` layer.

### Option B — Streamlit Community Cloud (`streamlit_app/app.py`)
- **Manifest:** Root `requirements.txt` includes `--extra-index-url https://download.pytorch.org/whl/cpu` and pins `torch==2.6.0+cpu` on Linux `x86_64` to avoid multi-GB CUDA PyTorch wheel bloat on ~1 GB RAM containers (`deployment/requirements-cloud.txt` mirrors the same CPU index).
- **Suitability:** Serves the 10-screen Streamlit interface (`streamlit_app/app.py`) at `₹0`. Does **not** expose FastAPI `/v1/*` or the React `/app/` UI.

### Option C — Cloudflare Pages / GitHub Pages + External Backend
- **Static Folder:** `frontend_react/dist/` (`2.38 MB`) or `frontend/` (`23.8 KB`).
- **Critical Architectural Constraint:** Cloudflare Pages and GitHub Pages only host static files — they **cannot** execute FastAPI, Python retrieval, `PairwiseRerankerMLP-v2`, OCR, or SQLite.
- **Required Env Wiring for Split Hosting:**
  1. Build React with `VITE_API_BASE_URL=https://<your-backend-origin>` (`frontend_react/src/api.ts`).
  2. Set `CORS_ALLOW_ORIGINS=https://<your-pages-domain>` on the FastAPI host (`backend/app/api/main.py`).

---

## 3. Free-Tier Traffic Reality (Not 99,000 Concurrent)
- Verified single-worker CPU capacity: **`100` concurrent users (`0.0%` error, `42.81 RPS` guidance, `770.23 RPS` cached public reads)**; `500` simultaneous uncached AI bursts exceed single-worker GIL/socket limits (`52.4%` errors).
- Free-tier single-container hosting is appropriate for demos, family testing, and moderate classrooms — **never** claim free tiers support `99,000` simultaneous users. Multi-node horizontal scaling requires Milestone 9 infrastructure (`PostgreSQL + Redis/Valkey + Load Balancer + Worker Autoscaling`).
