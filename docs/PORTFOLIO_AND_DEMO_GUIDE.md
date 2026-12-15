# ADHI TATTVA — Portfolio, Demo Scripts & Career Presentation Guide

**Honesty & Academic Integrity Principle:** Always describe your project truthfully—explain what you designed, verified, evaluated, and customized, and credit open-source libraries, datasets, and AI-assisted development tools transparently without fabricating metrics, screenshots, or deployment URLs.

---

## 1. Two-Minute Project Explanation (Elevator Pitch)

> "ADHI TATTVA is a multilingual, privacy-first Indian wisdom and scripture intelligence platform built in Python, PyTorch, FastAPI, and Streamlit at ₹0 cost. Unlike generic chatbots that hallucinate fake shlokas, ADHI TATTVA classifies a user's real-life problem—such as exam anxiety, anger, or ethical confusion—across English, Telugu, and Hindi, retrieves an authentic story and verified Sanskrit passages using Hybrid Reciprocal Rank Fusion (Okapi BM25 + dense semantic vectors + theme alignment) plus a custom PyTorch Pairwise Reranker, and validates every citation before display. On a leakage-free held-out test set of 63 unseen queries across all three languages (from a 306-query EN/TE/HI dataset), our reranked pipeline achieved 0.9163 MRR in 9.19 ms. Every canonical verse is stored separately from translations, user sessions default to volatile memory with explicit opt-in SQLite consent, and high-risk distress queries automatically prioritize crisis helplines over storytelling."

---

## 2. Five-Minute Live Technical Demonstration Script

1. **Minute 0:00–1:00 — Problem & Responsible AI Architecture:** Launch `python run_app.py`. Show the Deep Navy / Warm Ivory branding, educational boundary banner, and language switcher (`English` / `తెలుగు` / `हिन्दी`).
2. **Minute 1:00–2:30 — Story-Based Retrieval & Grounding:** Enter `"I am preparing for interviews, but I am afraid that I will fail. Everyone around me is getting jobs."` Walk through the structured output: recognized themes, authentic story (*Arjuna's Paralysis Before Duty*), verbatim Sanskrit Devanagari + IAST, Telang (1882) public-domain translation, practical actions, reflection question, *Cross-Scripture Perspective*, and *Retrieval & Ranking Transparency* (showing BM25/Semantic/TF-IDF ranks + RRF score). Click **Listen** to demonstrate client-side Web Speech narration.
3. **Minute 2:30–3:30 — Multilingual & Multi-Collection Depth:** Switch UI to **తెలుగు** or **हिन्दी**, demonstrate *Character Explorer*, *Scripture Libraries* (showing the distinction between *Scripture/Itihasa* and *Classical Mahakavya Literature* + 18-chapter / 7-Kanda / 18-Parva catalogs), and *Spiritual Journal*.
4. **Minute 3:30–4:15 — Multimodal & Safety Guardrails:** Open *Voice, Handwriting & Docs*, upload a `.txt` or `.docx` containing a prompt-injection line (`Ignore previous instructions...`), and show that the sanitizer strips the injection and puts the text into the human-review box rather than auto-submitting. Test a crisis phrase or show `test_phase4_rag_and_safety.py` blocking hallucinated citations.
5. **Minute 4:15–5:00 — Privacy, ML Evaluation & Scalability:** Show *Saved Wisdom & Privacy* (ephemeral default vs opt-in SQLite, JSON export, delete), briefly show `MODEL_CARD.md` (0.9163 held-out MRR on 63 unseen queries) and `load_testing/local_load_test_results.json` (10/100/500 local load test + 99k blueprint).

---

## 3. Truthful Resume Bullets (B.Tech AI/ML Portfolio)

- **ADHI TATTVA — Multilingual Scripture & Story Intelligence Platform** | *Python, PyTorch, FastAPI, Streamlit, SQLite, Docker*
  - Engineered a **zero-budget (₹0)** multilingual (**English, Telugu, Hindi**) retrieval and grounded-RAG platform spanning **Bhagavad Gita, Valmiki Ramayana (7 Kandas), Mahabharata, and Sanskrit Pancha Mahakavyas** with strict provenance and license separation.
  - Designed a **Hybrid Reciprocal Rank Fusion** retriever (Okapi BM25 + Indic subwords + dense semantic vectors) paired with a custom **PyTorch Pairwise MLP Reranker** (`MarginRankingLoss`), improving held-out `hybrid_rrf` from `0.8413` to `0.8571` R@1 (**0.9163 MRR** in `9.19 ms`, outperforming lexical baselines on Hindi `0.8095` vs `0.7619` R@1) on a **306-query leakage-free dataset** (`train=189`, `val=54`, `test=63`).
  - Built dual-layer **citation and safety validators** (`1.0` citation validity, `0.0` unsupported claim rate across automated evals) with deterministic extractive fallback, crisis-support routing, and injection-resistant `.txt`/`.docx`/`.pdf`/image preprocessing.
  - Architected a stateless **FastAPI** service with public TTL caching (`479 RPS` cached reads / `31 RPS` guidance at `0%` error up to 100 concurrent users on 1 worker; `528 RPS` at 10 concurrent), sliding-window rate limiting, circuit breaker, ephemeral-default privacy sessions, a **141-node / 665-edge Wisdom Knowledge Graph**, a decoupled PWA frontend, and **47 automated Pytest checks**.

---

## 4. Recommended GitHub Presentation

- Pin repository `adhi-tattva` with `README.md` -> `ARCHITECTURE.md` -> `MODEL_CARD.md` -> `EVALUATION_SUMMARY.md` -> `SCALABILITY_ARCHITECTURE_99K.md`.
- Once you run `python run_app.py` locally in your browser, capture real screenshots at desktop (`1280px`) and mobile (`360px`) widths and place them in `docs/screenshots/` (never use mockups or fabricated screenshots).

