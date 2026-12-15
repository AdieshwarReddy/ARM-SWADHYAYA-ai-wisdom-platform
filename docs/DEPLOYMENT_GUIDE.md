# ADHI TATTVA — Free Deployment Guide

**Zero-Budget Policy:** ₹0 expenditure; never activate paid billing or publish externally without explicit project-owner approval.

---

## 1. Local Production-Mode Launch (Verified)

```powershell
cd adhi-tattva
python run_app.py --server.port 8501
```

Production defaults in `.streamlit/config.toml`:
- `headless = true`
- `enableCORS = true` (required alongside XSRF protection in Streamlit)
- `enableXsrfProtection = true`
- `maxUploadSize = 5` (5 MB upload cap matching backend validator)
- `gatherUsageStats = false`

---

## 2. Free-Tier Public Hosting Candidates (Requires Owner Approval Before Publishing)

| Platform | Free Tier Constraints (Verify Current Terms Before Deploying) | Suitability for ADHI TATTVA | Notes |
| --- | --- | --- | --- |
| **Streamlit Community Cloud** | Free public apps linked to GitHub repo; ~1 GB RAM limit; sleeps when idle (cold-start delay) | **Primary MVP Candidate** | Fits our lightweight CPU stack (`extractive_grounded` + BM25/TF-IDF/LSA + reranker MLP) well under 1 GB RAM |
| **Hugging Face Spaces (Docker / Streamlit SDK)** | Free CPU Basic tier (2 vCPU, 16 GB RAM, public Space; sleeps after 48h inactivity) | **Strong Alternative (Docker-ready)** | Uses `deployment/Dockerfile` or Streamlit SDK directly |
| **GitHub Pages / Cloudflare Pages** | Static frontend hosting only | Future Phase 9 static React frontend | Not applicable to Python Streamlit runtime |

### Pre-Publish Checklist (Streamlit Community Cloud)
1. Confirm `.env` and `data/tmp/*.db` are gitignored (verified in `.gitignore`).
2. Confirm `requirements.txt` contains zero private/paid SDKs (`₹0` compliant).
3. Point Streamlit Community Cloud main file path to `streamlit_app/app.py` (or `run_app.py`).
4. Verify `/_stcore/health` returns `200 ok` and run `test_phase8_security.py` before going live.

