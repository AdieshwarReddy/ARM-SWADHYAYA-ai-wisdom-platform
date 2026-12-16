# ADHI TATTVA — Security, Privacy, Performance & Scalability Audit

**Audit Date:** 2026-12-15  
**Scope:** SQLite & privacy controls, application security & responsible AI guardrails, runtime latency/memory, free-tier deployment, and 99,000-user scalability assessment.

---

## 1. Database & User Problem Storage Audit (Section 11)

- **Engine & Location:** Python stdlib `sqlite3` (`data/tmp/adhi_tattva_sessions.db`, `CONFIG.session_db_path`), plus static JSONL files (`51` verses, `23` stories, `306` annotations) for read-only corpus knowledge.
- **Schema (`backend/app/database/session_store.py` L41–55):** Single table `user_sessions`:
  - `session_id TEXT PRIMARY KEY`
  - `payload_json TEXT NOT NULL` (entire `UserSessionRecord` JSON blob: preferences, `saved_verse_ids`, `saved_story_ids`, `reflections`, `conversation_history`, `quiz_scores`)
  - `updated_at TEXT NOT NULL`
  - `retention_expires_at TEXT NOT NULL`
- **Indexes, Migrations & Backups:** Only implicit `PRIMARY KEY` index on `session_id`; **no secondary index** on `retention_expires_at`; **no migration framework** (e.g., Alembic); **no backup mechanism**.
- **Connection & Concurrency Findings (`session_store.py` L78–82, L213–237):**
  - Opens a fresh `sqlite3.connect(str(self.db_path), timeout=5.0)` per operation via `with self._ensure_db() as conn:`.
  - **Bug Verified During Audit:** `with conn:` commits/rolls back transactions in Python `sqlite3`, it does **not** close `conn` automatically (`conn.close()` is missing). During audit script execution on Windows (`gather_audit_facts.py`), this triggered `PermissionError: [WinError 32] The process cannot access the file because it is being used by another process` on temporary DB cleanup.
  - **No WAL Mode:** `PRAGMA journal_mode=WAL` is not configured, limiting concurrent SQLite write throughput under multi-process access.
- **What Is Stored & Privacy Controls:**
  - Ephemeral in-memory storage (`self._ephemeral_sessions`, zero disk writes) is the **strict default** (`consent_granted=False`).
  - With explicit UI consent (`set_consent(session, True)`), user preferences, saved IDs, reflections, conversation turns, and quiz scores persist to `user_sessions` for `7` days (`SESSION_RETENTION_DAYS`).
  - Uploaded images (`preprocess_handwriting_bytes`), audio (`transcribe_audio_bytes` writes only a temp WAV deleted in `finally:` when `faster-whisper` runs), and documents (`extract_from_uploaded_bytes`) are processed in memory and **not permanently stored**.
  - **Session Isolation, Export, Deletion:** 192-bit CSPRNG IDs (`secrets.token_urlsafe(24)`), parameterized `WHERE session_id = ?` queries (verified via cross-session isolation test + `test_session_privacy.py`), full single-session JSON export (`export_session_json`), and immediate deletion (`delete_session` / revoking consent).
  - **Gaps:** (1) `payload_json` has **no encryption at rest** (plaintext SQLite JSON); (2) `7`-day retention expires **lazily on `get_session()` read only** — abandoned expired rows stay on disk until queried; (3) FastAPI endpoints are stateless and do not call `PrivacySessionStore`.

---

## 2. Security & Responsible AI Audit (Section 15)

| Control | Implementation & Evidence | Verified Status & Caveats |
| --- | --- | --- |
| **No Hardcoded Secrets / API Keys** | `.env.example`, `.gitignore`, `test_phase8_security.py` | Verified clean; `.env` not required & excluded from Git. |
| **Input Bounds & Injection Defense** | `safety_guard.py` strips control chars, rejects empty or `>2000` chars (`too_long_error`), strips `<[^>]+>` HTML, flags 5 prompt-injection patterns (`ignore previous instructions`, `pretend you are krishna`, etc.). `document_processor.py` adds 5 MB upload cap, 20 MB DOCX zip-bomb cap, and magic-byte verification (`PK`, `%PDF`). | **Verified working** (`50 passed`, Section 16 `.exe` rejection & injection probes). |
| **SQL Injection Prevention** | Parameterized `?` placeholders in `session_store.py`. | **Verified working** (`test_phase8_security.py`). |
| **XSS & HTTP Security Headers** | FastAPI middleware sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`. `frontend/app.js` uses `textContent` (0 `innerHTML`, 0 `eval`). `streamlit_app/.streamlit/config.toml` enables CORS + XSRF protection. Note: `streamlit_app/app.py` injects HTML via `unsafe_allow_html=True` for cards/SVG—safe for verified static corpus text; any user text must never be interpolated unescaped. | **Verified working.** |
| **Rate Limiting & Overload Control** | `SlidingWindowRateLimiter` (`25/min` Streamlit by `session_id`; `60/min` FastAPI by `X-Session-Token` or client IP). FastAPI uses `asyncio.Semaphore(32)` (0.5s wait -> HTTP `503`). | **Caveats:** Per-process RAM only; `_hits` dictionary never evicts inactive keys (slow memory leak under high unique IP/token churn); IP resolution trusts direct socket IP (no `X-Forwarded-For` support for Nginx/LB deployments). |
| **Sensitive Logging & Training Opt-Out** | FastAPI guidance sets `Cache-Control: private, no-store`; `/metrics/summary` counts totals only; no raw problem logging in code (`test_phase8_security.py`); private conversations are never used for model training. | **Verified.** Note: default Streamlit/Uvicorn console logs record only HTTP paths/warn logs, not POST bodies. |
| **Responsible AI & Spiritual Boundaries** | 12 EN/TE/HI crisis regexes route directly to `status="crisis_priority"` (`primary_story=None`) with helpline info *before* retrieval (`test_i18n_and_safety.py`, Section 16 probe). 20 EN/TE/HI medical/legal keywords trigger `requires_professional_note`. `validate_generated_output()` blocks 6 unsafe divine/supernatural/medical claims and checks cited verses. | **Verified working.** Caveats: `response_validator.py` matches only numeric verse numbers (`\d+\.\d+`) rather than `(work, ref)` tuples, and unknown verse query `"Bhagavad Gita 99.99"` matched theme substring instead of warning non-existent verse. |

---

## 3. Performance Audit (Section 13)

Measured locally on Windows 11 (`12 CPU cores`, Python `3.13.7`, PyTorch `2.14.1+cpu`, commit `a534d9c`, zero GPU):

| Metric | Verified Measurement | Source |
| --- | --- | --- |
| **Application Cold Start (`StoryGuidanceEngine` + corpus + indexes + reranker)** | **`1,828.23 ms`** (`1.83 s`); Uvicorn full API `/ready` boot measured at **`10,863.16 ms`** in load runner | `evaluation/profile_performance.py`, `load_testing/local_load_test_results.json` |
| **Public Scripture Lookup** | **`0.0 ms`** (in-memory dict lookup) | `profile_performance.py` |
| **Hybrid + PyTorch Reranker Retrieval (20-run mean / P95)** | **`6.42 ms`** mean / **`6.89 ms`** P95 (`6.23 ms` in `evaluate_phase7_models.py`) | `profile_performance.py`, `evaluate_phase7_models.py` |
| **Full Grounded Extractive Answer (20-run mean / P95)** | **`47.59 ms`** mean / **`50.72 ms`** P95 (`33–47 ms` across Section 16 queries; older pre-reranker baseline doc had `170.67 ms`) | `profile_performance.py`, `audit_facts.json` |
| **Image Preprocessing (`800x600` Pillow/NumPy Otsu)** | **`19.87 ms`** mean / **`20.56 ms`** P95 | `profile_performance.py` |
| **Python Memory Footprint (`tracemalloc`)** | **`47.24 MB`** current / **`86.78 MB`** peak | `profile_performance.py` |
| **PWA Static Asset Payload (`frontend/*`)** | **`19,370 B` (~`18.9 KB` total)** across `index.html`, `app.js`, `styles.css`, `sw.js`, `manifest.webmanifest` | File stat audit |
| **Live ASR / Live OCR Inference / Live LLM Latency / DB Query Benchmark** | **NOT MEASURED** (ASR/OCR/LLM unavailable/unconfigured; SQLite query latency not separately benchmarked) | `audit_facts.json` |

**Performance Bottlenecks Found:** Uncached `POST /v1/guidance` executes BM25 + dense dot products + PyTorch MLP forward pass synchronously in `asyncio.to_thread` per request (`~31 RPS` max on 1 Windows worker), Streamlit re-executes `app.py` (`@st.cache_resource` helps corpus/engine), and rate-limiter keys are unbounded in RAM.

---

## 4. Scalability Audit — Targeting 99,000 Concurrent Users (Section 12)

### Verified Local Capacity (`load_testing/local_load_test_results.json`, 1 Local Uvicorn Worker)
| Concurrent Clients | Cached `GET /v1/verses` | Uncached `POST /v1/guidance` |
| --- | --- | --- |
| **10** | **`528.35 RPS`**, `16.15 ms` avg (`18.0 ms` P99), **`0.0%` error** | **`31.43 RPS`**, `286.16 ms` avg (`316.37 ms` P99), **`0.0%` error** |
| **100** | **`479.01 RPS`**, `99.44 ms` avg (`193.5 ms` P99), **`0.0%` error** | **`31.04 RPS`**, `1,999.14 ms` avg (`3,172.21 ms` P99), **`0.0%` error** |
| **500** | **`101.23 RPS`**, `2,954.38 ms` avg (`4,749.93 ms` P99), **`0.0%` error** | **`29.96 RPS`**, `10,796.96 ms` avg (`16,631.83 ms` P99), **`54.2%` error** (`271/500` client exceptions), `post_burst_recovery_ok: true` |

### Direct Answers to All 10 Scalability Questions
1. **Current verified concurrent capacity:** **`100` concurrent users with `0.0%` errors** (`31.04 RPS` dynamic guidance, `479.01 RPS` cached reads) on 1 local worker; `500` concurrent cached reads succeeded (`0.0%` error), while `500` concurrent guidance bursts suffered **`54.2%` client errors** (~30 RPS throughput ceiling on CPU threadpool). **99,000 simultaneous users is NOT supported today.**
2. **First bottleneck:** Single-process CPU saturation during synchronous uncached retrieval/inference (`POST /v1/guidance` saturating at ~`30–31 RPS`) + Windows socket accept backlog under `500` simultaneous burst connections.
3. **Can current DB handle concurrent writes?** **No.** Default SQLite rollback journal (`no WAL`, no pooling, unclosed GC handles) locks on concurrent multi-worker writes and is restricted to Streamlit single-instance local use anyway.
4. **Can the model handle simultaneous inference?** `PairwiseRerankerMLP` (193 params) scales well inside a worker (~`6 ms`), but each Python process serializes CPU work cleanly up to `~30 RPS`/worker. Heavy future E5/Whisper/LLM inference would require dedicated worker queues and GPUs.
5. **Can current deployment scale horizontally?** Partially for FastAPI stateless `/v1/guidance` *if* Redis is wired; today **no**, because `PublicTTLCache`, `SlidingWindowRateLimiter`, `CircuitBreaker`, and SQLite are process-local in memory (`docker-compose.scale.yml` defines `valkey`, but backend Python does not connect to it; `CircuitBreaker` is unwired in `main.py`). Streamlit requires sticky sessions and cannot horizontally load-balance naively without Redis session store.
6. **Changes needed for 99,000 concurrent users:** Global CDN serving PWA & cached public scripture JSON (`GET /v1/*`), distributed Redis/Valkey cluster for shared cache & rate limiting, actually wiring `CircuitBreaker` + graceful overload degradation, migrating `user_sessions` to PostgreSQL + PgBouncer + read replicas, K8s HPA across 20–40 FastAPI pods (~48+ workers estimated for ~1,500 dynamic RPS), async background queues (OCR/Speech/LLM), and Prometheus/Grafana observability.
7. **Features surviving heavy load:** Static PWA UI + cached public scripture/story/daily/KG lookups (`PublicTTLCache` + CDN) continue serving at low cost while dynamic RAG/OCR/ASR degrade or queue cleanly.
8. **Estimated infrastructure assumptions (`SCALABILITY_ARCHITECTURE_99K.md`):** Assumes 99,000 connected users generate ~2,000–3,000 aggregate RPS (`~75%` cacheable reads, `~500–750` dynamic `/v1/guidance` RPS). Not live-tested; requires multi-node Kubernetes cluster + managed Redis + managed PostgreSQL + Load Balancers.
9. **Can initial version remain free (₹0)?** **Yes** for local usage, GitHub Actions CI, and low-traffic MVP hosting on Streamlit Community Cloud / Hugging Face Spaces CPU Basic / Cloudflare Pages / GitHub Pages (subject to sleep/idle cold starts & RAM limits). **No** for 99,000 simultaneous users — no free tier provides multi-node load balancing, high-throughput Redis/Postgres, or sustained 1,500+ RPS compute.
10. **Future cost drivers:** Multi-node cloud VMs/K8s, managed Redis & PostgreSQL, multi-AZ egress bandwidth, optional GPU pods for Whisper/TrOCR/LLM inference, and monitoring SaaS.

---

## 5. Free Deployment & Zero-Budget Audit (Section 14)

- **Actual Spend:** **₹0** (`COST_REGISTER.md`). Zero paid APIs, paid DBs, vector DB SaaS, speech/OCR SaaS, or paid compute used.
- **Readiness by Free-Tier Candidate:**
  - **Streamlit Community Cloud:** Primary MVP ready (`streamlit_app/app.py`, `.streamlit/config.toml`), **caveat:** `requirements.txt` pins `torch>=2.5.0,<3.0.0` without `--extra-index-url https://download.pytorch.org/whl/cpu` inside `requirements.txt` itself (unlike `Dockerfile`/CI), so Linux PyPI install could pull the oversized CUDA PyTorch wheel unless constrained during deploy.
  - **Hugging Face Spaces (Docker SDK):** `deployment/Dockerfile` ready (non-root `adhiuser`, CPU PyTorch index), note HF Docker expects port `7860` or `app_port: 8501` in Space YAML metadata.
  - **Cloudflare Pages / GitHub Pages (PWA):** `frontend/` (`19 KB` static bundle) ready for static hosting **only once** `app.js` `GuidanceResponse` parsing bugs + external `CORS` origins in `main.py` are updated.
  - **Colab / Kaggle Free GPU:** Ready for `train_e5_contrastive_hf.py` (unrun locally).

