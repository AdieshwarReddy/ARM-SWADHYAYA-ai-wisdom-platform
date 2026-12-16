# ADHI TATTVA — Architecture Report (Current vs Proposed 99K Scale)

> **Audit Integrity Note:** Diagrams in Section 1 reflect **only what actually executes in the repository today** (`c:\Users\mogil\OneDrive\Desktop\ARM SWADAYAM AI\adhi-tattva`, commit `564dc4b`). Unwired components (`valkey` in Docker Compose, `CircuitBreaker` in `resilience.py`, GPU E5 checkpoints) are explicitly marked. Section 2 separates the **proposed future 99,000-user cloud architecture**.

---

## 1. Existing Architecture (Implemented Today)

### 1.1 Current Complete System Architecture

```mermaid
flowchart TD
    UserBrowser["User Browser / Mobile Device"] -->|"Port 8501"| StreamlitUI["Streamlit UI (streamlit_app/app.py - 10 Screens)"]
    UserBrowser -->|"Port 8000 /pwa/"| PWA["Zero-Build PWA (frontend/* - 4 Views)"]
    UserBrowser -->|"Web Speech API (Client)"| BrowserTTS["window.speechSynthesis TTS"]
    PWA -->|"HTTP REST"| FastAPI["FastAPI Service (backend/app/api/main.py)"]

    subgraph CoreEngine["In-Process Python Engine"]
        StreamlitUI --> Engine["StoryGuidanceEngine"]
        FastAPI --> RateLim["SlidingWindowRateLimiter (Per-Process)"]
        FastAPI --> Sem["asyncio.Semaphore(32)"]
        FastAPI --> PubCache["PublicTTLCache (In-Memory 1h)"]
        Sem --> Engine
        Engine --> Safety["safety_guard + response_validator"]
        Engine --> Retriever["HybridRetriever + PairwiseRerankerMLP (PyTorch CPU)"]
        Engine --> Gen["GroundedRAGGenerator (extractive_grounded / optional loopback LLM)"]
    end

    subgraph LocalData["Local Storage & Artifacts"]
        Corpus["JSONL Corpus (51 Verses, 23 Stories)"] --> Engine
        RerankCkpt["ml/checkpoints/reranker_v1.pt"] --> Retriever
        KG["In-Memory Knowledge Graph (141 Nodes, 665 Edges)"] --> FastAPI
        KG --> StreamlitUI
        StreamlitUI -->|"Opt-In Consent Only"| SQLite["SQLite (data/tmp/adhi_tattva_sessions.db)"]
    end

    subgraph MultimodalHooks["Local Multimodal Modules"]
        Preproc["Pillow/NumPy Otsu Preprocessing"] --> OCRHook["Tesseract / TrOCR Hook (Unavailable Locally)"]
        DocProc[".txt / .docx / regex .pdf Sanitizer"] --> StreamlitUI
        VoiceVal["WAV <=60s / 10MB Validator"] --> WhisperHook["faster-whisper Hook (Unavailable Locally)"]
    end
```

### 1.2 Current User Request Workflow

```mermaid
sequenceDiagram
    participant U as User (UI / API)
    participant RL as RateLimiter & Semaphore
    participant SG as safety_guard.screen_user_input
    participant CM as conversation_manager
    participant HR as HybridRetriever + PyTorch MLP
    participant CV as corpus_validator & response_validator
    participant GEN as GroundedRAGGenerator

    U->>RL: Submit raw problem query (EN / TE / HI)
    RL-->>U: HTTP 429 or 503 if burst/semaphore exceeded
    RL->>SG: Control-char strip, length check (<=2000), injection strip
    alt Empty or >2000 chars
        SG-->>U: status="invalid_input"
    else Crisis keywords (EN/TE/HI)
        SG-->>U: status="crisis_priority" (Helplines, no story)
    else Safe query
        SG->>CM: Analyze query + carry prior turn themes on short follow-ups
        CM->>HR: Run Hybrid RRF + TrainedPairwiseReranker
        alt Insufficient lexical/theme/char signal
            HR-->>U: status="no_match"
        else Relevant story found
            HR->>CV: Validate story_id & all cited verse_ids exist
            CV->>GEN: Build GroundedContext -> extractive_grounded (or loopback LLM)
            GEN->>CV: Check allowed citations & 6 unsafe-claim regexes
            CV-->>U: GuidanceResponse (status="ok", citations_verified=true)
        end
    end
```

### 1.3 Current AI/ML Training & Inference Pipeline

```mermaid
flowchart LR
    Ann["retrieval_annotations_v1.jsonl (306 EN/TE/HI queries)"] --> Split["dataset_splitter.py (SHA-256 by paraphrase_group_id)"]
    Split --> Train["Train: 189 queries"]
    Split --> Val["Val: 54 queries"]
    Split --> Test["Held-Out Test: 63 queries (7 unseen groups)"]

    Train --> TrainRR["train_reranker.py (360 pos/hard-neg pairs, MarginRankingLoss, 30 epochs CPU)"]
    TrainRR --> CkptRR["ml/checkpoints/reranker_v1.pt (193 params, 0.9055 Val MRR)"]
    CkptRR -->|"Active Runtime"| Eval["evaluate_phase7_models.py (0.9163 MRR on 63 unseen)"]

    Train --> TrainC["train_contrastive_retriever.py (InfoNCE, 35 epochs CPU)"]
    TrainC --> CkptC["ml/checkpoints/contrastive_proj_v1.pt (401,856 params, 0.3346 Test MRR)"]
    CkptC -.->|"Disabled Negative Baseline"| Eval

    Train -.->|"Unrun GPU Script"| TrainE5["train_e5_contrastive_hf.py (multilingual-e5-small)"]
```

### 1.4 Current Problem-to-Story Retrieval Pipeline

```mermaid
flowchart TD
    Q["Normalized Query (NFC)"] --> P1["Language Detection (Unicode Script Count: en/te/hi/mixed)"]
    Q --> P2["Theme Classification (23 Life Themes Keyword Overlap)"]
    Q --> P3["Character Alias Detection (18 Characters EN/TE/HI)"]

    Q --> BM25["Okapi BM25 (Words + 4-char Subwords)"]
    Q --> TFIDF["TF-IDF Cosine (char_wb 3-5 grams)"]
    Q --> LSA["DenseSemanticIndex (TF-IDF + TruncatedSVD 64D LSA)"]
    P2 & P3 --> META["Metadata Overlap + Canonical Ref Boost"]

    BM25 & TFIDF & LSA & META --> RRF["Reciprocal Rank Fusion (k=60)"]
    BM25 & TFIDF & LSA & P2 & P3 & RRF --> Feat["6-D Normalized Feature Vector (build_reranker_feature_row)"]
    Feat --> MLP["PairwiseRerankerMLP (Linear 6->24->1)"]
    MLP --> TopK["Top Story + Supporting Verses + Cross-Scripture Verses"]
```

### 1.5 Current Database & Session Architecture

```mermaid
erDiagram
    VERIFIED_VERSE_JSONL ||--o{ VERIFIED_STORY_JSONL : "cited via supporting_verse_ids"
    SOURCES_JSON ||--o{ VERIFIED_VERSE_JSONL : "governs license via source_id"
    EPHEMERAL_RAM_DICT {
        string session_id PK "192-bit token_urlsafe(24)"
        string storage_mode "ephemeral (default)"
        json record "conversations, bookmarks, reflections, quizzes"
    }
    SQLITE_USER_SESSIONS {
        text session_id PK "Implicit PK index only"
        text payload_json "Plaintext JSON UserSessionRecord"
        text updated_at "ISO UTC timestamp"
        text retention_expires_at "Default +7 days (lazy expiry on read)"
    }
    EPHEMERAL_RAM_DICT ||--o| SQLITE_USER_SESSIONS : "Written only after explicit set_consent(True)"
```

### 1.6 Current Deployment Architecture (Local Verified + Blueprint Files)

```mermaid
flowchart LR
    Dev["Local Windows / CI Host"] --> ST["Streamlit (run_app.py :8501)"]
    Dev --> API["FastAPI (run_api.py :8000 serving API + /pwa/)"]
    RepoFiles["deployment/Dockerfile + docker-compose.scale.yml + nginx.conf.example"] -.->|"Blueprint Only (Unwired Valkey Cache & 2 API Containers)"| Compose["Proposed 2-Worker Local Compose Stack"]
    CloudCfg[".streamlit/config.toml + requirements.txt + DEPLOYMENT_GUIDE.md"] -.->|"Ready, Awaiting User Approval"| FreeCloud["Streamlit Cloud / Hugging Face Spaces"]
```

---

## 2. Proposed Future Production Architecture (Targeting 99,000 Concurrent Users — NOT Implemented)

> **Important Distinction:** Nothing below is deployed or tested in the codebase today. This documents the architectural evolution from `docs/SCALABILITY_ARCHITECTURE_99K.md` vs single-worker tested capacity (`100` concurrent at `0%` error; `500` concurrent burst causing `54.2%` client errors on `/v1/guidance`).

```mermaid
flowchart TD
    Users99K["Up to 99,000 Concurrent Users (~2,000-3,000 RPS est.)"] --> CDN["Global CDN + Edge WAF + Static PWA + Public Scripture Cache"]
    CDN -->|"Dynamic API Requests"| LB["Layer-7 Load Balancer / Nginx Ingress"]

    LB --> APIScale["20-40 Horizontally Scaled FastAPI Pods (K8s HPA, 48+ Workers est.)"]
    APIScale --> Redis["Redis / Valkey Cluster (Shared Public Cache + Distributed Rate Limit)"]
    APIScale --> Circuit["Active Circuit Breaker + Overload Shedding (Serve Cached Reads First)"]

    APIScale -->|"Optional Consented Profiles"| PgBouncer["PgBouncer Connection Pooler"]
    PgBouncer --> PGPrimary["PostgreSQL Primary (Encrypted at Rest)"]
    APIScale --> PGReplica["PostgreSQL Read Replicas (Sharded Corpus/Session Reads)"]

    APIScale -->|"Async Queue"| Workers["Dedicated CPU/GPU Worker Pool (E5 / Whisper / OCR / Optional Quantized LLM)"]
    APIScale & Workers --> Obs["Prometheus Metrics + Grafana Alerts (Omitted PII)"]
```

