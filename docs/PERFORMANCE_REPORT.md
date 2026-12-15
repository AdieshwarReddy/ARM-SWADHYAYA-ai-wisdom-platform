# ADHI TATTVA — Performance Optimization Report

**Date:** 2026-12-15  
**Script:** `evaluation/profile_performance.py`  
**Raw Results:** `evaluation/phase8_performance_results.json`  
**Environment:** Windows 11 local CPU (`torch 2.14.1+cpu`, 12 logical cores)

---

## 1. Cold-Start vs. Warm-Start Measurements

| Operation | Target (Section 14) | Measured Mean | Measured P95 | Status |
| --- | --- | ---: | ---: | --- |
| Cold Start (corpus validation + TF-IDF/BM25/LSA build) | Separate reporting | 2,072.44 ms (~2.07 s) | — | Cached via `@st.cache_resource` |
| Public Scripture Lookup (`corpus.get_verse`) | `< 500 ms` | `< 0.01 ms` | `< 0.01 ms` | Passes with wide margin |
| Hybrid Retrieval (`retrieve_stories_with_signals`) | `< 2,000 ms` | `11.35 ms` | `13.97 ms` | Passes |
| Full Grounded Extractive Answer (`answer_problem`) | `< 3,000 ms` | `63.69 ms` | `77.66 ms` | Passes |
| Image Preprocessing (`800x600` Otsu binarization) | `< 10,000 ms` | `46.89 ms` | `48.76 ms` | Passes |
| Traced Python Memory (`tracemalloc`) | Lightweight | `25.95 MB` current / `41.55 MB` peak | — | Fits `< 1 GB` free-tier limits |

## 2. Optimizations Applied

- **Process-Level Caching (`@st.cache_resource`):** Corpus validation, BM25/TF-IDF/LSA index construction, SQLite store, and sliding-window rate limiter initialize once per server process rather than per rerun.
- **Client-Side Audio Synthesis:** Offloads speech synthesis to the user's browser Web Speech API (`0 ms` server audio latency).
- **Lazy Multimodal Execution:** Image preprocessing and document extraction execute only when a user visits the multimodal screen and uploads a file, avoiding heavy imports at startup.

## 3. Free-Tier Limitations

Free public hosting tiers (such as Streamlit Community Cloud or HF Spaces CPU Basic) sleep after inactivity, adding a platform container wake-up delay (typically 15–60 seconds) on top of the ~2.07 s Python cold start.

