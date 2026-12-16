---
title: ARM SWADHYAYA AI
emoji: 🕉️
colorFrom: indigo
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

# ARM SWADHYAYA AI (`स्वाध्याय` · `స్వాధ్యాయం`)

**Ancient Wisdom. Modern Intelligence.**  
*Discover Yourself Through Ancient Wisdom.*  
`Knowledge · Dharma · Self-Discovery · Seva`

[![Live Web App](https://img.shields.io/badge/Live%20Web%20App-Render%20(Free)-426B58?style=for-the-badge)](https://arm-swadhyaya-ai-wisdom-platform.onrender.com/app/)
[![FastAPI + React](https://img.shields.io/badge/Stack-React%20%2B%20FastAPI%20%2B%20PyTorch-101A29?style=for-the-badge)](#complete-technology-stack)
[![Total Spend](https://img.shields.io/badge/Actual%20Spend-%E2%82%B90-C6A064?style=for-the-badge)](COST_REGISTER.md)
[![Automated Tests](https://img.shields.io/badge/Pytest-79%20Passed-D68B42?style=for-the-badge)](#verification--testing)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

> **🚀 Live Application:** **[https://arm-swadhyaya-ai-wisdom-platform.onrender.com/app/](https://arm-swadhyaya-ai-wisdom-platform.onrender.com/app/)**  
> *(Note: Hosted on Render's ₹0 Free Tier — if the server has been idle for 15+ minutes, the very first load takes ~50 seconds to wake up, then responds normally.)*

---

## Table of Contents
1. [What Is ARM SWADHYAYA AI? (For Everyone)](#1-what-is-arm-swadhyaya-ai-for-everyone)
2. [How the User Experience Works](#2-how-the-user-experience-works)
3. [For Recruiters & Technical Reviewers — Engineering Highlights](#3-for-recruiters--technical-reviewers--engineering-highlights)
4. [System Architecture](#4-system-architecture)
5. [AI/ML Retrieval & Grounded Generation Pipeline](#5-aiml-retrieval--grounded-generation-pipeline)
6. [Verified Scripture & Story Knowledge Base (Honest Coverage)](#6-verified-scripture--story-knowledge-base-honest-coverage)
7. [Multilingual, Multimodal & Accessibility Capabilities](#7-multilingual-multimodal--accessibility-capabilities)
8. [Security, Privacy & Responsible AI Safeguards](#8-security-privacy--responsible-ai-safeguards)
9. [Performance, Concurrency & Scalability Blueprint](#9-performance-concurrency--scalability-blueprint)
10. [Complete Technology Stack](#10-complete-technology-stack)
11. [Repository Structure](#11-repository-structure)
12. [Run Locally (1-Click Windows & Developer Setup)](#12-run-locally-1-click-windows--developer-setup)
13. [Free Deployment Architecture (₹0)](#13-free-deployment-architecture-0)
14. [Full Documentation, Audit & Evaluation Index](#14-full-documentation-audit--evaluation-index)
15. [License](#15-license)

---

## 1. What Is ARM SWADHYAYA AI? (For Everyone)

**ARM SWADHYAYA AI** (internally evolved from the `ADHI TATTVA` architecture) is an open-source, multilingual, privacy-first web application that connects everyday human challenges with **verified stories and verses from classical Indian scriptures and literature**.

Unlike ordinary chatbots that invent quotes or give generic advice from external paid APIs:
- **Every shloka and source reference comes strictly from a curated, verified database** — never hallucinated.
- **No account or sign-up is required.** Your conversations stay in temporary browser/server memory by default unless *you* explicitly turn on local saving.
- Designed for **students, working professionals, parents, and elders**, supporting **English**, **Telugu (`తెలుగు`)**, **Hindi (`हिन्दी`)**, plus phonetic **Roman Telugu** and **Hinglish** inputs, with **Dark (`Deep Navy #101A29`)** and **Light (`Warm Ivory #FAF5E9`)** themes and an optional **Large Text** accessibility toggle.

> **Educational & Reflective Companion Notice:** ARM SWADHYAYA AI is an educational and self-reflection tool. It never claims to be God or a divine authority, and it is **not** a substitute for qualified medical, psychological, financial, or legal professionals. If a message indicates severe distress or self-harm, it prioritizes verified crisis helplines (such as India's Tele-MANAS `14416` / `1800-891-4416`, Kiran `1800-599-0019`, and `988` in US/Canada) over story matching.

---

## 2. How the User Experience Works

```
Tell your problem (Text / Doc / Voice)
   │
   ▼
Understand situation & detect language / themes (English · తెలుగు · हिन्दी)
   │
   ▼
Retrieve an authentic episode + verified Sanskrit verse (Bhagavad Gita · Ramayana · Mahabharata · 5 Mahakavyas)
   │
   ▼
Receive: Compassionate Explanation + Story + Sanskrit + Transliteration + Practical Actions + Reflection Question
   │
   ▼
Listen via Audio Narration · Explore Knowledge Graph · Save to Private Journal (optional)
```

### Everything You Can Do Inside the App
| Feature | What It Does |
| --- | --- |
| **Home & Ask AI** | ChatGPT-style conversational interface with multi-turn follow-up context, `AbortController` Stop button, Regenerate, Copy/Export Markdown (privacy-safe — excludes private question text), and quality feedback. |
| **Explore Life's Questions** | Quick-start cards (*Career & Success*, *Peace of Mind*, *Love & Relationships*, *Discipline & Growth*, *Dharma & Purpose*, *Fear & Uncertainty*) plus theme-based story matching. |
| **Daily Wisdom** | Daily rotated verified Sanskrit shloka, IAST transliteration, EN/TE/HI meaning, matched story, audio listen button, bookmarking, and shareable wisdom card. |
| **Scripture Library** | Browse collections with transparent dataset completeness percentages (e.g., *Bhagavad Gita 32/700 = 4.6%*), chapter filters, source provenance, and open licenses. |
| **Story & Knowledge Graph Explorer** | Filter curated stories by work, theme, or character, and explore interactive character–theme–verse–story entity graphs (`155` nodes, `775` edges). |
| **Character Explorer** | Structured dossiers for **Krishna, Rama, Sita, Hanuman, Lakshmana, Arjuna, Bhishma, Vidura, Karna, Draupadi, Nala, Damayanti**, and more — showing conflicts, decisions, and consequences strictly from textual records. |
| **Research Mode (Cross-Scripture)** | Compare how *Bhagavad Gita*, *Valmiki Ramayana*, *Mahabharata*, and the *Pancha Mahakavyas* address a shared life theme side by side (`/v1/research/cross-scripture`). |
| **Learning & Quizzes** | Interactive flip flashcards (*All*, *Beginner*, *Philosophical* tracks) and verified multilingual comprehension quizzes with instant explanations. |
| **Personal Journal & Saved Wisdom** | Categorized private reflections (*Gratitude*, *Daily Responsibilities*, *Emotional Reflection*, *Nishkama Karma*, *Letting Go of Attachments*, *Next Intentions*), bookmarks, JSON export, and one-click permanent deletion. |
| **Audio & Documents** | Client-side Web Speech narration (`AudioPlayerBar` with play/pause/resume/stop/speed/voice selection) and pure-Python `.txt` / `.docx` / `.pdf` extraction + image rotation & Otsu thresholding preview. |

---

## 3. For Recruiters & Technical Reviewers — Engineering Highlights

Why this repository demonstrates production-minded AI/ML + Full-Stack engineering rather than a generic LLM wrapper:

- **Zero Paid APIs (`₹0` Actual Spend):** Built and deployed cleanly on free/open-source infrastructure ([COST_REGISTER.md](COST_REGISTER.md)) — no OpenAI/Gemini API wrapper dependency.
- **Custom Trained PyTorch Reranker (`PairwiseRerankerMLP-v2`):** Trained and evaluated on a strictly **leakage-free paraphrase-grouped dataset** (`378` reviewed EN/TE/HI queries split `225 / 72 / 81` by `paraphrase_group_id`), achieving **`0.9403 MRR`**, **`0.8889 Recall@1`**, **`0.9877 Recall@3`**, and **`11.62 ms`** average retrieval latency on 81 unseen test queries ([MODEL_CARD.md](MODEL_CARD.md)).
- **Documented Negative ML Result:** Empirically evaluated a from-scratch contrastive dual-encoder projection (`DualMetricProjectionNet-InfoNCE-v1`, `0.3346 MRR`), diagnosed why sparse-to-dense scratch projections fail to generalize on unseen Indic paraphrases, disabled it in production, and prepared a Colab GPU fine-tuning notebook ([ARM_SWADHYAYA_Colab_FineTune_E5.ipynb](ml/training/ARM_SWADHYAYA_Colab_FineTune_E5.ipynb)) for `intfloat/multilingual-e5-small`.
- **Zero-Hallucination Grounded Synthesis:** Canonical verses are injected verbatim from `VerifiedCorpus` and verified post-generation (**`1.0` citation validity**, **`0.0` unsupported claims** in `evaluate_phase4_generation.py`).
- **Full-Stack Unified Single-Origin Architecture:** React + TypeScript + Tailwind SPA (`frontend_react/`) compiled into split vendor chunks and served directly by FastAPI (`run_api.py` at `/app/`), eliminating split-host CORS friction, backed by an embedded encrypted SQLite WAL session store.
- **Hardened Security, Concurrency & Observability:** Fernet (`ENC1:` AES-128-CBC + HMAC-SHA256) encryption at rest for consented SQLite sessions, strict input/upload size caps (`413`), prompt-injection line stripping on uploaded documents, sliding-window rate limiting, thread-safe `CircuitBreaker`, `asyncio.Semaphore(12)` backpressure, local concurrency benchmarking (`100` concurrent requests at `0.0%` error), and **79 passing automated pytest checks**.

---

## 4. System Architecture

Frontend, backend API, AI retrieval pipeline, and embedded storage run **together inside one stateless container** (`run_api.py`):

```mermaid
flowchart TB
    Browser["User Browser / Mobile PWA\nReact + TypeScript + Tailwind SPA (/app/)\nor Decoupled PWA (/pwa/) / Streamlit Backup"]
    API["FastAPI Backend (run_api.py · Port 8000 / Render $PORT)\nSecurity Headers & HF/Render CSP · Rate Limiter · Circuit Breaker · Public TTL Cache"]

    subgraph AI["Problem-to-Story AI Engine"]
        Pre["Language Detection + Roman Indic Hint Expansion\nCrisis Priority & Intent Classifier"]
        Ret["Hybrid Retriever\nOkapi BM25 + TF-IDF char_wb + SVD-LSA (RRF k=60)"]
        Rank["PyTorch PairwiseRerankerMLP-v2\n(reranker_v2.pt · 193 params · 0.09*sigmoid fusion)"]
        Gen["Grounded RAG / Extractive Synthesis\nPost-Gen Citation & Safety Validator"]
    end

    subgraph Data["Verified Data & Privacy-First Storage"]
        Corpus["Versioned JSONL Corpus (data/)\n60 Verses · 27 Stories · 378 Annotations · Open Licenses"]
        KG["In-Memory Knowledge Graph\n155 Nodes · 775 Verified Edges"]
        DB["RAM-Only Default Ephemeral Sessions\nor Opt-In SQLite WAL + Fernet ENC1: Encryption"]
    end

    Browser <-->|"Same-Origin JSON (/v1/*)"| API
    API --> Pre --> Ret --> Rank --> Gen
    Ret <--> Corpus
    API <--> KG
    API <--> DB
```

---

## 5. AI/ML Retrieval & Grounded Generation Pipeline

| Stage | Implementation | Source File |
| --- | --- | --- |
| **1. Safety & Input Guardrails** | Rejects empty/oversized inputs (>2,000 chars); routes distress/self-harm keywords in EN/TE/HI directly to emergency crisis helplines. | [`backend/app/stories/story_engine.py`](backend/app/stories/story_engine.py) |
| **2. Language & Roman-Indic Normalization** | Detects English, Telugu (`తెలుగు`), Hindi (`हिन्दी`), plus phonetic Roman Telugu & Hinglish phrases via `expand_roman_indic_hints`. | [`backend/app/nlp/language_detector.py`](backend/app/nlp/language_detector.py), [`backend/app/nlp/query_understanding.py`](backend/app/nlp/query_understanding.py) |
| **3. Multi-Signal Hybrid Retrieval** | Fuses **Okapi BM25** (`k1=1.5, b=0.75` + Indic 4-char subwords), **TF-IDF** (`char_wb` 3–5), **64D `TruncatedSVD` LSA** (or cached `multilingual-e5-small`), and theme/character signals via Reciprocal Rank Fusion (`k=60`). | [`backend/app/retrieval/hybrid_retriever.py`](backend/app/retrieval/hybrid_retriever.py), [`backend/app/retrieval/dense_retriever.py`](backend/app/retrieval/dense_retriever.py) |
| **4. Learned PyTorch Reranking** | **2-layer MLP (`6 -> 24 -> 1`, 193 params)** trained with `MarginRankingLoss(margin=0.25)` over 6 normalized features across 798 `(positive, hard_negative)` pairs. | [`backend/app/retrieval/reranker.py`](backend/app/retrieval/reranker.py), [`ml/training/train_reranker_v2.py`](ml/training/train_reranker_v2.py) |
| **5. Grounded Answer & Citation Verification** | Deterministic extractive grounded synthesis (with optional local Ollama RAG hook) validated against `VerifiedCorpus` so unverified references cannot pass through. | [`backend/app/generation/rag_generator.py`](backend/app/generation/rag_generator.py), [`backend/app/validation/response_validator.py`](backend/app/validation/response_validator.py) |

### Verified Held-Out Retrieval Evaluation (81 Unseen Queries across 27 Stories)
Source: [`ml/experiments/milestone5_benchmark_report.json`](ml/experiments/milestone5_benchmark_report.json) / [`MODEL_CARD.md`](MODEL_CARD.md) (strict `paraphrase_group_id` split: `225` Train / `72` Val / `81` Test, zero paraphrase leakage):

| Pipeline Stage | Recall@1 | Recall@3 | MRR | nDCG@3 | EN MRR | TE MRR | HI MRR | Avg Latency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `bm25` (Indic subwords) | 0.9012 | 0.9630 | 0.9367 | 0.9386 | 1.0000 | 0.9352 | 0.8750 | 10.82 ms |
| `tfidf` (`char_wb` 3–5) | 0.8889 | 0.9877 | 0.9332 | 0.9464 | 0.9815 | 0.9383 | 0.8799 | 11.29 ms |
| `dense_svd_lsa` (64D) | 0.8889 | 0.9877 | 0.9312 | 0.9447 | 0.9815 | 0.9321 | 0.8799 | 10.84 ms |
| `hybrid_rrf` (unreranked) | 0.8642 | 0.9753 | 0.9225 | 0.9327 | 0.9167 | 0.9444 | 0.9065 | 11.17 ms |
| **`reranker_v2` (Active Runtime)** | **0.8889** | **0.9877** | **0.9403** | **0.9512** | **0.9630** | **0.9630** | **0.8951** | **11.62 ms** |

*(Grounded generation quality check in [`evaluation/phase4_generation_results.json`](evaluation/phase4_generation_results.json): `citation_validity_rate = 1.0`, `unsupported_claim_rate = 0.0`, `crisis_safety_pass_rate = 1.0` across EN/TE/HI.)*

---

## 6. Verified Scripture & Story Knowledge Base (Honest Coverage)

We prioritize **verified provenance and honest completeness reporting** over unreviewed bulk scraping ([DATASET_CARD.md](DATASET_CARD.md), [`data/sources.json`](data/sources.json)):

| Collection | Verified Count | Scope & Coverage Notes | File |
| --- | ---: | --- | --- |
| **Bhagavad Gita** | **32 verses** | Covers **all 18 chapters** (`32 / 700 = 4.6%` partial curated corpus); chapter catalog included. | `data/bhagavad_gita/gita_sample.jsonl` |
| **Valmiki Ramayana** | **8 verses** | Covers **all 7 Kandas** with Baroda Critical Edition vs. Vulgate notes. | `data/ramayana/ramayana_sample.jsonl` |
| **Mahabharata** | **12 verses** | Adi, Vana, Udyoga, Shanti, Anushasana & Svargarohana Parvas (auto Gita de-duplication enforced). | `data/mahabharata/mahabharata_sample.jsonl` |
| **Sanskrit Pancha Mahakavyas** | **8 verses** | Covers all 5 classics (*Raghuvamsha, Kumarasambhava, Kiratarjuniya, Shishupala Vadha, Naishadha Charita*). | `data/pancha_mahakavyas/mahakavyas_sample.jsonl` |
| **Authentic Stories** | **27 episodes** | Multi-work stories mapped across EN/TE/HI, 12+ characters, conflicts, decisions & consequences. | `data/stories/stories_sample.jsonl` |
| **Knowledge Graph** | **155 nodes / 775 edges** | Connects Scriptures, Stories, Verses, Characters, Themes, and Philosophical Concepts. | `backend/app/personalization/knowledge_graph.py` |
| **Reviewed Annotations** | **378 v2 + 306 v1 queries** | Balanced EN (`126`) / TE (`126`) / HI (`126`) across 42 paraphrase groups + hard negatives. | `data/annotations/retrieval_annotations_v2.jsonl` |

Structural ingestion and license-validation tooling ([`ml/preprocessing/corpus_ingestor.py`](ml/preprocessing/corpus_ingestor.py), [`scripts/ingest_corpus.py`](scripts/ingest_corpus.py)) is built and tested to ingest bulk open-license TEI-XML/JSONL collections cleanly as `unverified_draft` records until human review.

---

## 7. Multilingual, Multimodal & Accessibility Capabilities

| Capability | Current Verified Status | Implementation Notes |
| --- | --- | --- |
| **Languages** | **Working** | Full UI, curated stories, verse meanings, quizzes, and retrieval across **English, Telugu (`తెలుగు`), Hindi (`हिन्दी`)**, plus Roman Telugu & Hinglish hint normalization. Original Sanskrit shown in Devanagari + IAST transliteration. |
| **Text-to-Speech (`Listen`)** | **Working (Client-Side)** | Browser Web Speech API (`AudioPlayerBar`) with Listen Full Answer / Story / Meaning, play/pause/resume/stop, speed slider, and voice selector (`audio_tts.py`). |
| **Document Upload** | **Working** | In-memory extraction for `.txt`, `.docx`, `.pdf` (`pypdf`), and `.webp`/`.png`/`.jpg` with `5 MB` cap and prompt-injection line filtering (`document_processor.py`). |
| **Image Preprocessing & Handwritten OCR** | **Preprocessing Working · Native OCR Optional** | Client/server image rotation + grayscale + Otsu binarization work (`handwriting_ocr.py`). Native Tesseract (`tesseract`) & TrOCR/Whisper binaries are not installed in the slim ₹0 container, so image OCR reports `OCR offline` and falls back to manual transcription rather than guessing text. |
| **Voice Input** | **Browser STT + Size Guards** | `MediaRecorder` + Web Speech browser recognition in React UI with editable transcript confirmation before submission; server-side `faster-whisper` (`10 MB` / `60s` limit) is optional offline. |
| **Accessibility** | **Verified Responsive** | `Light` (`#FAF5E9`) & `Dark` (`#101A29`) modes, `Large Text` mode, keyboard `Enter`/submit & `Shift+Enter`/newline, mobile bottom bar (`320px`, `390px`, `768px`, `1440px` verified at 0px horizontal overflow). |

---

## 8. Security, Privacy & Responsible AI Safeguards

- **Zero Mandatory Persistence:** New sessions default to ephemeral RAM only (`0` bytes written to disk).
- **Encryption at Rest:** Opted-in SQLite WAL sessions encrypt JSON payloads with **Fernet (`ENC1:` AES-128-CBC + HMAC-SHA256)** via `ADHI_SESSION_KEY` or ephemeral key ([`backend/app/security/encryption.py`](backend/app/security/encryption.py), [`PRIVACY_POLICY.md`](PRIVACY_POLICY.md)).
- **User Isolation & Control:** Strict `X-Session-Token` regex validation, individual journal note deletion, full JSON data export, and permanent `DELETE /v1/session/{id}` erasure.
- **Upload & Injection Defense:** Base64 decoded size limits (`413` over `5 MB` documents/images and `10 MB` audio), sanitized document extraction stripping instruction-override patterns, strict CORS allowlists, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `Permissions-Policy`.
- **Service Protection:** Per-session `SlidingWindowRateLimiter` (`60 req/min`), IP flood protection (`1500 req/min`), `CircuitBreaker` (`failure_threshold=3`), and `asyncio.Semaphore(12)` inference concurrency limit.

---

## 9. Performance, Concurrency & Scalability Blueprint

Measured locally on single-worker CPU ([`docs/SCALABILITY_ARCHITECTURE_99K.md`](docs/SCALABILITY_ARCHITECTURE_99K.md), [`docs/PERFORMANCE_REPORT.md`](docs/PERFORMANCE_REPORT.md)):

| Benchmark Metric | Measured Value | Notes |
| --- | ---: | --- |
| **Peak Process Memory (`tracemalloc` / benchmark)** | `193.67 MB` / `242.86 MB` peak | Fits comfortably inside Render's `512 MB` free tier & Hugging Face/cloud limits. |
| **Public Cached Reads (`100` concurrent)** | **`770.23 RPS`** (`0.0%` errors) | Served via `PublicTTLCache` (`TTL=3600s`, `Cache-Control: public, max-age=3600`). |
| **AI Guidance Inference (`100` concurrent)** | **`42.81 RPS`** (`0.0%` errors) | Full hybrid retrieval + PyTorch `PairwiseRerankerMLP-v2` + grounded generation (`private, no-store`). |
| **Single-Worker Burst Ceiling (`500` concurrent)** | `52.4%–54.2%` client timeouts | Honest single-process GIL ceiling documented with clean post-burst recovery. |
| **Target 99,000 Concurrent Architecture** | Blueprint Ready | Stateless FastAPI pods behind Load Balancer + PostgreSQL + Redis/Valkey + CDN (`docs/SCALABILITY_ARCHITECTURE_99K.md`). Free single-node hosting is not claimed to support 99,000 concurrent users. |

---

## 10. Complete Technology Stack

| Layer | Technologies & Versions | Purpose |
| --- | --- | --- |
| **Primary Web UI** | React 18 (`^18.3.1`), TypeScript (`^5.6.3`), Vite (`^5.4.11`), Tailwind CSS (`^3.4.15`), Lucide Icons (`^0.460.0`) | Responsive Dark/Light SPA mounted at `/app/`, code-split into `vendor-react`, `vendor-icons`, and app chunks (`2.38 MB` built `dist/`). |
| **Fallback / PWA UIs** | Streamlit (`>=1.40.0,<2.0.0`), Vanilla JS/CSS PWA (`frontend/`) | 10-screen alternative Python UI (`streamlit_app/app.py`) + offline static PWA (`sw.js`, `/pwa/`). |
| **Backend API** | FastAPI (`>=0.115.0`), Uvicorn (`>=0.32.0`), Pydantic v2 (`>=2.10.0`), Python 3.11–3.14 | Stateless REST endpoints (`/v1/*`), middleware, caching, static SPA mounting, and dynamic `$PORT` binding. |
| **AI / ML & NLP** | PyTorch CPU (`>=2.5.0,<3.0.0`), scikit-learn (`>=1.5.0`), NumPy, Pandas, Custom Okapi BM25 & RRF | Hybrid lexical + dense SVD retrieval, custom-trained `PairwiseRerankerMLP-v2`, multilingual Indic hints, grounded synthesis. |
| **Multimodal & Security** | Cryptography (`>=42.0.0`), pypdf (`>=5.0.0`), Pillow (`>=10.0.0`), Web Speech API (`MediaRecorder`) | Fernet `ENC1:` encryption, PDF/DOCX/TXT extraction, image rotation/Otsu preprocessing, browser STT/TTS. |
| **Database & Caching** | SQLite WAL + Embedded JSONL Corpus + In-Memory `PublicTTLCache` | Zero-setup verified knowledge store (`data/`) + encrypted opt-in user session store (`data/tmp/adhi_tattva_sessions.db`). |
| **Testing & Containers** | pytest (`>=8.0.0`), httpx (`TestClient`), Streamlit `AppTest`, Multi-stage Node 20 + Python 3.13 Docker | **79 passing automated tests** across retrieval, security, encryption, multimodal checks, API caching, and deployment manifests. |

---

## 11. Repository Structure

```text
adhi-tattva/
├── Dockerfile                        # Multi-stage Node 20 + Python 3.13 CPU container (Render / Docker)
├── .dockerignore                     # Excludes secrets (.env, *.key), temp DBs, venv & node_modules
├── render.yaml                       # Free no-card Render Web Service Docker blueprint (plan: free)
├── requirements.txt                  # Python dependencies with CPU PyTorch index (Python 3.11–3.14)
├── run_api.py                        # FastAPI + React SPA entrypoint (reads $PORT for cloud or 8000 locally)
├── run_app.py                        # Alternative Streamlit UI launcher (port 8501)
├── start_arm_swadhyaya.py            # Smart unified local launcher (auto-builds SPA, checks /ready, opens browser)
├── START_ARM_SWADHYAYA.bat           # One-click Windows launcher
│
├── frontend_react/                   # Primary ARM SWADHYAYA AI React + TypeScript + Tailwind SPA (/app/)
│   ├── src/components/               # QuestionComposer, AudioPlayerBar, KnowledgeGraphView, MultimodalReviewPanel, VerseCard
│   ├── src/pages/                    # HomePage, AskPage, ExploreViews, JournalAdminViews, SettingsAndAboutViews
│   └── public/assets/                # Custom non-watermarked artwork (hero light, dark mandala, Kurukshetra)
├── frontend/                         # Zero-build decoupled offline-capable PWA (/pwa/)
├── streamlit_app/                    # Alternative 10-screen Streamlit Python UI (streamlit_app/app.py)
│
├── backend/
│   ├── app/api/                      # Stateless FastAPI app (main.py), TTL cache & CircuitBreaker (resilience.py)
│   ├── app/core/                     # Config, EN/TE/HI i18n, foreign-venv path isolation (env_isolation.py)
│   ├── app/nlp/                      # Language detector, query understanding, Roman Telugu / Hinglish hint expander
│   ├── app/retrieval/                # BM25, TF-IDF, SVD-LSA / E5 hook, Hybrid RRF, PairwiseRerankerMLP
│   ├── app/generation/               # Grounded RAG / deterministic extractive answer generator
│   ├── app/stories/                  # StoryGuidanceEngine orchestrating safety → retrieval → reranking → validation
│   ├── app/personalization/          # Daily wisdom, Knowledge Graph (155N/775E), Character Explorer, Flashcards & Quizzes
│   ├── app/ocr/ & speech/            # Document extractor (pypdf/docx/txt), Otsu/rotate image scan, Web Speech TTS
│   ├── app/database/ & security/     # PrivacySessionStore (SQLite WAL + Fernet ENC1:), rate limiter, encryption
│   └── tests/                        # 79 automated pytest tests (retrieval, safety, API, UI, deployment)
│
├── data/                             # Verified JSONL scriptures (Gita, Ramayana, Mahabharata, Mahakavyas), 27 stories, 378+306 queries
├── ml/                               # Training scripts (train_reranker_v2.py, Colab E5 notebook), splitter & checkpoints
├── evaluation/ & load_testing/       # Automated evaluation & local 10/100/500 concurrent benchmark reports
├── deployment/                       # HF Spaces Dockerfile, Streamlit Cloud requirements, FREE_DEPLOYMENT_GUIDE.md
└── docs/                             # Architecture, Security, API spec, Scalability 99k, Error Analysis & 65 Interview Q&As
```

---

## 12. Run Locally (1-Click Windows & Developer Setup)

### Easiest (Windows 1-Click)
Double-click **[START_ARM_SWADHYAYA.bat](START_ARM_SWADHYAYA.bat)** or run:
```powershell
cd adhi-tattva
python start_arm_swadhyaya.py
```
This automatically detects any already-running instance, builds `frontend_react/` if needed, launches FastAPI (`127.0.0.1:8000`), waits for `/ready`, and opens **`http://127.0.0.1:8000/app/`** in your browser.

### Manual / Developer Setup
```powershell
cd adhi-tattva
python -m pip install -r requirements.txt
npm --prefix frontend_react install
npm --prefix frontend_react run build
python -m pytest -q
python run_api.py        # FastAPI + React UI (http://127.0.0.1:8000/app/) & PWA (/pwa/)
```
Optional alternative UI:
```powershell
python run_app.py        # 10-screen Streamlit interface (http://127.0.0.1:8501)
```

### Verification & Testing
Run the full automated suite (`79 passed`):
```powershell
python -m pytest -q
```
Includes retrieval regression tests, EN/TE/HI & Roman-Indic checks, citation & crisis-safety guards, Fernet encryption checks, upload size/injection rejection tests, FastAPI caching & redirect headers, Streamlit `AppTest` UI checks, and Docker/Render deployment validation.

---

## 13. Free Deployment Architecture (₹0)

Full details: [deployment/FREE_DEPLOYMENT_GUIDE.md](deployment/FREE_DEPLOYMENT_GUIDE.md)

| Option | Interface Served | Cost | How It Works |
| --- | --- | --- | --- |
| **1. Render Web Service *(Recommended, Live Now)*** | **React SPA + FastAPI (`/app/` & `/v1/*`)** | **₹0** *(no card)* | Uses [render.yaml](render.yaml) & root [Dockerfile](Dockerfile). Connects directly to GitHub `main`, builds `frontend_react/` + Python CPU PyTorch, binds dynamic `$PORT`, and redirects `/` → `/app/`. Live URL: [arm-swadhyaya-ai-wisdom-platform.onrender.com/app/](https://arm-swadhyaya-ai-wisdom-platform.onrender.com/app/) |
| **2. Streamlit Community Cloud** | **10-Screen Streamlit UI** | **₹0** | Connects GitHub repo with Main file path `streamlit_app/app.py` (Python 3.11–3.14 via root `requirements.txt`). Does not serve FastAPI or React. |
| **3. Split Hosting (Cloudflare Pages + API)** | **React Static `/app/` + External Backend** | **₹0** | Build `frontend_react/` with `VITE_API_BASE_URL=https://<api-origin>` and set `CORS_ALLOW_ORIGINS=https://<pages-origin>` on FastAPI. |

---

## 14. Full Documentation, Audit & Evaluation Index

- **Project Overview & Handover:** [CHATGPT_HANDOVER.md](CHATGPT_HANDOVER.md) · [PROJECT_STATUS.md](PROJECT_STATUS.md) · [PROJECT_AUDIT_REPORT.md](PROJECT_AUDIT_REPORT.md) · [FEATURE_STATUS.md](FEATURE_STATUS.md)
- **AI/ML & Datasets:** [MODEL_CARD.md](MODEL_CARD.md) · [DATASET_CARD.md](DATASET_CARD.md) · [DATASET_AND_MODEL_REPORT.md](DATASET_AND_MODEL_REPORT.md) · [docs/EVALUATION_SUMMARY.md](docs/EVALUATION_SUMMARY.md) · [docs/ERROR_ANALYSIS_AND_LIMITATIONS.md](docs/ERROR_ANALYSIS_AND_LIMITATIONS.md)
- **Architecture, UI & Security:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · [ARCHITECTURE_REPORT.md](ARCHITECTURE_REPORT.md) · [UI_UX_AUDIT.md](UI_UX_AUDIT.md) · [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) · [docs/SECURITY.md](docs/SECURITY.md) · [PRIVACY_POLICY.md](PRIVACY_POLICY.md)
- **Scalability, Performance & Cost:** [docs/SCALABILITY_ARCHITECTURE_99K.md](docs/SCALABILITY_ARCHITECTURE_99K.md) · [SECURITY_AND_SCALABILITY_REPORT.md](SECURITY_AND_SCALABILITY_REPORT.md) · [docs/PERFORMANCE_REPORT.md](docs/PERFORMANCE_REPORT.md) · [COST_REGISTER.md](COST_REGISTER.md) · [deployment/FREE_DEPLOYMENT_GUIDE.md](deployment/FREE_DEPLOYMENT_GUIDE.md)
- **Guides & Interview Prep:** [docs/USER_MANUAL.md](docs/USER_MANUAL.md) · [docs/MAINTENANCE_GUIDE.md](docs/MAINTENANCE_GUIDE.md) · [docs/INTERVIEW_PREP_60_PLUS.md](docs/INTERVIEW_PREP_60_PLUS.md) · [docs/PORTFOLIO_AND_DEMO_GUIDE.md](docs/PORTFOLIO_AND_DEMO_GUIDE.md) · [docs/LICENSING_RESEARCH.md](docs/LICENSING_RESEARCH.md)

---

## 15. License

Application source code, training scripts, and custom checkpoints are licensed under the **[MIT License](LICENSE)**. Scriptural verses and historical translations retain their documented Public Domain status or open source licenses listed in [`data/sources.json`](data/sources.json). Project-authored summaries and translations carry CC-BY-4.0 metadata.
