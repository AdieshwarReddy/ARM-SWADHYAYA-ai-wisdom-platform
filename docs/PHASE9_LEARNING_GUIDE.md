# ADHI TATTVA — Phase 9 Technical Learning & Interview Guide

## 1. What We Built in Phase 9

1. **Stateless FastAPI Service (`backend/app/api/main.py`, `run_api.py`):** Exposes `/health`, `/ready`, `/metrics/summary`, CDN-cacheable public endpoints (`/v1/verses`, `/v1/stories`, `/v1/daily`), and strictly uncached `POST /v1/guidance` (`Cache-Control: private, no-store`).
2. **Resilience Controls (`backend/app/api/resilience.py`):** Thread-safe LRU+TTL public cache, `CircuitBreaker` (`closed -> open -> half_open`), and `asyncio.Semaphore` bounded concurrency with timeout shedding.
3. **Incremental Local Load Testing (`load_testing/run_load_test.py`):** Measured real capacity on 1 Uvicorn worker: **10 & 100 concurrent users passed with 0.0% errors** (`498 RPS` cached reads, `47 RPS` guidance); at **500 simultaneous bursts**, 1 worker experienced `52.6%` socket/timeout failures on guidance while public cached reads stayed `99.8%` available and the server recovered cleanly (`post_burst_recovery_ok: true`).
4. **99,000-User Scaling Blueprint (`docs/SCALABILITY_ARCHITECTURE_99K.md`):** Documents CDN + Nginx + horizontally scaled FastAPI pods + Redis/Valkey + PostgreSQL read replicas + PgBouncer.

## 2. Interview Talking Points

- **Why must `/v1/verses` have `Cache-Control: public` while `/v1/guidance` MUST have `Cache-Control: private, no-store`?** Public scripture verses are identical for every user and safe to cache on CDNs; user problem queries and personalized responses contain private situations that must never leak across users via shared caches.
- **How did your load test prove horizontal scaling is necessary?** At 100 concurrent requests, 1 Python worker succeeded with 0% error (`47.2 RPS`), whereas 500 simultaneous guidance requests saturated the single worker's GIL/socket queue—proving both the single-node limit and the need for multi-worker pods + CDN offloading.

