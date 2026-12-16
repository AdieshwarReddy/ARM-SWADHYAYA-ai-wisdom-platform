# ADHI TATTVA (ARM SWADHYAYA AI) — Complete Self-Contained Handover for ChatGPT

> **How to use this document:** Upload this file directly to ChatGPT. Every fact, metric, path, bug, schema, and command below was verified directly inside the local VS Code workspace (`c:\Users\mogil\OneDrive\Desktop\ARM SWADAYAM AI\adhi-tattva`, branch `master`, commit `564dc4b`) on **2026-12-15**, with zero fabricated outputs or secrets.

---

## 1. Project Objective
Build **ADHI TATTVA** (*तत्त्व / తత్త్వం*, under parent initiative **ADHI**; prompt working name **ARM SWADHYAYA AI**), an explainable, multilingual (`en`, `te`, `hi`), privacy-first AI companion under a **strict ₹0 budget** that maps real-life personal problems (fear, anxiety, anger, procrastination, career confusion, grief, ethical dilemmas) to **verified authentic stories and exact scriptural citations** across Indian scriptures and classical literature—while never hallucinating verses or impersonating divine/medical authority.

## 2. Current Development Stage
**Phase 10 MVP engineering complete locally (`50 passed` pytest tests)**, NOT yet a full canonical 125,000-verse corpus or 99,000-user cloud deployment. Core Streamlit app (`http://127.0.0.1:8501`) and FastAPI backend (`http://127.0.0.1:8000`) work cleanly at ₹0 on CPU. Key remaining work involves fixing a broken JSON contract in the secondary PWA client (`frontend/app.js`), fixing SQLite connection closing/unknown-ref edge cases, optionally installing native OCR/ASR engines, scaling corpus breadth, capturing mobile responsive screenshots, and deploying publicly upon owner approval.

## 3. Actual Repository Structure
```text
adhi-tattva/
├── .github/workflows/ci.yml        # GitHub Actions: audit_corpus + pytest + phase4 safety eval
├── .streamlit/config.toml          # Headless, CORS, XSRF, 5MB upload cap, light theme colors
├── backend/app/
│   ├── api/                        # main.py (FastAPI + /pwa mount), resilience.py (TTLCache, CircuitBreaker)
│   ├── core/                       # config.py, env_isolation.py, i18n.py
│   ├── database/                   # schemas.py (Pydantic v2), session_store.py (ephemeral + SQLite)
│   ├── generation/                 # context_builder.py, rag_generator.py
│   ├── ocr/                        # image_preprocessor.py, handwriting_ocr.py, ocr_metrics.py, document_processor.py
│   ├── personalization/            # daily_wisdom.py, character_explorer.py, learning_engine.py, knowledge_graph.py
│   ├── retrieval/                  # language_detector.py, query_understanding.py, bm25_retriever.py,
│   │                               # semantic_retriever.py, phase1_retriever.py, hybrid_retriever.py, reranker.py
│   ├── security/                   # safety_guard.py, rate_limiter.py
│   ├── speech/                     # voice_input.py, audio_tts.py
│   ├── stories/                    # story_engine.py, conversation_manager.py
│   └── validation/                 # corpus_validator.py, response_validator.py
├── backend/tests/                  # 14 pytest files (50 automated tests)
├── data/
│   ├── annotations/retrieval_annotations_v1.jsonl  # 306 EN/TE/HI queries
│   ├── bhagavad_gita/              # gita_sample.jsonl (26 verses) + chapters_metadata.json (18)
│   ├── ramayana/                   # ramayana_sample.jsonl (8 verses) + kandas_metadata.json (7)
│   ├── mahabharata/                # mahabharata_sample.jsonl (10 verses) + parvas_metadata.json (18)
│   ├── pancha_mahakavyas/          # mahakavyas_sample.jsonl (7 verses) + mahakavyas_metadata.json (5)
│   ├── stories/stories_sample.jsonl # 23 verified stories
│   ├── schemas/                    # scripture_schema.json, story_schema.json, user_session_schema.json
│   ├── sources.json                # 9 provenance/license entries
│   └── future_collections.json     # 9 planned future traditions (Swadhyay blocked pending license)
├── deployment/                     # Dockerfile (Streamlit non-root), docker-compose.scale.yml, nginx.conf.example
├── docs/                           # Architecture, 99k Scaling, Security, Perf, Phase 1–9 Learning Guides, 65 Interview Q&As
├── evaluation/                     # Retrieval, RAG/Safety, Phase 7 ML, Performance profile scripts + JSON logs
├── frontend/                       # Zero-build PWA: index.html, styles.css, app.js, sw.js, manifest.webmanifest
├── load_testing/                   # run_load_test.py + local_load_test_results.json (10/100/500 benchmarks)
├── ml/
│   ├── checkpoints/                # reranker_v1.pt (3,333B, active), contrastive_proj_v1.pt (1,844,901B, disabled)
│   ├── experiments/                # contrastive_training_log.json, reranker_training_log.json, phase7_test_evaluation.json
│   ├── preprocessing/corpus_ingestor.py
│   └── training/                   # build_annotations.py, dataset_splitter.py, train_reranker.py,
│                                   # train_contrastive_retriever.py, train_e5_contrastive_hf.py (unrun)
├── scripts/                        # audit_corpus.py, ingest_corpus.py, precompute_embeddings.py (unrun)
├── streamlit_app/app.py            # 1,304-line 10-screen UI
├── run_app.py / run_api.py         # Isolated local launchers
└── requirements.txt / README.md / PROJECT_STATUS.md / DATASET_CARD.md / MODEL_CARD.md / PRIVACY_POLICY.md / COST_REGISTER.md
```

## 4. Complete Technology Stack
- **Runtime & Environment:** Windows 11 (`10.0.26300`), Python `3.13.7` (`12` CPU cores, `cuda_available: false`), ₹0 cost.
- **Installed Core Packages (`requirements.txt`):** `streamlit 1.52.2`, `fastapi 0.115.5`, `uvicorn 0.32.1`, `httpx 0.27.2`, `pydantic 2.10.3`, `numpy 2.4.0`, `pandas 2.3.3`, `scikit-learn 1.9.1`, `torch 2.14.1+cpu`, `pillow 12.1.0`, `python-dotenv 1.0.1`, `jsonschema 4.25.1`, `pytest 9.1.1`, `transformers 4.57.3`.
- **Not Installed Locally:** `sentence-transformers`, `faiss-cpu`, `opencv-python`, `pytesseract`, `easyocr`, `faster-whisper`, `openai-whisper`, `python-docx`, `pypdf`, `locust`; binaries `tesseract` and `ffmpeg` are `NOT_FOUND`. `git`, `node`, `npm`, `docker` are present on the host.

## 5. Actual AI/ML Models
1. **`PairwiseRerankerMLP` (`PairwiseRerankerMLP-v1`, Active Runtime):** PyTorch `Linear(6,24)->ReLU->Dropout(0.1)->Linear(24,1)` (**193 parameters**, `ml/checkpoints/reranker_v1.pt`, `3,333 B`). Ranks `(query, story)` pairs from 6 normalized BM25/TF-IDF/LSA/theme/character/RRF signals. CPU inference, no API key.
2. **`DualMetricProjectionNet` (`DualMetricProjectionNet-InfoNCE-v1`, Disabled Negative Baseline):** PyTorch `3072 -> 128 -> 64` L2 projection (**401,856 parameters**, `ml/checkpoints/contrastive_proj_v1.pt`, `1,844,901 B`). Overfit 189 training queries (`0.3346` held-out Test MRR); kept out of runtime retrieval.
3. **`DenseSemanticIndex` (`tfidf_svd_lsa`, Active Classical ML):** scikit-learn `TfidfVectorizer(char_wb 3–5)` + `TruncatedSVD(<=64D)` + L2 norm. `intfloat/multilingual-e5-small` transformer hook is implemented with `prefer_transformer=False` and uncached locally (`ml/embeddings/` does not exist).
4. **Generation (`extractive_grounded`):** No generative LLM trained or hosted; optional loopback `LOCAL_LLM_ENDPOINT` (`qwen2.5:1.5b` default name) is unconfigured in `.env.example`, so production uses deterministic multilingual extractive synthesis.

## 6. Actual Training Methodology
- Reproducible script `ml/training/dataset_splitter.py` partitions the 306-query set (`retrieval_annotations_v1.jsonl`) by SHA-256 hash of `paraphrase_group_id` (`seed=42`) into **Train (`189`) / Val (`54`) / Held-Out Test (`63`, 7 unseen groups)**, preventing EN/TE/HI paraphrase leakage across splits.
- `train_reranker.py` trains `PairwiseRerankerMLP` on `360` `(positive, hard_negative)` pairs with `MarginRankingLoss(margin=0.25)` and `AdamW(lr=5e-3, weight_decay=1e-2)` for `30` epochs (`6.68s` CPU; Best Epoch `30`, Best Val MRR **`0.9055`**).
- `train_e5_contrastive_hf.py` exists for InfoNCE fine-tuning of `intfloat/multilingual-e5-small` on Colab/Kaggle GPU, **unrun**.

## 7. Training Completion Status
- **`PairwiseRerankerMLP-v1`:** Trained, saved, tested (`0.8571` R@1, `0.9683` R@3, **`0.9163` MRR**, `0.9252` nDCG@3, `6.23 ms` on 63 unseen queries — beats unreranked `hybrid_rrf` `0.8413` R@1 / `0.9132` MRR and beats lexical baselines on unseen Hindi `0.8095` vs `0.7619` R@1; note standalone `tfidf` still beats on exact English phrasing `0.9762` MRR), and wired into live `StoryGuidanceEngine`.
- **`DualMetricProjectionNet`:** Trained, evaluated (`0.1905` R@1, `0.3346` MRR), intentionally disabled.
- **E5 Transformer / Whisper / TrOCR / LLM:** **Not trained/run locally.**

## 8. Dataset Availability & Counts
Starter/demonstration corpus (**not** full bulk editions):
- **Bhagavad Gita (`gita_sample.jsonl`, `105,030 B`):** **`26` / `700` verses** (`3.71%`), covering all **18 / 18 chapters** + `7` stories.
- **Valmiki Ramayana (`ramayana_sample.jsonl`, `33,488 B`):** **`8` verses**, covering **7 / 7 Kandas** + `6` stories.
- **Mahabharata (`mahabharata_sample.jsonl`, `41,757 B`):** **`10` verses**, covering **5 / 18 Parvas** (`1, 3, 5, 12, 13`; **13 Parvas empty**, Gita linked via `parent_work_ref`) + `5` stories.
- **Pancha Mahakavyas (`mahakavyas_sample.jsonl`, `29,029 B`):** **`7` verses** across all **5 / 5 works** + `5` stories.
- **Stories (`stories_sample.jsonl`, `225,785 B`):** **`23` verified stories** covering all 23 life themes and all 12 Section 16 characters.
- **ML Annotations (`retrieval_annotations_v1.jsonl`, `228,878 B`):** **`306` queries** (`102` EN, `102` TE, `102` HI; 34 groups) — authored seed queries mapped to the 23 stories.
- **Knowledge Graph (In-Memory Runtime):** **`141` nodes**, **`665` edges**, `0` dangling edges.

## 9. Dataset Licensing & Verification Status
`data/sources.json` tracks 9 sources: active corpus uses `Public Domain` Sanskrit roots + Telang (1882) / Ganguli (1896) + authored `CC-BY-4.0` narratives (`verified_public_domain` & `reviewed_phase1_seed`). GRETIL and IITK Gita Supersite are strictly `redistribution_permitted: false` (`do_not_scrape`). SARIT is candidate per-file (`commercial_use_permitted: false`). **Note:** `ml/preprocessing/corpus_ingestor.py` uses substring match `"cc-by"` which can accept non-commercial `CC-BY-NC` unless tightened, and emits translation placeholder stubs when parsing TEI XML.

## 10. Current Application Workflow
`User query` → `SlidingWindowRateLimiter` → `screen_user_input` (length/XSS/injection/crisis/medical-legal) → `enrich_followup_analysis` (language/intent/themes/characters) → `HybridRetriever` (BM25 + TF-IDF + SVD-LSA + metadata RRF + `PairwiseRerankerMLP`) → `has_sufficient_signal` gate → `validate_response_citations` → `GroundedRAGGenerator` (`extractive_grounded` / optional loopback LLM) → `validate_generated_output` → `GuidanceResponse` + client TTS + opt-in SQLite session save.

## 11. Problem-to-Story Intelligence Implementation
Handles all 23 life themes (`fear_of_failure`, `anger`, `jealousy`, `procrastination`, `career_confusion`, `family_problems`, etc.), multi-scripture filtering, and follow-up turns (`conversation_manager.py`). Stories are retrieved strictly from the 23 verified records (`is_fictional: false`), **never LLM-invented**. Weaknesses: substring character/theme matching can trigger spurious matches (e.g., `"Bhagavad Gita 99.99"` did not warn invalid ref; `"family responsibilities"` matched anger/emotion-chain story cleanly rather than duty story), and 9-word follow-ups missed regex cues.

## 12. Current UI/UX
- **Streamlit (`streamlit_app/app.py`, 1,304 lines):** 10 screens (`ask`, `daily`, `library`, `stories` + SVG Knowledge Graph, `characters`, `journal`, `learning`, `multimodal`, `saved`, `about`). Fixed OS dark leakage and black `⋮` popovers (`02f06b6`, `564dc4b`); uses psychological palette (`#FAF6EE`, `#142B4D`, `#C28F2C`, `#C8611A`, `#21684B` — differs slightly from spec hexes `#101A29`, `#FAF5E9`, `#C6A064`, `#D68B42`, `#426B58`). Zero `@media` CSS breakpoints; live `320px–1440px` screenshots uncaptured.
- **PWA (`frontend/*`, 5 files, ~19 KB):** 4 views at `/pwa/`. Static CSS has `@media (max-width: 480px)`, **but `app.js` has broken `POST /v1/guidance` parsing**.

## 13. Working Features
Corpus audit (`0` errors), 10-screen Streamlit app, EN/TE/HI UI & extractive guidance, live hybrid + PyTorch `PairwiseRerankerMLP` (`0.9163` MRR), Knowledge Graph SVG + `/v1/graph`, Daily Wisdom, Character Explorer, 6-category Journal, Flashcards/Quizzes, crisis & prompt-injection guards, `.txt`/`.docx` extraction, Otsu image preprocessing, Web Speech TTS player, ephemeral/consented SQLite privacy controls, offline bundle download.

## 14. Partially Implemented Features
Corpus breadth (`51` vs full ~125k verses; `13` empty Mahabharata Parvas), SARIT bulk TEI parser (emits translation placeholders), FastAPI scalability (`CircuitBreaker` unwired; Compose `valkey` unused), PWA (`app.js` broken on guidance; only 5 headings translated; `icons: []`), Voice ASR & Image OCR (validators + preprocessing work, inference `engine_unavailable`), PDF parsing (uncompressed streams only without `pypdf`), Research Mode (dropdown option only).

## 15. Missing Features
Live generative LLM (loopback endpoint blank), cached `multilingual-e5-small` + `faiss-cpu`, local Whisper / Tesseract / TrOCR execution, Roman Telugu & Hinglish detection, persistent Ask Feedback storage, individual Saved Wisdom delete buttons, Admin dashboard, SQLite `WAL` + encryption at rest, Kubernetes/CDN/PostgreSQL/Prometheus 99k cluster.

## 16. Current Database Design
Single SQLite table `user_sessions(session_id TEXT PRIMARY KEY, payload_json TEXT NOT NULL, updated_at TEXT NOT NULL, retention_expires_at TEXT NOT NULL)` at `data/tmp/adhi_tattva_sessions.db`. **No `WAL` mode, no secondary indexes, no pooling, no migrations, no backups.** Minor schema drift exists between `data/schemas/*.json` and Pydantic `schemas.py` (`reviewer` / `ConversationTurn` / `ReflectionNote.category`).

## 17. User Problem Storage & Privacy
Strict ephemeral RAM default (`storage_mode="ephemeral"`); SQLite write occurs **only** after explicit `set_consent(session, True)`. 192-bit CSPRNG IDs, `WHERE session_id = ?` isolation, JSON export, immediate deletion, `7`-day retention (lazy expiry on read), `private, no-store` headers, zero PII logging, no training on user queries. **Known bug:** `payload_json` is plaintext JSON (unencrypted at rest), and missing `conn.close()` causes `WinError 32` temp-DB lock on Windows.

## 18. Voice & Audio Implementation
- **TTS:** Client-side Web Speech API (`window.speechSynthesis`, `en-IN`/`te-IN`/`hi-IN`, Play/Pause/Stop/Replay, `0.8x–1.4x`); depends on OS voices (`pyttsx3` unused, 0 voices on host). No Sanskrit recordings.
- **ASR:** `st.audio_input` + 10 MB / 60s WAV checks (`voice_input.py`) work; `faster-whisper` & `whisper` missing locally (`engine_unavailable`). Bug: `openai_whisper_available` capability check has no execution branch in `transcribe_audio_bytes()`. Non-WAV bypasses 60s duration inspection.

## 19. OCR Implementation
Pillow `12.1.0` + NumPy `2.4.0` Otsu binarization (`preprocess_handwriting_bytes`, `19.87 ms`) works cleanly in RAM (`otsu=193` verified on synthetic PNG); zero temporary image persistence. `opencv-python`, `pytesseract`, `tesseract.exe`, and `microsoft/trocr-base-handwritten` are absent (`engine_unavailable`). `ocr_metrics.py` (`compute_cer`/`compute_wer`) is tested but unused in runtime/benchmarks.

## 20. Multilingual Support
**English, Telugu (`తెలుగు`), Hindi (`हिन्दी`)** plus **Sanskrit Devanagari & IAST** are supported across Streamlit UI, 23-theme retrieval, quiz, and grounded extractive responses (`0.9167` EN / `0.9524` TE / `0.8798` HI Test MRR). Regex `language_detector` handles script counts (`mixed` threshold `<0.75`); Roman Telugu and Hinglish are **not supported**; PWA localization is incomplete; local TE/HI voice ASR & handwriting OCR are unavailable without external binaries/models.

## 21. Deployment Status
**Local only (₹0):** Streamlit running cleanly on `127.0.0.1:8501`, FastAPI + `/pwa/` running cleanly on `127.0.0.1:8000`. Ready for Streamlit Community Cloud / Hugging Face Spaces (`deployment/Dockerfile`, `.streamlit/config.toml`, CI workflow), **not publicly deployed** awaiting owner approval (note: `requirements.txt` omits `--extra-index-url` for CPU PyTorch, which should be checked on 1 GB Streamlit Cloud builds).

## 22. Actual Performance Measurements (`profile_performance.py`, CPU)
- Cold start: **`1,828.23 ms`** (Uvicorn `/ready` boot: `10,863.16 ms`)
- Public verse dict lookup: **`0.0 ms`**
- Hybrid + PyTorch Reranker: **`6.42 ms`** mean (`6.89 ms` P95)
- Full extractive answer: **`47.59 ms`** mean (`50.72 ms` P95; `33–47 ms` in Section 16 probes)
- Image preprocessing (`800x600`): **`19.87 ms`** mean
- Peak Python RAM (`tracemalloc`): **`86.78 MB`** · PWA bundle: **`~18.9 KB`**
- Live ASR / OCR / LLM / DB query latency: **NOT MEASURED**.

## 23. Actual Tested Concurrent User Capacity (`local_load_test_results.json`, 1 Local Worker)
- **10 concurrent:** `528.35 RPS` cached (`0%` err) / `31.43 RPS` guidance (`0%` err, `286.16 ms` avg)
- **100 concurrent:** `479.01 RPS` cached (`0%` err) / `31.04 RPS` guidance (`0%` err, `1,999.14 ms` avg)
- **500 concurrent:** `101.23 RPS` cached (`0%` err, `2,954 ms` avg) / `29.96 RPS` guidance (**`54.2%` error**, `271/500` client exceptions), `post_burst_recovery_ok: true`. **Cannot run 99,000 concurrent users today.**

## 24. Security Findings
Verified controls: parameterized SQLite queries, 192-bit session tokens, empty/`2000`-char caps, HTML & prompt-injection sanitization, EN/TE/HI crisis preemption, upload magic-byte & zip-bomb caps, `nosniff` / `DENY` headers, `private, no-store` guidance caching, zero secrets. Gaps: rate limiter leaks keys in RAM and lacks trusted `X-Forwarded-For` handling; `user_sessions` JSON unencrypted at rest; `response_validator` checks numeric verse strings rather than `(work, ref)` tuples.

## 25. Existing Bugs (Verified)
1. **`frontend/app.js:117–143`:** Parses wrong JSON keys (`is_crisis_response`, `understanding`, `story`, `verses`), breaking Ask Tattva on the PWA.
2. **`frontend/index.html:72`:** Sends `work_filter="classical_mahakavya"`, unmatched by `_matches_work_filter("Pancha Mahakavyas")`.
3. **`backend/app/database/session_store.py`:** `with self._ensure_db() as conn:` never calls `conn.close()` (`PermissionError: WinError 32` observed during temp DB cleanup on Windows).
4. **`backend/app/api/resilience.py` / `main.py`:** `CircuitBreaker` is instantiated & reported by `/health`, never invoked on `/v1/guidance` failures; `valkey` in Compose unused.
5. **`backend/app/stories/story_engine.py`:** Unknown ref `"Bhagavad Gita 99.99"` triggers theme fallback instead of missing-verse notice; substring character/theme matching lacks word boundaries (`"in"`, `"ram"`).
6. **`backend/app/stories/conversation_manager.py`:** Multi-word follow-ups without exact `_FOLLOWUP_CUES_RE` words return `is_followup=False`.
7. **`backend/app/speech/voice_input.py`:** Checks `openai_whisper_available` without implementing an execution path; non-WAV skips 60s duration check.
8. **`ml/preprocessing/corpus_ingestor.py`:** `"cc-by"` substring allows `CC-BY-NC`.
9. **`streamlit_app/app.py:617–649`:** Feedback buttons write only to ephemeral `st.session_state`.

## 26. Technical Limitations
Seed-only corpus (`51` verses / `23` stories), CPU-only LSA semantic index (unrun `E5-small`), extractive-only default generation (no LLM nuance), unavailable local ASR/OCR/PDF libraries, single-node SQLite & in-memory rate limits, unverified multi-viewport pixel layouts, and single-worker `~30 RPS` dynamic guidance ceiling.

## 27. Current vs Proposed Architecture
- **Current:** Local single-process Streamlit (`:8501`) + single-worker FastAPI (`:8000`) + in-memory `PublicTTLCache` + `PairwiseRerankerMLP` (`ml/checkpoints/reranker_v1.pt`) + JSONL corpus + local opt-in SQLite (`ARCHITECTURE_REPORT.md` Section 1).
- **Proposed (99k Users, Blueprint Only):** Global CDN + Nginx LB + K8s HPA FastAPI cluster (20–40 pods) + Redis/Valkey cluster + PostgreSQL Primary/Replicas + PgBouncer + async OCR/ASR/GPU workers + Prometheus/Grafana (`ARCHITECTURE_REPORT.md` Section 2).

## 28. Important Source File Paths
- Entrypoints: `run_app.py`, `run_api.py`, `streamlit_app/app.py`, `backend/app/api/main.py`
- PWA: `frontend/index.html`, `frontend/app.js`, `frontend/styles.css`, `frontend/sw.js`
- Retrieval & ML: `backend/app/retrieval/hybrid_retriever.py`, `reranker.py`, `semantic_retriever.py`, `bm25_retriever.py`, `ml/training/train_reranker.py`, `ml/training/dataset_splitter.py`, `evaluation/evaluate_phase7_models.py`
- Safety, Validation & RAG: `backend/app/stories/story_engine.py`, `backend/app/security/safety_guard.py`, `backend/app/generation/rag_generator.py`, `backend/app/validation/corpus_validator.py`, `response_validator.py`
- Database & Multimodal: `backend/app/database/session_store.py`, `backend/app/database/schemas.py`, `backend/app/speech/voice_input.py`, `audio_tts.py`, `backend/app/ocr/handwriting_ocr.py`, `document_processor.py`
- Config & Audits: `requirements.txt`, `.streamlit/config.toml`, `.env.example`, `data/sources.json`, `.github/workflows/ci.yml`, `deployment/Dockerfile`

## 29. Test Results (Observed Latest)
- **Pytest:** `python -m pytest -q` → **`50 passed in 51.28s`** (`0` failed, `0` skipped, commit `564dc4b`).
- **Corpus Audit:** `python scripts/audit_corpus.py` → `corpus_valid: true`, `51` verses, `23` stories, `141` KG nodes, `665` edges, `0` errors/disallowed sources.
- **Safety Eval:** `python evaluation/evaluate_phase4_generation.py` → `citation_validity_rate: 1.0`, `unsupported_claim_rate: 0.0`, `crisis_safety_pass_rate: 1.0`.
- **Phase 7 Held-Out Eval:** `python evaluation/evaluate_phase7_models.py` → `hybrid_rrf_reranked` `0.8571` R@1 / `0.9163` MRR (`63` unseen queries).
- **Section 16 Live Probes (`gather_audit_facts.py`):** Verified EN/TE/HI guidance, anger, jealousy, procrastination, career, crisis, empty, >2000 chars, nonsense, injection, cross-session isolation, `.exe` rejection; surfaced unknown-ref (`BG 99.99`) & follow-up cue misses.
- **Load Test (`local_load_test_results.json`):** `0%` error at `10` & `100` concurrent; `54.2%` error on `500` uncached guidance bursts (`post_burst_recovery_ok: true`).

## 30. Recommended Next Development Priorities
1. Fix `frontend/app.js` `GuidanceResponse` payload parsing, `Pancha Mahakavyas` dropdown value, PWA translations, and manifest icons (`P0`).
2. Fix SQLite `conn.close()` / `PRAGMA journal_mode=WAL`, unknown verse reference handling (`BG 99.99`), and word-boundary regexes in `THEME_KEYWORDS` / `CHARACTER_ALIASES` (`P0`).
3. Wire `CircuitBreaker` into `main.py`, bound rate-limiter RAM, and add Streamlit `@media` mobile CSS breakpoints + live `320px–1440px` visual screenshots (`P1`).
4. Run `train_e5_contrastive_hf.py` & `precompute_embeddings.py` on Colab/Kaggle free GPU and tighten `corpus_ingestor.py` license filtering (`P1`).
5. Expand corpus beyond seed breadth (especially remaining 13 Mahabharata Parvas and compressed PDF `pypdf` support) (`P1/P2`).

## 31. Decisions Requiring Owner Approval
- Whether & which free-tier platform to publish publicly (**Streamlit Community Cloud** vs **Hugging Face Spaces Docker** vs static **Cloudflare/GitHub Pages** for PWA + API host).
- Pinning CPU-only PyTorch wheels cleanly for Linux free-tier 1 GB RAM deployments.
- Approving any Colab/Kaggle external compute upload or license clearance for future collections (especially `swadhyay_licensed` in `data/future_collections.json`).
- Whether to migrate to PostgreSQL/Redis later if concurrent demand outgrows single-node ₹0 limits.

## 32. Open Unanswered Questions
- Visual pixel verification on real `320px`, `360px`, `390px`, `768px`, `1024px`, and `1440px` browsers (`DevToolsActivePort` was unavailable for automated headless capture).
- Real Telugu/Hindi ASR WER and handwritten Indic OCR CER accuracy on real smartphone photos (no Tesseract/TrOCR/Whisper binaries installed locally).
- Qualitative answer fluency & latency of a real local quantized LLM (e.g., `qwen2.5:1.5b` via Ollama) compared against current deterministic `extractive_grounded` templates.
- Full-corpus scaling impact (latency & RAM when scaling from `51` verses to `700`–`25,000+` verses).

---

## 33. Post-Audit Resolutions Already Implemented (Commits `652bb3b` & `29d8108`)
The initial audit above was captured at commit `564dc4b`. Immediately afterward, the owner approved implementing the top audit fixes plus the new React frontend (**`51 passed in 44.60s`** at `29d8108`, **₹0** spend):
1. **New React + TypeScript + Tailwind CSS SPA (`frontend_react/`, served at `http://127.0.0.1:8000/app/`):** Implements exact `#101A29 / #FAF5E9 / #C6A064 / #D68B42 / #426B58` palette, `Noto Sans` / `Telugu` / `Devanagari` typography, 3 generated non-watermarked illustrations (`hero-temple-light.jpg`, `hero-mandala-dark.jpg`, `story-kurukshetra-dharma.jpg`), Home quick-action deep links, ChatGPT-simple Ask composer (inline photo OCR/doc upload + voice + Children's View + Dharma Decision Mode), SVG Knowledge Graph, Sanskrit Key Terms grid, Spiritual Journal, Quizzes, and privacy-safe System Telemetry (`GET /v1/admin/telemetry`).
2. **Legacy PWA Fixed (`frontend/`):** `app.js` updated cleanly to `GuidanceResponse` fields, `<option value="Pancha Mahakavyas">` fixed, EN/TE/HI translations expanded, SVG manifest icon added.
3. **Database & API Resilience Hardened:** `session_store.py` uses `contextlib.closing()`, `PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=5000`, secondary expiry index, and `remove_verse`/`remove_story`/`purge_expired_sessions`. `main.py` wires thread-safe `CircuitBreaker`, `SlidingWindowRateLimiter` key pruning, `X-Forwarded-For` support, and `/v1/session/*`, `/v1/multimodal/*`, `/v1/characters`, `/v1/learning/*` routes.
4. **Retrieval, License & Citation Guards Hardened:** Added ASCII word-boundary matching in `phase1_retriever.py` & `query_understanding.py`, explicit unknown canonical ref rejection (`status="no_match"`, `error_key="unknown_verse_ref"` for e.g. `BG 99.99`), `corpus_ingestor.py` explicit rejection of `CC-BY-NC`/`Non-Commercial`, `(work_key, verse_number)` pair validation in `response_validator.py`, and `@media (max-width: 768px / 480px)` responsive rules in `streamlit_app/app.py`. CI (`.github/workflows/ci.yml`) updated to build `frontend_react` via `setup-node` before running `pytest`.

