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

### Option A — Render Free Web Service (`₹0` No Card, Recommended Full-Stack React UI) & HF Spaces Note
- **Manifests:** Root [Dockerfile](../Dockerfile) & [render.yaml](../render.yaml) (`plan: free`, builds React `/app/` + serves FastAPI `/v1/*` + `/pwa/`, binds dynamic `$PORT`, non-root `adhiuser`, CPU-only PyTorch).
- **Suitability:** Runs the complete React + FastAPI + SQLite + RerankerV2 stack in one free Docker container (`750 hrs/month`, `512 MB RAM`, no credit card required on Render's free tier; peak runtime memory measured locally at `242.86 MB`).
- **Update on Hugging Face Docker Spaces:** Hugging Face shifted custom Docker Spaces behind paid PRO subscriptions (`$9/mo`), so **Render Free Web Service** is now the recommended `₹0` host for the full-stack React + FastAPI build.
- **Caveats:**
  - Render Free instances spin down after `15` minutes of inactivity (~`50s` cold start on next request) and reset ephemeral disk on redeploy.
  - Tesseract/Whisper native packages are absent unless explicitly added to the Dockerfile `apt-get` layer.

### Option B — Streamlit Community Cloud (`streamlit_app/app.py`)
- **Manifest:** Root `requirements.txt` includes `--extra-index-url https://download.pytorch.org/whl/cpu` with `torch>=2.5.0,<3.0.0` (compatible across Python 3.11–3.14 cloud containers; `deployment/requirements-cloud.txt` mirrors the CPU index).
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
