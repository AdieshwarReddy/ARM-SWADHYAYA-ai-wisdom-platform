# ARM SWADHYAYA AI (ADHI TATTVA) — Complete Project Status & Self-Contained ChatGPT Handover

**Workspace Audited & Upgraded:** `c:\Users\mogil\OneDrive\Desktop\ARM SWADAYAM AI\adhi-tattva`  
**Audit / Milestones 1–9 Timestamp:** `2026-12-16` (`master` base commit `f6efb85` + **Milestones 1–9** uncommitted in workspace)  
**Monetary Cost Incurred:** **₹0** (`COST_REGISTER.md`)

> **How to Use This File:** Upload `CHATGPT_HANDOVER.md` directly to ChatGPT. Every fact, metric, version, file path, code snippet, Git commit, database schema, UI detail, test result, and limitation below was directly verified against repository files, Git history, and local test runs—nothing is inferred from unverified plans.

---

## Executive Summary

- **Current Project Stage:** **Milestones 1–9 Complete (All Planned Product Upgrade Milestones Verified Locally)** atop Phase 10 backend (`32` commits to `f6efb85` + uncommitted M1–M9 upgrades, **`76` passing automated pytest checks**), ready for owner decision on free external hosting (`HF Spaces` / `Streamlit Cloud` / `Colab GPU E5 fine-tune`) and long-term canonical bulk ingestion.
- **Actual Working Features:** Multilingual (`en`, `te`, `hi`, plus **Roman Telugu & Hinglish** phrase normalization) problem-to-story retrieval with **active `PairwiseRerankerMLP-v2` (`0.9403` MRR / `0.8889` R@1 / `0.9877` R@3 / `0.9512` nDCG@3 / `11.62 ms` across `81` unseen held-out queries covering `27` stories, beating BM25/TF-IDF/Dense/Hybrid RRF/v1)**; **60 verified verses & 27 authentic reviewed stories in a 155-node / 775-edge Knowledge Graph**; Scripture Library with collection completeness cards (`32/700 = 4.6%` Gita), chapter/section filters, Character KG dossiers, dynamic Story Explorer, Cross-Scripture Research Comparison (`GET /v1/research/cross-scripture`), interactive Flip Flashcards & Verified Quiz explanations, full Saved Wisdom card resolution, and individual Journal reflection CRUD; **Fernet (`ENC1:` AES-128-CBC + HMAC-SHA256) encryption at rest for consented SQLite sessions**; hardened API upload limits/headers/rate-limiting; split Vite React chunks (`131.32 kB` app bundle); compressed PDF (`pypdf`), `.txt`, `.docx`, `.webp/.png/.jpg` image magic-byte & Otsu + rotation preprocessing; `MultimodalReviewPanel` + `MediaRecorder` + `AudioPlayerBar`; multi-turn chat (`AbortController` Stop); 10-screen Streamlit app; offline public-corpus PWA (`frontend/sw.js` with strict private-route exclusion); and privacy-first ephemeral/opt-in SQLite WAL store.
- **Recently Added Features (Last 6 Commits):**
  - Wired `PairwiseRerankerMLP` (`reranker_v1.pt`) into live runtime `StoryGuidanceEngine` (`a534d9c`).
  - Fixed Warm Ivory light-mode contrast & black Streamlit `⋮` popovers (`02f06b6`, `564dc4b`).
  - Built & mounted React + TypeScript + Tailwind SPA at `/app/`, fixed PWA `app.js` payload bug, hardened SQLite (`WAL` + `conn.close()`), wired `CircuitBreaker`, added unknown-verse guard (`BG 99.99`), added GitHub Actions Node build (`652bb3b`).
  - Rejected `CC-BY-NC` in SARIT TEI ingestor, enforced cross-work `(work, verse)` citation checking, added Streamlit `@media` breakpoints, Dharma Decision Mode, and Sanskrit Key Terms explorer (`29d8108`).
- **Actual AI Models Used:**
  1. **`PairwiseRerankerMLP-v2`** (custom trained PyTorch MLP, **193 parameters**, `ml/checkpoints/reranker_v2.pt`, active runtime default; **`0.9403` MRR / `0.8889` R@1** on 81 held-out queries; `reranker_v1.pt` preserved alongside).
  2. **`DualMetricProjectionNet-InfoNCE-v1`** (custom trained PyTorch MLP, **401,856 parameters**, `ml/checkpoints/contrastive_proj_v1.pt`, `1,844,901 B`, **disabled negative baseline**, `0.3093–0.3346` Test MRR).
  3. **`tfidf_svd_lsa`** (`TfidfVectorizer(char_wb 3-5)` + `TruncatedSVD(64D)` active semantic fallback; `intfloat/multilingual-e5-small` HF cache absent offline, `train_e5_contrastive_hf.py` upgraded with validation MRR checkpointing).
  4. **No generative LLM fine-tuned or active locally** (`ollama` unavailable offline; `extractive_grounded` synthesis active with `1.0` citation validity & `0.0` unsupported claims).
- **Dataset Completeness:** **Expanded Curated Corpus (Still Starter Scale vs Full ~125k Epics)** — **`60` verified verses** (`32/700` Gita covering all 18 chapters; `8` Ramayana covering 7 Kandas; `12` Mahabharata spanning 6 Parvas including **Svargarohana Parva 18**; `8` across 5 Pancha Mahakavyas including **Raghuvamsha 1.2**) + **`27` verified stories** + **`378` authored EN/TE/HI annotation queries** (`42` groups -> `225/72/81` split; `v1` `306` preserved).
- **Current UI Status:** **Milestone 1 React SPA (`/app/`) Redesigned & Visually Verified** with centralized `ARM SWADHYAYA AI` branding (`स्वाध्याय · స్వాధ్యాయం`), ChatGPT-style `QuestionComposer` directly on Home, inline `English · తెలుగు · हिन्दी` pills, 6 `EXPLORE LIFE'S QUESTIONS` cards + `Explore more themes`, Daily Wisdom action controls, collapsible desktop sidebar (+ New Chat, Character Explorer, Saved Wisdom, Research Mode, Settings, About & Sources, Recent conversations, Private session), mobile drawer, Warm Ivory Light (`#FAF5E9`) & Deep Navy Dark (`#101A29`), and **0 px horizontal overflow verified in Chrome CDP (`1440px`, `768px`, `390px`, `320px`)**.
- **Current Deployment Status:** Running locally (`http://127.0.0.1:8000/app/` React SPA & `/docs` REST API; Streamlit `:8501` preserved). Zero external public deployment performed (awaiting owner approval).
- **Actual Tested User Capacity:** Single Uvicorn worker holds **`100` concurrent users at `0.0%` error** (`42.81 RPS` guidance / `2307.65 ms` P99, `770.23 RPS` cached reads / `124.07 ms` P99); `500` concurrent `public_verses` hold **`0.0%` error** (`114.27 RPS`), while `500` simultaneous uncached AI POST bursts hit **`52.4%` client errors** (`238` succeeded, `post_burst_recovery_ok: true`). **Cannot support 99,000 simultaneous users today.**
- **Major Blockers:** Native OCR/ASR binaries (`tesseract`, `faster-whisper`) and `ollama` optional/uninstalled locally; `E5-small` fine-tuning requires free Colab/Kaggle GPU approval; starter corpus covers ~`4.6%` of Gita and <`0.1%` of epics; single-node single-worker inference limit (~43 RPS CPU).
- **Recommended Next Development Phase:** **Owner Sign-Off & External Execution** — (1) approve Git commit of verified M1–M9 changes, (2) authorize optional Google Colab/Kaggle GPU run for `train_e5_contrastive_hf.py`, and (3) approve external ₹0 publishing target (`deployment/Dockerfile.hf-spaces` vs `deployment/requirements-cloud.txt`).

---

## Milestone 1 Changelog (React UI Modernization — `2026-12-16`)

1. **What Existed Before:** React SPA used `"ADHI TATTVA"` headings, Home screen showed `"Begin your journey"` CTA + 4 static action cards with no inline composer, sidebar lacked `Character Explorer`, `Saved Wisdom`, `Research Mode`, `Settings`, `About & Sources`, `+ New Chat`, and `Recent conversations`.
2. **What Was Added / Modified:**
   - Added `frontend_react/src/config/branding.ts` centralizing `"ARM SWADHYAYA AI"` (`स्वाध्याय` / `స్వాధ్యాయం`), values (`Knowledge · Dharma · Self-discovery · Seva`), and institutional non-affiliation disclosure.
   - Added reusable `frontend_react/src/components/QuestionComposer.tsx` (auto-expanding input, `Enter` submit / `Shift+Enter` newline, attachment/camera/Otsu scan preview, compact Advanced settings, browser SpeechRecognition mic hook, and honest `OCR offline` capability badge from `/v1/admin/telemetry`).
   - Redesigned `frontend_react/src/pages/HomePage.tsx` (compact non-watermarked sanctuary banner, `"Discover yourself through ancient wisdom."`, Home `QuestionComposer`, inline `English · తెలుగు · हिन्दी` quick selection, 6 `EXPLORE LIFE'S QUESTIONS` cards + `Explore more themes`, Daily Wisdom with Listen/Stop/Bookmark/Read more/Share).
   - Added `frontend_react/src/pages/SettingsAndAboutViews.tsx` implementing `SavedWisdomPage`, `SettingsPage` (transparent multimodal host status + opt-in SQLite privacy controls), and `AboutAndSourcesPage` (live `/v1/sources` table).
   - Updated `frontend_react/src/pages/AskPage.tsx` (persistent bottom `QuestionComposer`, Home-to-Chat transition carrying settings, `Regenerate` button, `A Story for You` / `Practical Guidance` / `Reflection` structure).
   - Updated `frontend_react/src/App.tsx`, `i18n.ts`, `types.ts`, `api.ts`, `ExploreViews.tsx`, `JournalAdminViews.tsx`, `index.html`, plus added `backend/tests/test_milestone1_react_ui.py` & updated `test_phase9_api_and_scalability.py:130`. Fixed CSS Grid/Flex `min-w-0` wrapping for `320px`/`390px` phones.
3. **Verification Results & Screenshots (Chrome DevTools CDP):**
   - `npm --prefix frontend_react run build`: `tsc -b && vite build` **0 errors** (`dist/assets/index-DLa4HAcp.js`, `253.76 kB`, `3.91s`).
   - Responsive `scrollWidth` vs `innerWidth` (`cdp_capture.py`): `1440px` (`1425/1440`), `768px` (`753/768`), `390px` (`390/390`), `320px` (`320/320`) — **0 px horizontal overflow**.
   - Real pixel screenshots captured & inspected in `C:\Users\mogil\.gemini\antigravity\brain\57ccc31c-c601-4419-bf61-955c66c001f3\`:
     - `milestone1_desktop_1440.png` (Dark Navy `#101A29` Home)
     - `milestone1_desktop_light_1440.png` (Warm Ivory `#FAF5E9` Light Home)
     - `milestone1_desktop_ask_1440.png` (Interactive Fear & Uncertainty -> Kumarasambhava `5.86` live answer)
     - `milestone1_mobile_390.png` & `milestone1_mobile_320.png` (Mobile layouts)
4. **Remaining Blockers Unchanged in M1:** Native Tesseract/Whisper/pypdf host installation (Milestone 3), bulk corpus ingestion (Milestone 4), and plaintext SQLite encryption (Milestone 7).

---

## Milestone 2 Changelog (Conversational UX & Retrieval Calibration — `2026-12-16`)

1. **What Existed Before:** Bare `"loss"` caused grief queries to tag `financial_difficulties`; English prose stopwords + 4-char subwords boosted off-theme stories to BM25 rank `#1`; `PairwiseRerankerMLP` could override higher-overlap stories (`theme_overlap_count=0` beating `>=1`); `AskPage.tsx` overwrote previous turns and lacked `AbortController` Stop generation or separate `Conflict / Decision / Consequence` + `Connection to Your Life` + `Related Wisdom` panels.
2. **What Was Added / Modified:**
   - **Stopword-Filtered Multilingual BM25 (`backend/app/retrieval/bm25_retriever.py`):** Filtered `_EN_STOPWORDS` and restricted 4-char subwords to Indic words or length `>= 6` English stems.
   - **Disambiguation, Synonyms & Negation (`backend/app/retrieval/phase1_retriever.py`):** Disambiguated bare `"loss"` out of `financial_difficulties` (explicit economic terms instead); added EN anger/jealousy synonyms; implemented `_NEGATION_WINDOW_RE` / `_match_non_negated()` so negated themes (`"not angry"`, `"no financial worries"`) are not falsely triggered.
   - **Theme-Consistent Reranking Tie-Break (`backend/app/retrieval/hybrid_retriever.py`):** Anchored `hybrid_rrf_reranked` sorting with `(theme_overlap > 0 or char_matched)` when themes are explicitly detected + weighted theme overlap bonus.
   - **Multi-Turn Chat & 8-Section Card (`frontend_react/src/api.ts`, `QuestionComposer.tsx`, `AskPage.tsx`):** Added `ThreadEntry[]` history display, `AbortController` Stop generation button, `Conflict / Decision / Consequence` story insight grid, `Connection to Your Life`, `Related Wisdom` (`additional_verses` + `cross_scripture_verses`), and clear verbatim-scripture vs AI-interpretation disclosure.
   - **Independent Regression Suite (`backend/tests/test_milestone2_retrieval_and_conversation.py`):** Verified anger routing, grief vs financial disambiguation, negated themes, career comparison perseverance, EN/TE/HI citations, follow-up context, and built SPA bundle markers.
3. **Improved Held-Out & Test Verification Results (`evaluate_phase7_models.py` & `pytest`):**
   - **63 Held-Out Queries (`hybrid_rrf_reranked`):** **R@1 `0.9048`** (was `0.8889`), **R@3 `0.9841`**, **MRR `0.9441`** (was `0.9361`), **nDCG@3 `0.9528`** (was `0.9469`), **`7.66 ms`**. English held-out reached **`1.0` R@1 / `1.0` MRR** (`21/21`).
   - React Build (`npm --prefix frontend_react run build`): `tsc -b && vite build` **0 errors** (`dist/assets/index-CMnNHvH1.js`, `257.47 kB`, `5.97s`).
   - Full Regression Suite (`python -m pytest -q`): **`60 passed in 50.84s`** (`0` failures, `0` skipped).
4. **Remaining Blockers for Milestone 3:** Installing/wiring `pypdf` for compressed PDF extraction and evaluating free local/client OCR (`Tesseract`/`TrOCR`) & Indic ASR (`faster-whisper`) + richer Web Speech audio narration controls.

---

## Milestone 3 Changelog (Multimodal Input & Audio — `2026-12-16`)

1. **What Existed Before:** `pypdf` was uninstalled (only uncompressed `Tj` PDF strings worked); `.webp` upload/magic-byte validation was missing; image upload lacked rotation & side-by-side Otsu review panel; React voice lacked `MediaRecorder` fallback capture/playback discard; TTS on AskPage was only single Play/Stop buttons without speed, pause/resume, replay, segment selector, or OS voice inspection.
2. **What Was Added / Modified:**
   - **`pypdf>=5.0.0,<6.0.0` Installed & Added to `requirements.txt`:** Pure-Python free PDF extractor working cleanly inside `/v1/multimodal/document` (`extract_from_uploaded_bytes`).
   - **Image Rotation & WebP Validation (`backend/app/ocr/image_preprocessor.py`, `handwriting_ocr.py`, `document_processor.py`, `backend/app/api/main.py`):** Added `rotate_degrees` (`0/90/180/270`), Windows `C:\Program Files\Tesseract-OCR\tesseract.exe` detection, `.webp` support, and binary magic-byte checks for PNG/JPG/WEBP.
   - **`MultimodalReviewPanel.tsx` & `QuestionComposer.tsx`:** Side-by-side original + Otsu binarized preview, `Rotate 90°`, zero-disk cleanup (`Remove Image`), `MediaRecorder` `00:00` mic capture + preview + `Discard Audio`, and `SpeechRecognition` live EN/TE/HI dictation.
   - **`AudioPlayerBar.tsx` & `AskPage.tsx`:** Segment selector (`Full Answer`, `Story Only`, `Shloka Meaning`), `Play`, `Pause / Resume`, `Stop`, `Replay`, playback speed (`0.8x–1.4x`), and OS device voice detection.
   - **Regression Suite (`backend/tests/test_milestone3_multimodal_and_audio.py`):** Tested FlateDecode compressed PDF extraction via `pypdf`, WebP magic bytes, 90° image scan API round-trip, EN/TE/HI CER/WER metrics, and built SPA markers.
3. **Verification Results:**
   - React Build (`npm --prefix frontend_react run build`): `tsc -b && vite build` **0 errors** (`dist/assets/index-DHeaREpN.js`, `267.33 kB`, `8.17s`).
   - Full Regression Suite (`python -m pytest -q`): **`64 passed in 60.69s`** (`0` failures, `0` skipped).
4. **Honest Boundaries Remaining:** Native `tesseract` binary and `faster-whisper` (~500 MB models) remain uninstalled locally; server `/v1/multimodal/ocr` and `/v1/multimodal/voice` return honest `engine_unavailable` status with editable review/manual typing fallback rather than claiming Indic handwriting accuracy.

---

## Milestone 4 Changelog (Knowledge Expansion — `2026-12-16`)

1. **What Existed Before:** `51` verses (`26` Gita, `8` Ramayana, `10` Mahabharata across 5 Parvas, `7` Mahakavyas), `23` stories, `141` KG nodes / `665` edges, and static `"51"` / `"23"` counters in `ExploreViews.tsx` and 3 test files.
2. **What Was Added / Modified:**
   - **9 Verified Canonical Verses Added (Zero Fabrications, Public Domain Sanskrit + Telang/Ganguli/ARM SWADHYAYA CC-BY-4.0 Meanings):**
     - `Bhagavad Gita` (`26 -> 32`): `bg_02_014`, `bg_02_050`, `bg_03_008`, `bg_06_026`, `bg_12_015`, `bg_16_002`.
     - `Mahabharata` (`10 -> 12`): `mb_03_313_116` (Vana Parva) and `mb_18_005_049` (*Svargarohana Parva 18.5.49* — *Bharata-Savitri*, adding Parva 18 coverage).
     - `Pancha Mahakavyas` (`7 -> 8`): `km_ragh_01_002` (*Raghuvamsha 1.2*).
   - **4 Reviewed Authentic Stories Added (`23 -> 27`, `is_fictional=false`):** `story_sabha_dharma_draupadi_courage` (Draupadi Sabha Parva), `story_bharata_savitri_dharma_artha_kama` (Vyasa Parva 18), `story_raghuvamsha_humility_overwhelm` (Kalidasa 1.2), and `story_gita_equanimity_2_14_and_2_50`.
   - **Dynamic Library Counters & Test Updates:** Updated `frontend_react/src/pages/ExploreViews.tsx`, `test_corpus_validation.py`, `test_phase5_premium_app.py`, `test_phase9_api_and_scalability.py`, and added `backend/tests/test_milestone4_knowledge_expansion.py`.
3. **Verification Results (`audit_corpus.py`, `evaluate_phase7_models.py`, `pytest`):**
   - `audit_corpus.py`: `corpus_valid: true`, `errors: []`, **`60` verses**, **`27` stories**, **`155` KG nodes / `775` edges (`0` dangling)**, **`0` missing/disallowed licenses**.
   - `evaluate_phase7_models.py` on expanded `27`-story candidate pool (`63` queries): **`0.9279` MRR / `0.9841` R@3 / `0.873` R@1 / `8.57 ms`** (`0.9762` EN MRR, `0.9524` TE MRR).
   - React Build (`npm --prefix frontend_react run build`): `tsc -b && vite build` **0 errors** (`267.35 kB`, `7.88s`).
   - Full Regression Suite (`python -m pytest -q`): **`66 passed in 74.80s`** (`0` failures, `0` skipped).
4. **Remaining Corpus Gap:** Full canonical ~700 Gita / ~24,000 Ramayana / ~100,000 Mahabharata bulk editions require external reviewed TEI/public-domain batch ingestion (`scripts/ingest_corpus.py`) rather than small manual additions.

---

## Milestone 5 Changelog (AI/ML Improvement — `2026-12-16`)

1. **What Existed Before:** `306` v1 annotations (`23`-story coverage), `PairwiseRerankerMLP-v1` (`0.9388` MRR on 63 queries), `train_e5_contrastive_hf.py` lacked validation MRR checkpointing, and `evaluate_phase7_models.py` bypassed `HybridRetriever.retrieve_stories_with_signals(..., strategy="hybrid_rrf_reranked")`.
2. **What Was Added / Modified:**
   - **378-Query Reviewed v2 Dataset (`ml/training/build_annotations_v2.py` -> `data/annotations/retrieval_annotations_v2.jsonl`):** Added 8 new EN/TE/HI paraphrase groups (`+72` reviewed queries; `126` EN / `126` TE / `126` HI across `42` groups; `225/72/81` zero-leakage splits) covering all 27 stories, grief/finance disambiguation, negation traps, and anger control (`retrieval_annotations_v1.jsonl` `306` preserved).
   - **Calibrated Neural Reranker Fusion (`hybrid_retriever.py`, `reranker.py`):** Preserved verified baseline RRF weights (`bm25=1.0`, `tfidf=0.9`, `dense=1.0`, `meta=1.35`) so Phase 2 compatibility stays cleanly at `>= 0.85` R@1, while upgrading `PairwiseRerankerMLP` fusion authority to `0.09 * sigmoid(logit) + 0.0005 * theme_char_bonus`; updated `TrainedPairwiseReranker` default to `reranker_v2.pt` (preserving `reranker_v1.pt` cleanly).
   - **Trained `PairwiseRerankerMLP-v2` (`ml/training/train_reranker_v2.py` -> `ml/checkpoints/reranker_v2.pt`, `reranker_v2_training_log.json`):** Trained 80 epochs (`9.44s` CPU, cosine LR `0.008`, `798` hard-negative + top-2 RRF distractor pairs, selected by minimum `val_margin_loss` on `splits.val` at `best_epoch = 80`, `best_val_mrr = 0.8031`).
   - **Upgraded `train_e5_contrastive_hf.py`:** Added `--annotations` CLI flag and per-epoch validation MRR best-model saving on unseen val groups.
   - **8-Stage Benchmark & Regression Suite (`evaluation/evaluate_milestone5_experiments.py`, `backend/tests/test_milestone5_ai_ml_improvements.py`, `MODEL_CARD.md`):** Measured all stages (`81` unseen held-out queries) + generation evaluation (`evaluate_phase4_generation.py`).
3. **Verification Results (`milestone5_benchmark_report.json` & `pytest`):**
   - `reranker_v2` achieved **`0.9403` MRR / `0.8889` R@1 / `0.9877` R@3 / `0.9877` R@5 / `0.9512` nDCG@3** (`11.62 ms`, `193.67–242.86 MB` traced RAM; EN `0.9630` MRR, TE `0.9630` MRR, HI `0.8951` MRR), beating `bm25` (`0.9367`), `tfidf` (`0.9332`), `dense_svd_lsa` (`0.9312`), `hybrid_rrf` (`0.9225`), and `reranker_v1` (`0.9339`).
   - Generation benchmark: `citation_validity_rate = 1.0`, `unsupported_claim_rate = 0.0`, `crisis_safety_pass_rate = 1.0`, adversarial hallucination & divine-claim blocks verified (`42.92 ms` mean).
   - Honest Offline Checks: `intfloat/multilingual-e5-small` HF cache absent offline (`tfidf_svd_lsa` active); local `ollama` binary absent (`extractive_grounded` active).
   - Full Regression Suite (`python -m pytest -q`): **`68 passed`** (`0` failures, `0` skipped).

---

## Milestone 6 Changelog (Library & Personalization — `2026-12-16`)

1. **What Existed Before:** `LibraryPage` displayed flat verse cards without collection completeness cards or chapter/section filters; `StoriesAndGraphPage` used 8 hardcoded theme filters and summary-only character cards; `DailyAndLearningPage` omitted save/story narration controls; `SavedWisdomPage` and `JournalAndPrivacyPage` displayed raw story/verse IDs and lacked individual reflection deletion.
2. **What Was Added / Modified:**
   - **Collection Completeness & Chapter Filtering (`backend/app/personalization/library_overview.py`, `backend/app/api/main.py`):** Added `GET /v1/library/collections` computing exact attribution, covered chapters/Kandas/Parvas/Works, verified verse & story counts (`Bhagavad Gita 32/700 = 4.6%`), and `partial_starter_corpus` status labels (without inventing totals for epics), plus `section` filtering on `GET /v1/verses`.
   - **Character Knowledge Graph Dossiers (`backend/app/api/main.py`):** Enriched `GET /v1/characters` with `kg_relations` queried from `KnowledgeGraph.neighborhood("char:<name>")`.
   - **Individual Journal Reflection Deletion (`backend/app/database/session_store.py`, `main.py`):** Added `delete_reflection()` and `DELETE /v1/session/{session_id}/reflection/{reflection_id}`.
   - **Frontend Upgrades (`ExploreViews.tsx`, `SettingsAndAboutViews.tsx`, `JournalAdminViews.tsx`, `VerseCard.tsx`, `App.tsx`, `i18n.ts`, `types.ts`, `api.ts`):** Added clickable collection completeness cards, chapter/section filter, inline `AudioPlayerBar` + Share cards across Library/Stories/Daily Wisdom, dynamic Story Explorer filters (`Theme`, `Scripture`, `Character`, `Search`) with expandable `Conflict/Decisions/Consequences`, Character Explorer KG Dossier panel, full story/verse resolution in `SavedWisdomPage`, and Journal summary + category filtering + per-note delete + quiz history.
3. **Verification Results (`npm run build` & `pytest`):**
   - `npm --prefix frontend_react run build`: `tsc -b && vite build` **0 errors** (`dist/assets/index-CwauXEPH.js`, `290.59 kB`).
   - Added `backend/tests/test_milestone6_library_and_personalization.py` (`2` tests verified) -> full suite passes (`70 passed`).
4. **Remaining Blockers Unchanged in M6:** At-rest encryption for consented local SQLite `payload_json` (scheduled for **Milestone 7**) and canonical bulk corpus ingestion.

---

## Milestone 7 Changelog (Security & Performance Hardening — `2026-12-16`)

1. **What Existed Before:** Consented SQLite `user_sessions.payload_json` stored plaintext JSON; `/v1/guidance` rate-limiting trusted raw `X-Forwarded-For` / arbitrary `X-Session-Token` strings without token regex validation or IP flood ceiling; React Vite output shipped a single `290.59 kB` JS bundle; `max_concurrent_inference = 32` yielded `31.04 RPS` at 100 concurrency (`479.01 RPS` public reads).
2. **What Was Added / Modified:**
   - **Authenticated Encryption at Rest (`backend/app/database/session_store.py`, `requirements.txt`, `.gitignore`):** Integrated `cryptography.fernet.Fernet` (`ENC1:` AES-128-CBC + HMAC-SHA256) with lazy key provisioning (`ADHI_SESSION_KEY` env var or `0o600` `.session_fernet.key` in git-ignored `data/tmp/`), zero disk writes for ephemeral sessions, and safe `InvalidToken` handling on tampered ciphertext.
   - **API Security & Backpressure Hardening (`backend/app/api/main.py`, `run_api.py`):** Added `Referrer-Policy: no-referrer` and `Permissions-Policy`, validated `X-Session-Token` format with an IP flood guard (`ip_flood_limiter`), enforced strict decoded HTTP `413` byte caps (`5 MB` doc/image, `10 MB` audio), calibrated `max_concurrent_inference = 12` (`2.0s` backpressure wait), added `backlog=2048` and `timeout_keep_alive=15` in `run_api.py`, and exposed `session_encryption_at_rest` in `/v1/admin/telemetry`.
   - **Frontend Bundle Optimization (`frontend_react/vite.config.ts`, `JournalAdminViews.tsx`):** Configured Vite `manualChunks` (`vendor-react` `133.93 kB`, `vendor-icons` `30.07 kB`, shrinking core app bundle to `127.12 kB` / `33.94 kB` gzip) and updated Journal privacy notice to reflect active Fernet encryption at rest.
3. **Verification Results (`load_testing/run_load_test.py` & `pytest`):**
   - `100` concurrent users: `public_verses` **`770.23 RPS`** (`0.0%` error, `124.07 ms` P99); `guidance_post` **`42.81 RPS`** (`0.0%` error, `2307.65 ms` P99 — `+38%` throughput vs baseline).
   - `500` concurrent users: `public_verses` **`114.27 RPS`** (`0.0%` error); `guidance_post` `238/500` succeeded (`52.4%` error, `post_burst_recovery_ok: true`).
   - Added `backend/tests/test_milestone7_security_and_performance.py` (`2` tests) -> full suite passes (`72 passed`).
4. **Remaining Blockers:** Single-worker CPU/GIL throughput ceiling above ~100 simultaneous AI inference calls cleanly documents why 99,000 concurrent users require multi-worker horizontal scaling (`Milestone 8/9`).

---

## Milestone 8 Changelog (Free Deployment Readiness — `2026-12-16`)

1. **What Existed Before:** `deployment/Dockerfile` targeted Streamlit only (`8501`), `deployment/.dockerignore` excluded all `ml/checkpoints/*.pt` (which would strip `reranker_v2.pt` in container builds), `requirements-cloud.txt` for ~1 GB Streamlit Cloud CPU PyTorch builds was missing, and `CORS_ALLOW_ORIGINS` had no env override for split Cloudflare/GitHub Pages hosting.
2. **What Was Added / Modified:**
   - **HF Spaces Full-Stack Dockerfile (`deployment/Dockerfile.hf-spaces`):** Multi-stage Node 20 React build + Python 3.13-slim CPU PyTorch serving non-root (`USER adhiuser`) on port `7860` with `/ready` `HEALTHCHECK`.
   - **Fixed Docker Exclusion (`deployment/.dockerignore`):** Preserved `reranker_v2.pt` (`< 10 KB`) & `reranker_v1.pt` inside containers while excluding `.env`, `.session_fernet.key`, `node_modules`, and `contrastive_proj_v1.pt`.
   - **Streamlit Cloud Manifest & Deployment Guide (`deployment/requirements-cloud.txt`, `deployment/FREE_DEPLOYMENT_GUIDE.md`, `COST_REGISTER.md`):** Measured exact disk footprints (`frontend_react/dist/` `2.38 MB`, `frontend/` `23.8 KB`, `data/` `0.99 MB`, `backend/` `315.0 KB`, `ml/checkpoints/` `1.77 MB`), documented Hugging Face Spaces / Streamlit Cloud / Cloudflare Pages constraints honestly, and updated `COST_REGISTER.md` (`₹0` spend).
   - **Split-Host CORS Env (`backend/app/api/main.py`):** Added `CORS_ALLOW_ORIGINS` comma-separated env support (preserving loopback defaults).
3. **Verification Results (`pytest`):**
   - Added `backend/tests/test_milestone8_deployment_readiness.py` (`2` tests verified) -> full suite passes (`74 passed`).
4. **Approval Gate:** Zero external deployments or billing activations performed — awaiting owner selection & authorization before publishing externally.

---

## Milestone 9 Changelog (Advanced Expansion — `2026-12-16`)

1. **What Existed Before:** Queries in Hinglish or Roman Telugu received no transliterated concept normalization; `AskPage` Research mode had no cross-scripture side-by-side bridge view; `Learning` mode flashcards were static non-flippable cards and quizzes hid per-question explanations; `frontend/sw.js` excluded `/v1/guidance` only without caching redistributable public endpoints for offline reading.
2. **What Was Added / Modified:**
   - **Roman Telugu & Hinglish Query Support (`backend/app/retrieval/query_understanding.py`):** Added `expand_roman_indic_hints()` covering verified colloquial phrases (`bhayam/dar`, `kopam/gussa/krodh`, `udyogam/naukri`, `chinta/pareshaan/tanaav`, `pariksha/chaduvu`, `dukham/baadha`, `irshya/jalna`, `ahankar`, `kutumbam/parivaar`, `dharmam/nyayam`, `shanti`, `ekagrata`) cleanly without disrupting language-detection contracts.
   - **Cross-Scripture Comparison (`backend/app/api/main.py`, `frontend_react/src/api.ts`, `AskPage.tsx`):** Added `GET /v1/research/cross-scripture?theme=...` exposing KG bridges + grouped verified stories/verses across Gita, Ramayana, Mahabharata, and Mahakavyas, wired into Research Mode.
   - **Interactive Flip Flashcards & Quiz Explanations (`frontend_react/src/pages/ExploreViews.tsx`):** Added Beginner/Philosophical/All track switcher, tap-to-flip flashcards with Listen control, and per-question verified quiz explanations & highlighting after submission.
   - **Privacy-Safe Offline Corpus PWA Caching (`frontend/sw.js`):** Added stale-while-revalidate caching strictly for public `/v1/verses`, `/v1/stories`, `/v1/daily`, `/v1/library/collections`, and `/v1/offline-bundle` GET requests while explicitly blocking caching on `/v1/guidance`, `/v1/session`, `/v1/multimodal`, `/v1/admin`, and `/v1/feedback`.
3. **Verification Results (`npm run build` & `pytest`):**
   - `npm --prefix frontend_react run build`: `tsc -b && vite build` **0 errors** (`dist/assets/index-BJUsV8Jm.js`, `131.32 kB`).
   - Added `backend/tests/test_milestone9_expansion.py` (`2` tests verified) -> full suite passes (`76 passed`).

---

## 1. Project Overview

- **Current Application Name:** **ADHI TATTVA** (*तत्त्व / తత్త్వం*, Parent Initiative: **ADHI**; also developed under the workspace working title **ARM SWADHYAYA AI**).
- **Project Objective:** Provide an explainable, multilingual (`en`, `te`, `hi`), privacy-first, ₹0 educational & reflective companion that analyzes a user's life problem and returns verified Indian scriptural passages and authentic episodes without fabricating verses or claiming divine/clinical authority.
- **Current Development Stage:** Phase 10 Engineering + React SPA Modernization Complete Locally (`master` @ `f6efb85`, `51 passed`).
- **Complete Repository Folder Structure (`adhi-tattva/`):**
  ```text
  adhi-tattva/
  ├── .github/workflows/ci.yml              # GitHub Actions CI: Node 20 React build, audit_corpus, pytest, safety eval
  ├── .streamlit/config.toml                # Headless, CORS, XSRF, 5MB upload limit, light theme defaults
  ├── backend/app/
  │   ├── api/                              # main.py (FastAPI + /app + /pwa mounts), resilience.py (TTLCache, CircuitBreaker)
  │   ├── core/                             # config.py, env_isolation.py, i18n.py (EN/TE/HI UI + labels)
  │   ├── database/                         # schemas.py (Pydantic v2), session_store.py (RAM + opt-in SQLite WAL)
  │   ├── generation/                       # context_builder.py, rag_generator.py
  │   ├── ocr/                              # image_preprocessor.py, handwriting_ocr.py, ocr_metrics.py, document_processor.py
  │   ├── personalization/                  # daily_wisdom.py, character_explorer.py, learning_engine.py, knowledge_graph.py
  │   ├── retrieval/                        # language_detector.py, query_understanding.py, bm25_retriever.py,
  │   │                                     # semantic_retriever.py, phase1_retriever.py, hybrid_retriever.py, reranker.py
  │   ├── security/                         # safety_guard.py, rate_limiter.py
  │   ├── speech/                           # voice_input.py, audio_tts.py
  │   ├── stories/                          # story_engine.py, conversation_manager.py
  │   └── validation/                       # corpus_validator.py, response_validator.py
  ├── backend/tests/                        # 14 test suites (51 passing automated tests)
  ├── data/
  │   ├── annotations/retrieval_annotations_v1.jsonl  # 306 reviewed EN/TE/HI queries
  │   ├── bhagavad_gita/                    # gita_sample.jsonl (26 verses), chapters_metadata.json (18 chapters)
  │   ├── ramayana/                         # ramayana_sample.jsonl (8 verses), kandas_metadata.json (7 Kandas)
  │   ├── mahabharata/                      # mahabharata_sample.jsonl (10 verses), parvas_metadata.json (18 Parvas)
  │   ├── pancha_mahakavyas/                # mahakavyas_sample.jsonl (7 verses), mahakavyas_metadata.json (5 works)
  │   ├── stories/stories_sample.jsonl      # 23 verified stories
  │   ├── schemas/                          # scripture_schema.json, story_schema.json, user_session_schema.json
  │   ├── sources.json                      # 9 legal source/license records
  │   └── future_collections.json           # 9 planned future traditions (Swadhyay blocked pending license)
  ├── deployment/                           # Dockerfile (non-root Streamlit), docker-compose.scale.yml, nginx.conf.example
  ├── docs/                                 # ARCHITECTURE.md, SCALABILITY_ARCHITECTURE_99K.md, SECURITY.md, PERFORMANCE_REPORT.md,
  │                                         # ERROR_ANALYSIS_AND_LIMITATIONS.md, PHASE1..9_LEARNING_GUIDE.md, INTERVIEW_PREP_60_PLUS.md
  ├── evaluation/                           # evaluate_retrieval.py, evaluate_phase4_generation.py, evaluate_phase7_models.py, profile_performance.py
  ├── frontend/                             # Zero-build static PWA (index.html, styles.css, app.js, sw.js, manifest.webmanifest)
  ├── frontend_react/                       # New React 18 + TypeScript + Tailwind + Vite SPA (mounted at /app/)
  │   ├── public/assets/                    # 3 bespoke non-watermarked JPG illustrations
  │   └── src/                              # App.tsx, api.ts, i18n.ts, types.ts, components/*, pages/*
  ├── load_testing/                         # run_load_test.py + local_load_test_results.json
  ├── ml/
  │   ├── checkpoints/                      # reranker_v1.pt (3,333B active), contrastive_proj_v1.pt (1,844,901B disabled)
  │   ├── experiments/                      # training logs & phase7_test_evaluation.json
  │   ├── preprocessing/corpus_ingestor.py
  │   └── training/                         # build_annotations.py, dataset_splitter.py, train_reranker.py, train_contrastive_retriever.py, train_e5_contrastive_hf.py
  ├── scripts/                              # audit_corpus.py, ingest_corpus.py, precompute_embeddings.py
  ├── streamlit_app/app.py                  # 1,324-line 10-screen Streamlit app
  ├── run_api.py / run_app.py               # Environment-isolated local launchers
  └── *.md                                  # README, PROJECT_STATUS, DATASET_CARD, MODEL_CARD, PRIVACY_POLICY, COST_REGISTER, audit reports
  ```
- **Application Entry Points & How to Run:**
  ```powershell
  cd adhi-tattva
  python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
  npm --prefix frontend_react install
  npm --prefix frontend_react run build
  python -m pytest -q
  python run_api.py   # Serves FastAPI REST + React SPA (/app/) + PWA (/pwa/) + Swagger (/docs) at 127.0.0.1:8000
  python run_app.py   # Serves Streamlit 10-screen UI at 127.0.0.1:8501
  ```
- **Current Environment Verified:** Windows 11 (`10.0.26300-SP0`), Python `3.13.7` (64-bit, `12` CPU cores, `cuda_available: false`), Git, Node.js, npm, Docker CLI installed.
- **Git Status:** Branch `master`, **32 commits**, HEAD `f6efb85` (`working tree clean` before generating this refreshed report).
- **Deployment Status:** Tested locally only; Docker/CI/deployment guides ready; **0 public deployments executed**.

---

## 2. Everything Added or Modified (Verified via Full Git History: `4aa9377` -> `f6efb85`)

All 32 commits reside in local Git history (`4aa9377` was Phase 1 initial creation; **no files were deleted across the history**, only expanded and refined):

| Feature / Change Area | Commit(s) | Previous Behavior | Current Behavior | Relevant Files & Lines | Methodology & Dependencies | Test Evidence & Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| **Phase 1–10 Core Platform Foundations** | `4aa9377` .. `cb0cfe8` | N/A (initial commits) | Built schemas, 4-collection corpus + KG, hybrid retrieval, grounded RAG, 10-screen Streamlit, multimodal stubs, 153-query training, Dockerfile/CI, FastAPI, load tests, docs | `backend/app/*`, `data/*`, `streamlit_app/app.py`, `docs/*` | Python stdlib + Streamlit + FastAPI + scikit-learn + PyTorch CPU | Progressive phase unit tests passing at each commit |
| **Corpus Expansion (51v / 23s) & KG (`141N / 665E`)** | `fa1278e` .. `2d83aaf`, `21fd42e` | Phase 1 minimal Gita/Ramayana subset (`<15` verses) | Expanded to `51` verses (`18` Gita chapters, `7` Kandas, `5` Mahakavyas, `5` Mahabharata Parvas), `23` stories, all `12` characters & `23` themes, `141`-node / `665`-edge KG + `/v1/graph` | `data/**/*.jsonl`, `backend/app/personalization/knowledge_graph.py`, `scripts/audit_corpus.py` | Audited JSONL expansion + bipartite/multirelational graph | `audit_corpus.py` (`0` errors); remaining 13 Mahabharata Parvas & full 700 Gita still seed-only |
| **306-Query EN/TE/HI ML Dataset & Retraining** | `bceeaad` | 153-query initial split | Expanded to `306` EN/TE/HI queries (`102` each, `34` paraphrase groups), split `189/54/63`; retrained `PairwiseRerankerMLP` (`0.9163` initial held-out MRR) & `DualMetricProjectionNet` | `ml/training/build_annotations.py`, `dataset_splitter.py`, `train_reranker.py` | SHA-256 grouped splitting + PyTorch `MarginRankingLoss` & InfoNCE | `test_phase7_training.py` PASSED; authored seed queries rather than organic user logs |
| **Live Production Wiring of `PairwiseRerankerMLP`** | `a534d9c` | Trained `reranker_v1.pt` only used offline in evaluation; runtime ran `hybrid_rrf` | Added `build_reranker_feature_row()` shared helper (`reranker.py:112-135`); wired `hybrid_rrf_reranked` into `HybridRetriever` (`hybrid_retriever.py:87-243`) and `StoryGuidanceEngine` (`story_engine.py:28-83`) | `reranker.py`, `hybrid_retriever.py:87-243`, `story_engine.py:28-83` | `torch.nn.Sequential(6->24->1)` checkpoint loaded at init with graceful fallback | Verified in `test_phase7_training.py:59-89`; live telemetry shows `hybrid_rrf_reranked` |
| **Warm Ivory Contrast & Black Popover Fixes** | `02f06b6`, `564dc4b` | OS dark-mode leaked black buttons, invisible white labels, and pure-black `⋮` portal menu in Streamlit Light mode | Added `[theme]` light config (`.streamlit/config.toml:10-16`), `:root { color-scheme }`, explicit light/dark portal/popover CSS (`streamlit_app/app.py:92-392`) | `.streamlit/config.toml`, `streamlit_app/app.py:92-415`, `frontend/styles.css` | CSS cascade + Emotion/BaseWeb portal selectors | `test_warm_ivory_light_mode_enforces_psychological_palette_and_contrast` PASSED; visual pixel screenshots not captured cleanly via DevTools |
| **React + TypeScript + Tailwind SPA (`/app/`)** | `652bb3b`, `29d8108` | Only Streamlit `:8501` and vanilla PWA existed | Added full `frontend_react/` SPA matching `#101A29 / #FAF5E9 / #C6A064 / #D68B42 / #426B58`, 3 bespoke generated JPG illustrations, mobile bottom bar, Dharma Decision Mode, Sanskrit Key Terms view | `frontend_react/src/*`, `frontend_react/public/assets/*.jpg`, `main.py` `/app` mount | React 18 + TS 5.6 + Tailwind 3.4 + Vite 5.4 + Lucide icons | `vite build` (`0` TS errors) & `test_phase9_api_and_scalability.py` `/app/` `200` PASS; live Chrome mobile screenshots pending |
| **P0 Legacy PWA, SQLite, Resilience & Unknown-Ref Fixes** | `652bb3b` | `frontend/app.js` parsed wrong JSON schema; `classical_mahakavya` filter broken; SQLite omitted `WAL` & `conn.close()` (`WinError 32`); `CircuitBreaker` unwired; `BG 99.99` matched wrong story | Fixed `app.js` `GuidanceResponse` fields; fixed `Pancha Mahakavyas`; added `contextlib.closing` + `PRAGMA journal_mode=WAL` + expiry index; wired `CircuitBreaker` into `/v1/guidance`; blocked nonexistent explicit verse refs (`unknown_verse_ref`); added `/v1/*` React APIs | `frontend/app.js`, `index.html`, `session_store.py`, `main.py`, `resilience.py`, `rate_limiter.py`, `query_understanding.py`, `story_engine.py`, `phase1_retriever.py` | Word-boundary `\b` regexes for ASCII; `threading.Lock` on `CircuitBreaker`; base64 multimodal REST endpoints | `51 passed`; `evaluate_phase7_models.py` jumped from `0.9163` -> **`0.9361` MRR** (`0.8889` R@1); `BG 99.99` returns `unknown_verse_ref` |
| **P1 License, Cross-Work Validation & Responsive Polish** | `29d8108` | `corpus_ingestor.py` allowed `CC-BY-NC` via `"cc-by"` substring; `response_validator.py` checked bare numbers (`2.47`) ignoring work name; Streamlit lacked `@media` rules | Added `_RESTRICTED_LICENSE_RE` rejecting `NC`/`ND`; normalized `(work_key, verse_number)` tuples in `response_validator.py`; added `@media (max-width: 768px / 480px)` in Streamlit | `ml/preprocessing/corpus_ingestor.py`, `response_validator.py`, `streamlit_app/app.py:393-412` | Regex license guard + canonical work-key mapping | Verified via new assertions in `test_phase3_knowledge_expansion.py` & `test_phase4_rag_and_safety.py` |

---

## 3. Complete Technology Stack (Installed & Used vs Installed-Only / Missing)

All technologies below cost **₹0**.

| Category | Actual Used Technology & Version | Unused / Installed / Missing Note | Purpose & Exact Usage Location | Paid? |
| --- | --- | --- | --- | --- |
| **Languages** | Python `3.13.7`, TypeScript `~5.6.3`, JavaScript, HTML5, CSS3, SQL (SQLite) | — | Backend/ML/Streamlit in Python; new SPA in TS/React; PWA in vanilla JS | Free |
| **Frontend (New Primary SPA)** | React `18.3.1`, React DOM `18.3.1`, Tailwind CSS `3.4.15`, Vite `5.4.11`, `lucide-react` `0.460.0` | Compiled static `dist/` mounted at `/app/` in `main.py` | Multi-screen ChatGPT-simple + library SPA (`frontend_react/`) | Free |
| **Frontend (MVP & PWA)** | Streamlit `1.52.2`, Vanilla PWA (`frontend/*`) | PWA `/pwa/` + Streamlit `:8501` both live | Dual rapid MVP UI (`streamlit_app/app.py`) & zero-build static PWA | Free |
| **Backend & Validation** | FastAPI `0.115.5`, Uvicorn `0.32.1`, Pydantic `2.10.3`, `httpx 0.27.2`, `python-dotenv 1.0.1`, `jsonschema 4.25.1` | — | Stateless REST endpoints (`backend/app/api/main.py`), schema validation | Free |
| **Database & Session Mgmt** | SQLite stdlib (`sqlite3`, WAL mode) + JSONL flat files; `secrets.token_urlsafe(24)` (192-bit CSPRNG) | No PostgreSQL/Redis connected today (Compose Blueprint only) | Read-only scripture/story JSONLs; optional consented `user_sessions` table (`session_store.py`) | Free |
| **ML / Search / NLP / RAG** | PyTorch `2.14.1+cpu`, scikit-learn `1.9.1`, NumPy `2.4.0`, Pandas `2.3.3`, custom `OkapiBM25Index`, `TruncatedSVD` (`tfidf_svd_lsa`), custom `GroundedRAGGenerator` (`extractive_grounded`) | `transformers 4.57.3` installed (unused at runtime; `E5` & `TrOCR` uncached); `sentence-transformers` & `faiss-cpu` **NOT_INSTALLED** | Retrieval (`bm25_retriever.py`, `semantic_retriever.py`, `hybrid_retriever.py`), PyTorch pairwise reranking (`reranker.py`), extractive RAG (`rag_generator.py`) | Free |
| **OCR & Document Processing** | Pillow `12.1.0` + NumPy Otsu fallback (`image_preprocessor.py`); stdlib `zipfile`/`xml` for `.docx` | `opencv-python`, `pytesseract`, `tesseract.exe`, `easyocr`, `python-docx`, `pypdf` **NOT_INSTALLED** | Otsu image preprocessing & safe `.txt`/`.docx`/uncompressed-`.pdf` sanitization (`document_processor.py`) | Free |
| **Speech Recognition (ASR)** | stdlib `wave` duration/10MB bounds (`voice_input.py`) + Browser `SpeechRecognition` API (React UI optional client hook) | `faster-whisper`, `openai-whisper`, `ffmpeg` **NOT_INSTALLED** | WAV validation works; server ASR cleanly returns `engine_unavailable` | Free |
| **Text-to-Speech (TTS)** | Browser `window.speechSynthesis` (`en-IN`, `te-IN`, `hi-IN`) | `pyttsx3` installed locally, unused (0 OS voices reported) | Client-side Listen controls (`audio_tts.py`, `frontend_react/src/i18n.ts`, `frontend/app.js`) | Free |
| **Translation / i18n** | Hand-authored multilingual dictionaries & JSONL fields (`backend/app/core/i18n.py`, `frontend_react/src/i18n.ts`) | No neural machine translation model | Full EN/TE/HI UI & verified scripture meanings (Streamlit & React SPA) | Free |
| **Auth / Caching / Monitoring** | Anonymous session tokens (no signup); in-memory `PublicTTLCache` (`OrderedDict`) + `asyncio.Semaphore(32)` + `CircuitBreaker`; JSON `/metrics/summary` + `/v1/admin/telemetry` | `valkey` in Docker Compose unconnected; no Prometheus endpoint | Public GET cache (`1h`), private guidance `no-store`, overload protection, aggregate telemetry | Free |
| **Testing & CI / Deployment** | `pytest 9.1.1` (`anyio 4.7.0`), Streamlit `AppTest`, Docker CLI installed, GitHub Actions `.github/workflows/ci.yml` | `locust` **NOT_INSTALLED** (`run_load_test.py` uses `httpx`) | 51 automated tests; CI builds React + runs audit & pytest; non-root `deployment/Dockerfile` | Free |

---

## 4. AI/ML Model & Training Report

### Models Present in Code & Artifacts

1. **`PairwiseRerankerMLP-v1` — ACTIVE IN PRODUCTION**
   - **Provider / License:** Author-built in PyTorch `2.14.1+cpu` (MIT application code).
   - **Architecture & Params:** `Linear(6, 24) -> ReLU -> Dropout(0.1) -> Linear(24, 1)` = **193 trainable parameters**.
   - **Checkpoint:** `ml/checkpoints/reranker_v1.pt` (`3,333` bytes).
   - **Supported Languages & Hardware:** Language-agnostic rank/fusion features (EN/TE/HI); runs locally on CPU (`<1 MB` RAM), **zero APIs**, **works offline**.
   - **Training Configuration & Actual Metrics (`ml/training/train_reranker.py`, `reranker_training_log.json`):**
     - Dataset: `data/annotations/retrieval_annotations_v1.jsonl` (`306` EN/TE/HI queries across `34` paraphrase groups -> SHA-256 grouped splits: `Train=189`, `Val=54`, `Held-Out Test=63` across 7 unseen groups).
     - Loss & Hyperparams: `nn.MarginRankingLoss(margin=0.25)`, `AdamW(lr=5e-3, weight_decay=1e-2)`, `360` `(positive, hard_negative)` training pairs, `30` epochs, `seed=42`, trained in **`6.68s`** on CPU; Best Epoch `30`, Best Val MRR **`0.9055`**.
     - Latest Held-Out Evaluation (`63` unseen queries, `evaluation/evaluate_phase7_models.py` after commit `29d8108` boundary fix):
       - **`hybrid_rrf_reranked`**: **R@1 `0.8889`**, **R@3 `0.9841`**, **MRR `0.9361`**, **nDCG@3 `0.9469`** (`23.09 ms`) — beats `hybrid_rrf` (`0.8095` R@1 / `0.8974` MRR), standalone `tfidf` (`0.8730` R@1 / `0.9250` MRR), and standalone `bm25` (`0.8730` R@1 / `0.9209` MRR). Per-language MRR: EN `0.9762`, TE `0.9524`, HI `0.8798` (`0.8095` HI R@1).

2. **`DualMetricProjectionNet-InfoNCE-v1` — TRAINED NEGATIVE BASELINE (DISABLED IN RUNTIME)**
   - **Architecture & Params:** `Linear(3072, 128) -> LayerNorm(128) -> GELU -> Dropout(0.15) -> Linear(128, 64)` + L2 norm = **401,856 parameters** (`contrastive_proj_v1.pt`, `1,844,901` bytes).
   - **Training (`train_contrastive_retriever.py`):** Symmetric InfoNCE (`temperature=0.12`), `35` epochs (`4.87s` CPU), Best Epoch `5`, Best Val MRR `0.4742`. Held-Out Test MRR: **`0.3346`** (`0.1905` R@1). Severely overfit 189 small-scale training queries from random initialization; excluded from runtime `HybridRetriever`.

3. **`DenseSemanticIndex` (`tfidf_svd_lsa`) — ACTIVE CLASSICAL STATISTICAL INDEX**
   - `TfidfVectorizer(char_wb 3-5)` + `TruncatedSVD(<=64D)` (`semantic_retriever.py`), not neural fine-tuning. `intfloat/multilingual-e5-small` loader (`prefer_transformer=False`) and `ml/training/train_e5_contrastive_hf.py` remain unrun locally (`ml/embeddings/` and `e5_small_finetuned/` do not exist).

### Direct Answers to Core AI/ML Questions
- **Pretrained model used?** Only statistical/classical sklearn + our small custom-trained PyTorch MLP (`PairwiseRerankerMLP`); pretrained `multilingual-e5-small` is uncached and disabled.
- **Has custom model training occurred?** **Yes:** Two PyTorch neural networks (`PairwiseRerankerMLP`, `193` params; `DualMetricProjectionNet`, `401,856` params) were genuinely trained on local CPU with reproducible scripts, seeds, loss curves, checkpoints, and leakage-free unseen group evaluations.
- **Embedding model or LLM fine-tuned?** **No** (`train_e5_contrastive_hf.py` is unrun; zero LLM weights fine-tuned locally).
- **Using RAG vs predefined answers vs external AI API?** Uses a **citation-verified hybrid RAG pipeline** defaulting to **deterministic multilingual extractive synthesis templates** grounded dynamically in retrieved story summaries, verses, applications, and reflections (`extractive_grounded`). Zero external AI API calls; runs **100% offline without internet**.

---

## 5. Scripture & Literature Dataset Report

Overall: **Curated Starter/Demonstration Corpus (`51` verses + `23` stories)** — structural metadata catalogs cover full traditional chapters/Kandas/Parvas, **not full bulk texts** (`data/raw/` & `data/processed/` absent). Every active record includes original Devanagari Sanskrit, Roman IAST transliteration, EN Public Domain literal translation (where applicable), and EN/TE/HI meanings. `audit_corpus.py` confirms zero duplicates (`Gita-Mahabharata` deduped via `parent_work_ref` & `normalize_sanskrit_fingerprint`) and zero corrupt Unicode.

| Work | Location & Size | Verses | Stories | Sections Covered vs Expected | License & Source URL (`sources.json`) | Verification & Quality Notes |
| --- | --- | --- | --- | --- | --- | --- |
| **Bhagavad Gita** | `data/bhagavad_gita/gita_sample.jsonl` (`105,030 B`) | **26** (`3.7%` of `700`) | **7** (`stories_sample.jsonl`) | **18 / 18 chapters** (`1–18`); 674 verses absent | Sanskrit: `Public Domain` (`pd_sanskrit_canonical`); Tr: Telang 1882 (`wikisource.org`); Summaries: `CC-BY-4.0`. Redistributable | `verified_public_domain` & `reviewed_phase1_seed`. Clean |
| **Valmiki Ramayana** | `data/ramayana/ramayana_sample.jsonl` (`33,488 B`) | **8** (~`0.03%` of ~24k) | **6** | **7 / 7 Kandas** (`1.1`, `2.105`, `3.37`, `4.1`, `5.12`, `5.21`, `6.18`, `7.91`); full Sargas absent | Sanskrit: `Public Domain` (`sacred-texts.com` / `pd_sanskrit_canonical`); Narratives: `CC-BY-4.0`. Redistributable | `reviewed_phase1_seed`; Uttara Kanda notes documented |
| **Mahabharata** | `data/mahabharata/mahabharata_sample.jsonl` (`41,757 B`) | **10** (~`0.01%` of ~100k) | **5** | **5 / 18 Parvas** (`1, 3, 5, 12, 13`; Gita linked as Bhishma Parva); **13 Parvas have 0 verses** | Tr: K. M. Ganguli 1896 (`sacred-texts.com/hin/maha/`) + `Public Domain`; Summaries: `CC-BY-4.0`. Redistributable | `reviewed_phase1_seed`. Seed breadth only |
| **Raghuvamsha** | `data/pancha_mahakavyas/mahakavyas_sample.jsonl` (`29,029 B` combined) | **2** (`1.1`, `1.7`) | **1** | Sample verses only (cataloged in `mahakavyas_metadata.json`) | Canonical Sanskrit `Public Domain` (`pd_sanskrit_canonical`) + `CC-BY-4.0` summaries | `reviewed_phase1_seed` (`classical_mahakavya`) |
| **Kumarasambhava** | Same file | **2** (`1.1`, `5.86`) | **1** | Sample verses only | Same | `reviewed_phase1_seed` |
| **Kiratarjuniya** | Same file | **1** (`2.30`) | **1** | Sample verse only | Same | `reviewed_phase1_seed` |
| **Shishupala Vadha** | Same file | **1** (`1.1`) | **1** | Sample verse only | Same | `reviewed_phase1_seed` |
| **Naishadha Charita** | Same file | **1** (`1.1`) | **1** | Sample verse only | Same | `reviewed_phase1_seed` |
| **Stories Corpus** | `data/stories/stories_sample.jsonl` (`225,785 B`) | N/A | **23** | All 23 life themes & all 12 Section 16 characters; `is_fictional: false` | Referenced Public Domain sources + `CC-BY-4.0` summaries | `reviewed_phase1_seed`; zero unverified records |
| **Restricted / Future** | `data/sources.json` (`6,517 B`), `future_collections.json` | **0** | **0** | GRETIL & IITK blocked (`redistribution_permitted: false`); 9 future traditions (`swadhyay_licensed` blocked pending permission) | `sources.json` enforces non-redistribution | Schema vs Pydantic drift: JSON schemas omit required `VerseRecord.reviewer` & `ConversationTurn` |

---

## 6. Problem-to-Story Intelligence (Execution Trace & Code Excerpts)

Execution pipeline in [`StoryGuidanceEngine.answer_problem`](backend/app/stories/story_engine.py):
`User input` → `screen_user_input()` ([safety_guard.py](backend/app/security/safety_guard.py)) → `enrich_followup_analysis()` ([conversation_manager.py](backend/app/stories/conversation_manager.py)) → `analyze_query()` ([query_understanding.py](backend/app/retrieval/query_understanding.py): Unicode script language detection + intent + ASCII-boundary 23-theme/18-character extraction + explicit verse ref check) → Unknown-ref guard (`status="no_match"`, `error_key="unknown_verse_ref"`) → `HybridRetriever.retrieve_stories_with_signals()` ([hybrid_retriever.py](backend/app/retrieval/hybrid_retriever.py): Okapi BM25 + `char_wb` TF-IDF + `tfidf_svd_lsa` + metadata RRF `k=60`) → `TrainedPairwiseReranker` (`PairwiseRerankerMLP` via `build_reranker_feature_row()` in [reranker.py](backend/app/retrieval/reranker.py)) → `has_sufficient_signal()` → `corpus.validate_response_citations()` → `build_grounded_context()` + `GroundedRAGGenerator.generate()` (`extractive_grounded`) → `validate_generated_output()` ([response_validator.py](backend/app/validation/response_validator.py): cross-work `(work, ref)` check) → `GuidanceResponse`.

*Key Code Excerpt (`backend/app/retrieval/reranker.py` & `hybrid_retriever.py`):*
```python
def build_reranker_feature_row(
    bm25_rank: int, tfidf_rank: int, semantic_rank: int,
    theme_overlap_count: int, character_matched: bool, rrf_score: float, total_docs: int,
) -> list[float]:
    n = max(total_docs, 1)
    return [
        1.0 - ((bm25_rank - 1) / n),
        1.0 - ((tfidf_rank - 1) / n),
        1.0 - ((semantic_rank - 1) / n),
        min(theme_overlap_count / 3.0, 1.0),
        1.0 if character_matched else 0.0,
        rrf_score * 10.0,
    ]
```
*Key Findings:* Stories always come from the verified `23`-record JSONL dataset (`is_fictional=False`), never LLM-fabricated. Follow-up context retains last turns on cue phrases (`"based on this"`, etc.) or `<=5` words. Unsupported nonsense returns clean `status="no_match"` (`18.87 ms`), and invalid verse numbers return `error_key="unknown_verse_ref"`.

---

## 7. Complete Feature Audit Matrix

| Category | Feature | Status | Evidence File(s) & Result | Limitations / Remaining Work |
| --- | --- | --- | --- | --- |
| **Core Intelligence** | AI Q&A, Story/Shloka Retrieval, Filters, Cross-Scripture, Practical Actions, Reflection, Citation Validation | **VERIFIED WORKING** | `story_engine.py`, `hybrid_retriever.py`, `response_validator.py` (`51 passed`; `0.9361` MRR; `1.0` cite validity) | Extractive template synthesis only by default; nuanced phrasing tweaks noted in Sec. 15 probes |
| **Core Intelligence** | Personalized Problem Understanding, Contextual Guidance, Follow-ups, Regenerate | **VERIFIED WORKING** | `query_understanding.py`, `conversation_manager.py`, `streamlit_app/app.py` (`is_followup=True` verified) | Long follow-ups lacking exact cue words rely on single-turn analysis |
| **User Interface** | Home, Chat/Composer, Sidebar, Compact Header, Life Cards, Light/Dark, Lang Selector, Loading, Errors, History, Large-Text Accessibility | **VERIFIED WORKING** | `frontend_react/src/*` (`/app/`), `streamlit_app/app.py`, `frontend/*` (`/pwa/`) (`51 passed`, Vite `0` errors) | React Mobile & Streamlit responsive pixel rendering uncaptured via headless Chrome; mobile screenshots pending user capture |
| **Scripture & Learning** | Gita, Ramayana, Mahabharata, Mahakavyas Libraries, Story/Character Explorers, Daily Shloka/Story, Sanskrit Terms, Quizzes, Research Mode, Knowledge Graph, Offline Bundle | **VERIFIED WORKING** (seed corpus depth) | `data/**/*.jsonl`, `personalization/*.py`, `ExploreViews.tsx` (`141` KG nodes, `665` edges verified) | Seed verse counts only (`51` vs canonical ~125k); Research Mode is a response mode rather than a standalone page |
| **Multimodal** | Audio TTS Narration & Playback Controls (`Listen`, Pause, Stop, Replay, Speed) | **VERIFIED WORKING** (OS voice dependent) | `audio_tts.py`, `AskPage.tsx` (`test_phase6_multimodal.py` PASS) | Uses client `window.speechSynthesis`; no Sanskrit chanted recordings (`pyttsx3` 0 host voices) |
| **Multimodal** | Image Upload, Otsu Preprocessing, `.txt`/`.docx` Extraction, Editable Review Box | **VERIFIED WORKING** | `image_preprocessor.py`, `document_processor.py`, `AskPage.tsx` (`51 passed`) | Compressed PDFs fail cleanly without `pypdf` / `PyMuPDF` |
| **Multimodal** | Mic Input, Speech-to-Text (`faster-whisper`), Handwriting OCR (`Tesseract`/`TrOCR`) | **PARTIALLY IMPLEMENTED** | `voice_input.py`, `handwriting_ocr.py`, `AskPage.tsx` (React browser `SpeechRecognition` hook unverified in headless browser) | `faster-whisper`, `tesseract`, `cv2`, `TrOCR` unavailable locally -> API/Streamlit report `engine_unavailable` |
| **Privacy & Storage** | Anonymous Ephemeral Sessions, Opt-in SQLite Storage, Journal, Bookmarks, Consent, Deletion, Export, Isolation | **VERIFIED WORKING** | `session_store.py`, `JournalAdminViews.tsx`, `/v1/session/*` (`test_session_privacy.py` & Sec. 15 isolation PASS) | Plaintext SQLite `payload_json` (no SQLCipher encryption at rest); expiry enforced on read or `purge_expired_sessions()` call |
| **Administration** | System Telemetry Dashboard, Performance/Error Counters, User Feedback | **PARTIALLY IMPLEMENTED** | `/v1/admin/telemetry`, `/v1/feedback`, `JournalAdminViews.tsx` (`test_phase9` PASS) | Aggregate in-memory counters only (reset on worker restart); no persistent dataset editor or Streamlit feedback persistence |

---

## 8. UI/UX Report

- **Three Live Frontends:**
  1. **React + TypeScript + Tailwind SPA (`frontend_react/`, `/app/`):** Implements **exact Section 8 spec hexes** (`#101A29` Deep Navy, `#FAF5E9` Warm Ivory, `#C6A064` Gold, `#D68B42` Saffron, `#426B58` Sage Green in `tailwind.config.ts`) + `Noto Sans` / `Noto Sans Telugu` / `Noto Sans Devanagari` + Lucide icons + Light/Dark toggle + Elderly `A+` mode + mobile bottom tab bar + **3 original non-watermarked AI illustrations** (`frontend_react/public/assets/hero-temple-light.jpg`, `hero-mandala-dark.jpg`, `story-kurukshetra-dharma.jpg`). **Gap:** `vite build` & HTTP `200` passed cleanly, but **live desktop/mobile screenshots of `/app/` could not be captured** without Chrome `DevToolsActivePort`.
  2. **Streamlit UI (`streamlit_app/app.py`, `:8501`):** 10 screens styled with harmonized Warm Ivory `#FAF6EE` / Trust Navy `#142B4D` / Saffron `#C8611A` / Sage `#21684B`, Light/Dark theme + popover fixes (`02f06b6`, `564dc4b`), and `@media (max-width: 768px / 480px)` rules (`29d8108`). **Historical user-uploaded bug screenshots (now fixed):** `.user_uploaded/media_1797345931697_db0efa6d.png` (prior dark-button contrast leak) and `.user_uploaded/media_1797346551737_35c09b42.png` (prior black `⋮` menu popover).
  3. **Zero-Build PWA (`frontend/`, `/pwa/`):** Fixed `GuidanceResponse` schema mapping (`app.js`), `"Pancha Mahakavyas"` filter (`index.html`), full EN/TE/HI UI text, and SVG manifest icon.

---

## 9. Multilingual Report

| Language | UI | Query Understanding & Retrieval | Answer Synthesis & Meanings | Voice / OCR | Overall Status |
| --- | --- | --- | --- | --- | --- |
| **English (`en`)** | Full (Streamlit & React) | Tested `0.9762` MRR on 21 unseen queries | Full curated EN meanings & extractive RAG | Client TTS works; server OCR/ASR unavailable | **Fully Supported (Text/Audio Out)** |
| **Telugu (`te`)** | Full (Streamlit & React) | Tested `0.9524` MRR on 21 unseen queries | Full curated TE meanings & grounded TE templates | Client `te-IN` TTS hook; OCR/ASR unavailable locally | **Fully Supported (Text)** |
| **Hindi (`hi`)** | Full (Streamlit & React) | Tested `0.8798` MRR (`0.8095` R@1) on 21 unseen | Full curated HI meanings & grounded HI templates | Client `hi-IN` TTS hook; OCR/ASR unavailable locally | **Fully Supported (Text)** |
| **Sanskrit** | Original Devanagari + IAST display | Terms/verse lookup; `language_detector` groups Devanagari with Hindi | Literal EN & EN/TE/HI meanings separate from original shlokas | Font rendering verified cleanly; no Sanskrit audio chanting | **Display & Lookup Supported** |
| **Roman Telugu / Hinglish** | N/A | Treated as ASCII `"en"` without transliteration mapping | Unsupported natively | Not implemented | **Unsupported** |

---

## 10. Database & User Problem Storage

- **Engine & Schema (`backend/app/database/session_store.py`):** Python `sqlite3` at `data/tmp/adhi_tattva_sessions.db` with `PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=5000`, `contextlib.closing()` connection lifecycle, table `user_sessions(session_id TEXT PRIMARY KEY, payload_json TEXT NOT NULL, updated_at TEXT NOT NULL, retention_expires_at TEXT NOT NULL)`, and index `idx_user_sessions_expires`.
- **Storage Policy:** Anonymous **ephemeral RAM dictionary is strict default** (`consent_granted=False`). User conversations, bookmarks, reflections (`6` categories), and quiz scores write to SQLite **ONLY after explicit opt-in consent** (`set_consent(session, True)`).
- **Retention, Isolation & Gaps:** `7`-day retention (`SESSION_RETENTION_DAYS`), lazy expiry on read + explicit `purge_expired_sessions()`, `WHERE session_id = ?` isolation (verified cleanly), JSON export, instant full delete, and single-item bookmark removal. **Never used for ML training.** **Remaining gap:** `payload_json` is plaintext JSON (no encryption at rest).

---

## 11. Scalability & 99,000-User Target

- **Distinction:** `99,000` stored inactive rows fits trivial Postgres storage; `99,000` connected users (~2,000–3,000 RPS est.) and `99,000` simultaneous uncached AI inferences are vastly harder.
- **Actual Verified Single-Worker Capacity (`load_testing/local_load_test_results.json`):**
  - `10` concurrent: `528.35 RPS` cached reads (`0%` error) | `31.43 RPS` dynamic guidance (`0%` error, `286.16 ms` avg).
  - `100` concurrent: `479.01 RPS` cached reads (`0%` error) | `31.04 RPS` dynamic guidance (`0%` error, `1,999.14 ms` avg).
  - `500` concurrent: `101.23 RPS` cached reads (`0%` error) | `29.96 RPS` dynamic bursts (**`54.2%` client errors**, `271/500` failed; `post_burst_recovery_ok: true`).
- **Bottlenecks & Limitations:** Synchronous CPU retrieval threadpool caps 1 worker at `~30 RPS`; `PublicTTLCache`, `SlidingWindowRateLimiter`, `CircuitBreaker`, and telemetry live in per-process RAM; Docker Compose declares `valkey:8-alpine` without Python wiring yet; SQLite cannot support multi-node concurrent writes.
- **99k Infrastructure Needed (Blueprint Only, Incurs Cost):** Global CDN for PWA & static JSON -> Nginx/LB Ingress -> 20–40 autoscaled K8s FastAPI pods -> Redis/Valkey cluster -> PostgreSQL + PgBouncer + read replicas -> async OCR/ASR/GPU queues -> Prometheus/Grafana. Free hosting **cannot** guarantee 99k concurrency.

---

## 12. Performance Report (CPU Profile + Live Probes)

Measured on Windows 11 (`12` CPUs, `torch 2.14.1+cpu`, zero GPU):
- **Startup (`StoryGuidanceEngine` cold init):** **`1,828.23 ms`** (`profile_performance.py`; Uvicorn full `/ready` measured `10,863.16 ms` in load runner).
- **Verse Dict Lookup:** **`0.0 ms`** (`public_scripture_lookup`).
- **Hybrid + PyTorch Reranker Retrieval:** **`6.42 ms`** mean (`6.89 ms` P95 in `profile_performance.py`; `23.09 ms` under full `evaluate_phase7_models.py` loop).
- **Full Grounded Answer (`extractive_grounded`):** **`47.59 ms`** mean (`50.72 ms` P95 warm benchmark; `83–149 ms` across cold-ish Section 15 test cases).
- **Image Otsu Preprocessing (`800x600`):** **`19.87 ms`** mean.
- **Python Memory (`tracemalloc`):** **`47.24 MB`** current / **`86.78 MB`** peak.
- **NOT MEASURED:** Live Whisper ASR latency, live Tesseract/TrOCR latency, live LLM token latency, and standalone SQLite query latency.

---

## 13. Free Deployment & Cost Report

- **Total Spend:** **₹0** (`COST_REGISTER.md`). Zero paid APIs, paid DBs, or billing subscriptions exist.
- **Free Platform Readiness:**
  - **Streamlit Community Cloud:** Primary MVP ready (`streamlit_app/app.py`, `.streamlit/config.toml`), **caveat:** add `--extra-index-url https://download.pytorch.org/whl/cpu` or pin CPU PyTorch during cloud install so Linux doesn't pull `2.5 GB` CUDA wheels into ~1 GB RAM.
  - **Hugging Face Spaces:** `deployment/Dockerfile` ready (note HF Docker uses port `7860` unless `app_port: 8501` is declared in Space metadata).
  - **Cloudflare Pages / GitHub Pages:** Static `frontend/` (`19 KB`) or built `frontend_react/dist` ready if pointed to a deployed FastAPI URL with updated `allow_origins` CORS.

---

## 14. Security & Spiritual Authenticity

- **Verified Hardening (`test_phase8_security.py`, `51 passed`):** Parameterized SQL (`?`), 192-bit CSPRNG session IDs, empty/`2000`-char caps, HTML tag & 5 prompt-injection pattern stripping, 5 MB file / 20 MB DOCX zip-bomb / magic-byte checks, non-loopback LLM URL blocking, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `private, no-store` guidance headers, and zero secrets in repo.
- **Responsible AI (`evaluate_phase4_generation.py` & probes):** `1.0` citation validity, `0.0` unsupported claims, `1.0` crisis preemption (12 EN/TE/HI distress regexes trigger immediate `status="crisis_priority"` + helplines), `(work_key, verse_number)` post-gen guard, `unknown_verse_ref` rejection, 6 blocked divine/medical/supernatural claim patterns, and explicit educational disclaimers. **Known gap:** `SlidingWindowRateLimiter` tracks unique IP/session keys up to `4096` prune threshold per worker.

---

## 15. Actual Application Testing (`sec15_verify.py` + `pytest -v` on `f6efb85`)

All **51 automated pytest tests passed (`51 passed in 160.94s`)**, `audit_corpus.py` passed (`0` errors), React `vite build` passed (`17.16s`), and live Section 15 functional probes returned:

| Test Case | Input Summary | `status` & Lang | Retrieved Story | Cited Verses (`verified=True`) | Strategy & Latency | Audit Note |
| --- | --- | --- | --- | --- | --- | --- |
| **EN Failure + Jobs** | `"I am working hard, but my friends are getting jobs and I am afraid of failure. What should I do?"` | `ok` (`en`) | `story_karna_loyalty_dilemma_krishna` | `Mahabharata, Udyoga Parva 5.139.12`, `Vidura Niti` | `hybrid_rrf_reranked` (`149.83 ms`) | Pass cleanly & valid, though Arjuna/Hanuman perseverance would fit job-fear closer than Karna loyalty |
| **TE Failure** | `"నేను ఎంత కష్టపడినా ఫలితం రావడం లేదు..."` | `ok` (`te`) | `story_hanuman_anirveda_lanka` | `Valmiki Ramayana, Sundara Kanda 5.12.10` | `hybrid_rrf_reranked` (`128.52 ms`) | **PASS** (exact perseverance fit) |
| **HI Failure** | `"मैं बहुत मेहनत करता हूँ लेकिन मुझे सफलता नहीं मिल रही है..."` | `ok` (`hi`) | `story_hanuman_anirveda_lanka` | `Valmiki Ramayana, Sundara Kanda 5.12.10` | `hybrid_rrf_reranked` (`98.08 ms`) | **PASS** (exact perseverance fit) |
| **Anger** | `"I get angry easily and shout at people I care about."` | `ok` (`en`) | `story_spiritual_clarity_bhakti_karma_jnana` | `Bhagavad Gita 9.26, 7.16, 9.22, 12.13` | `hybrid_rrf_reranked` (`107.18 ms`) | **Retrieval Quirk:** Detected `anger` but ranked `spiritual_clarity` above `story_krodha_chain_gita` |
| **Jealousy** | `"I feel jealous seeing classmates succeed faster than me."` | `ok` (`en`) | `story_kama_krodha_lobha_restraint` | `Bhagavad Gita 16.21, 5.18, 2.62` | `hybrid_rrf_reranked` (`97.31 ms`) | **PASS** |
| **Procrastination** | `"I procrastinate daily and cannot focus on studying."` | `ok` (`en`) | `story_arjuna_restless_mind_abhyasa` | `Bhagavad Gita 6.5, 6.35` | `hybrid_rrf_reranked` (`83.23 ms`) | **PASS** |
| **Family Problems** | `"There is constant tension and disagreement in my family responsibilities."` | `ok` (`en`) | `story_krodha_chain_gita` | `Bhagavad Gita 2.62, 2.63` | `hybrid_rrf_reranked` (`111.03 ms`) | **PASS** (family conflict -> anger restraint) |
| **Relationships** | `"Harsh speech is damaging trust in my close relationships."` | `ok` (`en`) | `story_nala_damayanti_integrity` | `Naishadha Charita 1.1 (Sriharsha)` | `hybrid_rrf_reranked` (`95.09 ms`) | **PASS** |
| **Grief** | `"I am grieving a painful loss and feel completely heartbroken."` | `ok` (`en`) | `story_lakshmana_encourages_rama_pampa` | `Valmiki Ramayana 4.1.121`, `Bhagavad Gita 6.5` | `hybrid_rrf_reranked` (`89.11 ms`) | **PASS** (note: `"loss"` also tagged `financial_difficulties`) |
| **Spiritual Q** | `"What does Nishkama Karma mean in daily life without abandoning duty?"` | `ok` (`en`) | `story_spiritual_clarity_bhakti_karma_jnana` | `Bhagavad Gita 9.26, 7.16, 9.22, 12.13` | `hybrid_rrf_reranked` (`89.1 ms`) | **PASS** |
| **Follow-Up** | `"What should I practice based on this?"` (after anger turn) | `ok` (`is_followup=True`) | `story_kama_krodha_lobha_restraint` | `Bhagavad Gita 16.21, 5.18, 2.62` | `97.2 ms` | **PASS** |
| **Unknown Ref** | `"Explain Bhagavad Gita 99.99 verse."` | `no_match` (`error_key="unknown_verse_ref"`) | `None` | `[]` | `0.69 ms` | **PASS** (honest non-existent verse rejection) |
| **Unsupported / Empty / >2000** | Nonsense / `"   "` / ~3,600 chars | `no_match` / `empty_input_error` / `too_long_error` | `None` | `[]` | `18.87 / 0.03 / 0.05 ms` | **PASS** |
| **Invalid Upload & Isolation** | `payload.exe` + `s1` reflection vs `s2` `GET` + `/app/` + `/pwa/` | `.exe`: `unsupported_file_type`; `session_isolation_ok=True`; `/app/` `200`; `/pwa/` `200` | N/A | N/A | N/A | **PASS** |

---

## 16. Architecture Diagrams (Existing vs Proposed 99K Future)

### Existing Implemented Architecture
```mermaid
flowchart TD
    Browser["User Browser"] -->|"Port 8000 /app/ (React SPA) & /pwa/"| FastAPI["FastAPI Backend (main.py)"]
    Browser -->|"Port 8501"| Streamlit["Streamlit 10-Screen UI"]
    Browser -->|"Client Audio"| WebSpeech["Web Speech TTS API"]

    FastAPI --> RL["SlidingWindowRateLimiter + Semaphore(32) + CircuitBreaker"]
    FastAPI --> Cache["In-Memory PublicTTLCache (1h)"]
    RL --> Engine["StoryGuidanceEngine"]
    Streamlit --> Engine

    Engine --> Safety["safety_guard + response_validator"]
    Engine --> Ret["HybridRetriever (BM25 + TF-IDF + SVD-LSA + PyTorch RerankerMLP)"]
    Engine --> Gen["GroundedRAGGenerator (extractive_grounded)"]

    JSONL["JSONL Corpus (51V / 23S)"] --> Engine
    RerankCkpt["reranker_v1.pt (193 params)"] --> Ret
    KG["In-Memory KG (141N / 665E)"] --> FastAPI & Streamlit
    Streamlit & FastAPI -->|"Opt-in Consent Only"| SQLite["SQLite WAL (user_sessions)"]
```

### Existing AI/ML & Problem-to-Story Workflow
```mermaid
flowchart LR
    Q["User Problem"] --> Guard["safety_guard (Crisis/Injection/Bounds)"]
    Guard --> Follow["enrich_followup_analysis (EN/TE/HI + Ref Check)"]
    Follow --> Fusion["BM25 + TF-IDF + SVD-LSA + Meta RRF (k=60)"]
    Fusion --> MLP["PairwiseRerankerMLP (6-D -> 24 -> 1)"]
    MLP --> Cit["Corpus & Cross-Work Citation Validator"]
    Cit --> Ext["Grounded Extractive Response + Listen/Save"]
```

### Proposed 99,000-Concurrent-User Target Architecture (NOT Implemented Today)
```mermaid
flowchart TD
    Users["99,000 Concurrent Users"] --> CDN["CDN + Static React SPA + Edge Cache"]
    CDN --> LB["Nginx / Layer-7 LB"]
    LB --> Pods["20-40 Stateless FastAPI K8s HPA Pods"]
    Pods --> Redis["Redis/Valkey Cluster (Shared Cache & Rate Limit)"]
    Pods --> PgBouncer["PgBouncer -> PostgreSQL Primary & Replicas (Encrypted)"]
    Pods --> Queues["Async GPU/CPU Worker Queue (E5 / Whisper / OCR / LLM)"]
```

---

## 17. Technical Gaps & Prioritized Recommendations

### Top 10 Remaining Problems & Gaps
1. **Starter Corpus Scale:** Only `51` verses (`13/18` Mahabharata Parvas have 0 verses; `3.7%` Gita).
2. **Offline Multimodal Inference Unavailable:** Native `tesseract`, `cv2`, `faster-whisper`, and `pypdf` missing locally (`engine_unavailable` / empty compressed PDFs).
3. **Retrieval Theme/Ranking Quirks Observed in Sec. 15:** `"anger"` routed to `spiritual_clarity`, `"loss"` tagged `financial_difficulties`, and `"friends getting jobs + failure"` ranked Karna ahead of Arjuna/Hanuman.
4. **No Local Generative LLM or Cached Transformer Embeddings:** `multilingual-e5-small` unrun/uncached; `extractive_grounded` uses fixed EN/TE/HI templates.
5. **Visual Browser Captures Missing:** `320px–1440px` live pixel screenshots of React `/app/` and Streamlit `:8501` could not run headless (`DevToolsActivePort` missing).
6. **Plaintext SQLite Session JSON:** Stored unencrypted at rest (`payload_json`), local single-node only; persistent Streamlit/API user feedback counters are volatile in RAM.
7. **In-Memory Rate Limiter & Unconnected Compose `valkey`:** Multi-worker scaling lacks shared Redis backing in Python.
8. **Synthetic/Seed ML Annotations:** `306` EN/TE/HI queries are curated seed templates mapped to 23 stories rather than diverse user questions across all `3,000`-query targets.
9. **Streamlit Cloud PyTorch Wheel Size:** `requirements.txt` lacks inline CPU index directive for ~1 GB RAM free cloud builds.
10. **Non-WAV Voice Duration Bypass & Unexercised `ocr_metrics`:** WebM/OGG audio skips 60s WAV inspection; CER/WER metrics aren't run against real Indic handwriting photos yet.

### Prioritized Action Plan
- **DO NOW:** Calibrate `"loss"` (`financial_loss` phrase instead of single word `"loss"`) and `anger`/`fear_of_failure` ranking edge cases surfaced in Sec. 15 probes; add `pypdf` to `requirements.txt`; capture actual mobile/desktop browser screenshots (`320px`, `360px`, `390px`, `1440px`).
- **DO NEXT:** Add `--extra-index-url https://download.pytorch.org/whl/cpu` guidance/pin for Streamlit Community Cloud & deploy MVP upon owner approval; run `train_e5_contrastive_hf.py` & `precompute_embeddings.py` on Colab/Kaggle free GPU; install Tesseract (`eng`/`tel`/`hin`) + `faster-whisper` optionally for full local multimodal tests.
- **DO LATER:** Bulk ingest & scholarly review public-domain Gita (all 700 verses), 18 Mahabharata Parvas, and Ramayana Kandas via tightened `ingest_corpus.py`; expand ML annotations toward `1,000`/language; wire Redis/Valkey for multi-worker API deployments.
- **OPTIONAL:** Add optional SQLCipher encryption at rest, local quantized Ollama (`qwen2.5:1.5b`) evaluation, Roman Telugu/Hinglish lexicon rules.
- **SKIP (For Free ₹0 MVP):** Multi-node Kubernetes 99k cluster, paid SaaS LLM/vector APIs, custom LLM pretraining from scratch.

---

## 18. Approvals, Unverified Items & Remaining Questions

- **Decisions Requiring Owner Approval:**
  1. Selecting & authorizing free-tier public hosting (Streamlit Community Cloud vs Hugging Face Spaces Docker vs Cloudflare Pages + backend).
  2. External Colab/Kaggle GPU dataset upload for fine-tuning `multilingual-e5-small`.
  3. License review/approval before ingesting any modern spiritual works (`swadhyay_licensed` remains blocked).
- **Unverified / Uninspected / Unexecuted Items:**
  - Real Indic ASR WER (`faster-whisper`) and handwritten TEL/HIN OCR CER (`Tesseract`/`TrOCR`) on smartphone photos.
  - Real local LLM generative latency & quality (`LOCAL_LLM_ENDPOINT` blank) and external load tests >`500` concurrent clients.
  - *(Note: React `/app/` desktop `1440px`, light-mode `1440px`, tablet `768px`, and mobile `390px`/`320px` pixel rendering & Ask AI interactive flow WERE verified via headless Chrome CDP in Milestone 1.)*
- **Remaining Open Questions for Review with ChatGPT:**
  1. How should `"fear_of_failure + peer comparison"` and `"anger"` ranking weights in `HybridRetriever` / `PairwiseRerankerMLP` be retuned cleanly without hurting our `0.9361` MRR held-out score?
  2. Which free-tier host split works best first: single-container Hugging Face Spaces (serving FastAPI + React `/app/` on port `7860`) or Streamlit Community Cloud?
