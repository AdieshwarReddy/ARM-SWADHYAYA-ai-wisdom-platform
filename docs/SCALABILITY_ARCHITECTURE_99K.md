# ADHI TATTVA — Load Testing & 99,000-User Scalability Architecture

**Last Updated:** 2026-12-15  
**Important Honesty Note:** Local tests below were executed on a **single Windows 11 development machine with 1 Uvicorn worker** (`127.0.0.1:8019`). Free-tier hosting and single-node hardware **cannot** support 99,000 concurrent users; the 99,000-user section is a production architecture design with explicit scaling assumptions.

---

## 1. Actual Measured Local Load-Test Results (`load_testing/local_load_test_results.json`)

**Test Setup:** `python load_testing/run_load_test.py` (`1` Uvicorn worker, `32`-slot inference semaphore, cold-start boot `10,863.16 ms` loading 51 verses / 23 stories / 141-node Knowledge Graph).

| Concurrency | Endpoint | Throughput (RPS) | Avg Latency | P50 | P95 | P99 | Error Rate |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **10** | `GET /v1/verses` (cached) | 528.35 RPS | 16.15 ms | 17.28 ms | 18.00 ms | 18.00 ms | **0.0%** |
| **10** | `POST /v1/guidance` | 31.43 RPS | 286.16 ms | 296.11 ms | 316.37 ms | 316.37 ms | **0.0%** |
| **100** | `GET /v1/verses` (cached) | 479.01 RPS | 99.44 ms | 97.08 ms | 183.59 ms | 193.50 ms | **0.0%** |
| **100** | `POST /v1/guidance` | 31.04 RPS | 1,999.14 ms | 1,915.62 ms | 3,125.35 ms | 3,172.21 ms | **0.0%** |
| **500** | `GET /v1/verses` (cached) | 101.23 RPS | 2,954.38 ms | 3,411.90 ms | 4,589.84 ms | 4,749.93 ms | **0.0%** (500/500 ok) |
| **500** | `POST /v1/guidance` | 29.96 RPS | 10,796.96 ms | 16,247.08 ms | 16,473.25 ms | 16,631.83 ms | **54.2%** (229 ok, 271 client exceptions) |

- **Post-Burst Recovery:** `post_burst_recovery_ok: true` (`GET /health` returned `200` immediately after the 500-request burst).
- **Bottleneck Analysis:** At 100 concurrent users, a single Python worker handles both public reads and guidance inference with **0.0% errors**. At 500 simultaneous burst requests, a single Windows Uvicorn process saturates its TCP socket accept queue and Python GIL on uncached inference, causing client timeouts on `POST /v1/guidance` (`54.2%`) while cached `GET /v1/verses` still succeeds at **`100.0%` (`500/500`)**. This empirically proves why horizontal multi-pod scaling + Nginx/CDN offloading is essential beyond ~100–200 concurrent burst users per worker.

---

## 2. Traffic & Scale Definitions (Distinguishing Metrics Clearly)

| Metric | Target Scale Definition |
| --- | --- |
| **Total Registered/Returning Users** | ~1,000,000+ (no mandatory signup required) |
| **Daily Active Users (DAU)** | ~300,000 – 500,000 |
| **Concurrent Connected Users** | **99,000** active browser/app sessions |
| **Active Request Rate (assuming 2–3% simultaneous requests)** | ~2,000 – 3,000 RPS aggregate |
| **Public Cacheable Traffic (~75–80% via CDN/Redis)** | Static React/PWA assets, `/v1/verses`, `/v1/stories`, `/v1/daily` |
| **Dynamic Retrieval / Inference Traffic (~20–25%)** | ~500 – 750 RPS `POST /v1/guidance` (never cached publicly) |

---

## 3. Target 99,000-Concurrent-User Production Architecture

```mermaid
flowchart TD
    Users["99,000 Concurrent Users (Web / Mobile)"] --> CDN["Global CDN (Static Frontend + Public Scripture JSON)"]
    CDN -->|Cache Misses & Dynamic API| LB["Load Balancer / Nginx Ingress"]
    LB --> API["Stateless FastAPI Pods (K8s HPA: 20-40 Replicas)"]
    API --> Redis["Redis / Valkey Cluster (Rate Limits, Public Cache, Semaphores)"]
    API --> PG["PostgreSQL Primary + Read Replicas (via PgBouncer Pooling)"]
    API -->|Optional Async Heavy Jobs| Queue["Background Worker Queue (OCR / Speech)"]
    API -->|LLM Timeout / Overload| Fallback["Extractive Grounded Fallback (Circuit Breaker Open)"]
    API --> Obs["Prometheus + Grafana Observability"]
```

### Capacity Estimation & Graceful Degradation Strategy
1. **API Tier (Retrieval + Reranking):** Observed single-worker throughput is ~`31 RPS` for `POST /v1/guidance` across the expanded 51-verse / 23-story corpus. Reaching `750 RPS` dynamic guidance throughput with 2x headroom (`~1,500 RPS`) requires **~48 stateless FastAPI worker processes** (e.g., 24 pods x 2 workers each on Kubernetes HPA).
2. **CDN & Redis Offloading:** Serving static assets and public scripture libraries (`Cache-Control: public, max-age=3600`) from CDN/Nginx absorbs ~75–80% of total reads before touching Python workers.
3. **Database Layer:** Public corpus read-only data cached in memory per pod + PostgreSQL read replicas; consented user sessions/bookmarks partitioned by `session_id` behind **PgBouncer** connection pooling.
4. **Overload & Failure Behavior:**
   - Public scripture reading and search remain online via CDN/Redis even under extreme traffic.
   - Circuit breaker opens if optional LLM generation fails/times out, instantly degrading to `extractive_grounded` (`~11–64 ms`).
   - Bounded concurrency queues return honest `503` + `Retry-After` rather than crashing pods.

