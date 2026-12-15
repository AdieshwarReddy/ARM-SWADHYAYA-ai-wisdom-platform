# ADHI TATTVA — Phase 4 Technical Learning & Interview Guide

## 1. What We Built in Phase 4

1. **Bounded RAG Context Builder (`backend/app/generation/context_builder.py`):** Assembles verified story summaries, Sanskrit verses, public-domain translations, and recent session turns while marking user text and history explicitly as untrusted data.
2. **Pluggable Local Generator + Extractive Fallback (`backend/app/generation/rag_generator.py`):** Supports local OpenAI-compatible open-weight endpoints (loopback `127.0.0.1` / `localhost` only under zero-budget policy) and guarantees a clearly labeled `extractive_grounded` synthesis when no local LLM is running or when inference fails.
3. **Post-Generation Citation & Safety Guards (`backend/app/validation/response_validator.py`):**
   - Scans generated text for scripture citations (`Bhagavad Gita X.Y`, `Ramayana X.Y.Z`, etc.) and rejects any reference not present in the retrieved `allowed_canonical_refs`.
   - Rejects divine-identity claims, guaranteed-miracle claims, and medical diagnosis phrases—automatically reverting to the safe `extractive_grounded` fallback.
4. **Multi-Turn Follow-Ups & Research Mode (`backend/app/stories/conversation_manager.py`, `streamlit_app/app.py`):** Carries active conversation themes across follow-up turns in EN/TE/HI, adds `research` mode (showing edition notes & full provenance), and adds `.md` answer download + `Clear Conversation`.

## 2. Interview Talking Points

- **How do you prevent an LLM from hallucinating fake shlokas?** Two-layer protection: (1) original Sanskrit and IAST always come verbatim from `VerifiedCorpus` rather than the LLM's output, and (2) `validate_generated_output` cross-checks every citation number in the generated prose against `allowed_canonical_refs`, triggering `extractive_grounded` fallback on mismatch.
- **How do you handle prompt injection in multi-turn RAG?** User inputs and history are isolated in explicitly tagged untrusted blocks, HTML/script tags are stripped upfront, and post-generation safety guards verify the final output before display.

## 3. Hands-On Exercise

1. Run `python evaluation/evaluate_phase4_generation.py` and inspect `evaluation/phase4_generation_results.json`.
2. Add a new test case in `backend/tests/test_phase4_rag_and_safety.py` simulating a local LLM returning an altered verse reference and verify the `post_gen_citation_guard` fallback activates.

