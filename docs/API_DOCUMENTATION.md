# ADHI TATTVA — REST API Documentation

**Framework:** FastAPI (`backend/app/api/main.py`)  
**Launcher:** `python run_api.py --host 127.0.0.1 --port 8000`  
**Interactive Docs (Local):** `http://127.0.0.1:8000/docs`

---

## 1. Operational & Health Endpoints

| Method | Path | Cache Header | Description |
| --- | --- | --- | --- |
| `GET` | `/` | — | Root discovery metadata (`version`, `/docs`, `/pwa/`, endpoint index) |
| `GET` | `/pwa/` | — | Decoupled zero-build PWA frontend (`frontend/`) served cleanly same-origin |
| `GET` | `/health` | — | Liveness check (`status`, `version`, `corpus_valid`, `circuit_breaker`) |
| `GET` | `/ready` | — | Readiness check (`503` if corpus failed validation) |
| `GET` | `/metrics/summary` | — | Total guidance requests, shed count, public cache hits/misses, circuit state |

## 2. Public Scripture & Story Endpoints (CDN-Cacheable)

| Method | Path | Query Params | Cache Header | Description |
| --- | --- | --- | --- | --- |
| `GET` | `/v1/verses` | `work`, `offset`, `limit` | `public, max-age=3600` | Paginated verified verses across all 4 collections |
| `GET` | `/v1/verses/{verse_id}` | — | `public, max-age=3600` | Single verified verse lookup (`404` if unknown) |
| `GET` | `/v1/stories` | `theme`, `work` | `public, max-age=3600` | Authentic story records filtered by theme or work |
| `GET` | `/v1/daily` | — | `public, max-age=1800` | Deterministic Daily Shloka + accompanying story |
| `GET` | `/v1/graph` | `node_type`, `limit` | `public, max-age=3600` | Wisdom Knowledge Graph summary, typed nodes, and edges (`141` nodes, `665` edges) |
| `GET` | `/v1/graph/neighborhood/{node_id}` | `max_edges` | `public, max-age=3600` | Interactive 1-hop neighborhood subgraph centered on a character, theme, concept, story, or verse |

## 3. Personalized Reflective Guidance Endpoint (Never Publicly Cached)

- **Endpoint:** `POST /v1/guidance`
- **Headers:** `Cache-Control: private, no-store` (strictly prevents shared/CDN caching of user situations); optional `X-Session-Token` for per-session rate limiting (`60 req / 60s`).
- **Body (`GuidanceRequest`):**
  ```json
  {
    "query": "I am afraid of failing my placement interview.",
    "language": "en",
    "mode": "detailed",
    "work_filter": "all"
  }
  ```
- **Error Responses:** `429 Too Many Requests` (`Retry-After`), `503 Service Unavailable` (backpressure queue full while public scripture endpoints remain online).

