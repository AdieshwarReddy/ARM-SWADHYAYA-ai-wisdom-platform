# ADHI TATTVA — Security Documentation

**Last Verified:** 2026-12-15  
**Scope:** Phases 1–8 Local & Free-Tier Production Readiness

## 1. Implemented Security Controls

| Control | Module / File | Mechanism |
| --- | --- | --- |
| Input Bounds & Control-Char Stripping | `backend/app/security/safety_guard.py` | Rejects empty queries and queries > 2,000 chars; strips ASCII control chars |
| Prompt-Injection Resistance | `safety_guard.py`, `context_builder.py`, `document_processor.py` | Strips HTML/script tags and instruction-override lines; isolates user input & history as untrusted data |
| Post-Generation Citation & Safety Guard | `backend/app/validation/response_validator.py` | Rejects unsupported citations and divine/medical/miracle claims, reverting to verified extractive fallback |
| Upload Validation & Zip-Bomb Defense | `backend/app/ocr/document_processor.py`, `.streamlit/config.toml` | Extension allowlist, 5 MB upload cap, magic-byte check (`%PDF`, `PK`), DOCX uncompressed limit (`<= 20 MB`), zero permanent disk retention |
| Loopback-Only Local LLM Policy | `backend/app/generation/rag_generator.py` | Rejects non-loopback `LOCAL_LLM_ENDPOINT` URLs so private queries never leak to unauthorized endpoints |
| SQL Injection Prevention | `backend/app/database/session_store.py` | Strictly parameterized SQLite queries (`?` placeholders); zero string interpolation |
| Session Isolation & Zero PII Logging | `session_store.py` | Cryptographic `secrets.token_urlsafe(24)` IDs, per-session row lookup, and zero raw personal problem logging |
| XSRF & CORS Hardening | `.streamlit/config.toml` | `enableXsrfProtection = true`, `enableCORS = true` (strict origin check), `gatherUsageStats = false` |
| Abuse Rate Limiting | `backend/app/security/rate_limiter.py` | Thread-safe sliding-window per-session rate limiter (`SlidingWindowRateLimiter`) |

## 2. Automated Verification

All controls above are verified programmatically in `backend/tests/test_phase8_security.py`.

