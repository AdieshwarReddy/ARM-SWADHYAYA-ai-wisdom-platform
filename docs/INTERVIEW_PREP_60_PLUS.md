# ADHI TATTVA — 65 Project-Specific Technical Interview Q&As

Grounded directly in the actual `adhi-tattva` implementation across Phases 1–10.

---

## A. System Architecture & Data Engineering (Q1–Q15)

1. **What problem does ADHI TATTVA solve differently from generic spiritual chatbots?**  
   It classifies a user's real-life problem into multiple themes, retrieves an authentic story and verified Sanskrit verses from a curated corpus, validates every citation against `VerifiedCorpus`, and offers practical actions + reflection without inventing shlokas or claiming divine authority.
2. **How do you prevent an LLM from modifying original Sanskrit verses?**  
   `scripture_schema.json` separates `sanskrit_devanagari` and `transliteration_iast` from `meanings`. At runtime, `StoryGuidanceEngine` attaches Sanskrit directly from `VerifiedCorpus`, never from generated text.
3. **How do you prevent duplicate Bhagavad Gita records inside the Mahabharata?**  
   Gita verses are stored canonically in `data/bhagavad_gita/` with `parent_work_ref: "Mahabharata, Bhishma Parva"`. Both `corpus_ingestor.py` and `corpus_validator.py` compute `normalize_sanskrit_fingerprint()` (NFC + punctuation/danda stripping) and reject Mahabharata entries whose fingerprint matches a Gita verse.
4. **Why distinguish `classical_mahakavya` from `scripture` and `itihasa`?**  
   Works like *Kiratarjuniya* and *Raghuvamsha* are classical Sanskrit literary epics evaluated for *rasa* and poetic ethics rather than revealed scripture. `work_category` surfaces distinct badges in the UI.
5. **What licensing checks did you apply before ingesting sources?**  
   `docs/LICENSING_RESEARCH.md` documents that GRETIL is non-commercial reference only, IITK modern translations are display-only (no scraping), and pre-1928 translations (Telang 1882, Griffith 1874, Ganguli 1896) are Public Domain.
6. **How does `parse_sarit_tei_xml` enforce licensing automatically?**  
   It inspects `<teiHeader><availability><licence>` and rejects any TEI file missing an open license (`CC-BY`, `CC-BY-SA`, `Public Domain`, `CC0`), while tagging unreviewed extracts as `unverified_draft`.
7. **Why does `load_and_validate_corpus` exclude `unverified_draft` records?**  
   To uphold the invariant that unreviewed bulk imports never appear as verified scriptural citations in user answers.
8. **Why keep `backend/app/` decoupled from `streamlit_app/app.py`?**  
   So the same retrieval, validation, safety, and story logic powers both the Streamlit MVP (`run_app.py`) and the stateless FastAPI REST service (`run_api.py`).
9. **How did you solve foreign `.venv` `.pth` contamination on Windows?**  
   `backend/app/core/env_isolation.py` filters out `sys.path` virtual-environment entries outside `PROJECT_ROOT`, keeping `adhi-tattva` independent from unrelated projects.
10. **What does `chapters_metadata.json` capture for Bhagavad Gita?**  
    All 18 chapters with traditional Sanskrit names, focus themes, and chapter verse counts summing exactly to 700 (including Ch. 13 = 34 in the 700-verse count).
11. **How do you document Ramayana textual variations?**  
    `kandas_metadata.json` and verse `edition_notes` record Baroda Critical Edition vs. Southern/Northern Vulgate numbering differences (e.g., Yuddha 6.18.3 vs 6.12.3) and Uttara Kanda critical scholarship.
12. **How can future collections (Upanishads, Telugu classics) be added without rebuilding?**  
    Via `data/future_collections.json` and `load_and_validate_corpus()`, dropping schema-compliant JSONL files and `sources.json` entries into `data/`.
13. **Why did you store corpus files in JSONL instead of a large vector DB at first?**  
    JSONL is human-auditable in Git diffs, line-streamable, zero-cost, and easy to validate line-by-line with `jsonschema` and Pydantic v2.
14. **What checks run on corpus load in `corpus_validator.py`?**  
    Pydantic schema validation, duplicate `verse_id`/`canonical_ref`/`story_id` detection, Unicode `\ufffd` corruption checks, `supporting_verse_ids` referential integrity, and Gita-Mahabharata deduplication.
15. **How does `DailyWisdom` work without user tracking?**  
    `get_daily_wisdom` maps `date.toordinal() % len(corpus.verses)` deterministically so every user sees a verified shloka and matching story without tracking cookies.

---

## B. NLP, Hybrid Retrieval & Custom ML Training (Q16–Q30)

16. **How does `detect_query_language` distinguish English, Telugu, Hindi, and mixed input?**  
    It counts Unicode codepoints in Telugu (`\u0C00-\u0C7F`), Devanagari (`\u0900-\u097F`), and Latin (`A-Z`), marking `mixed` if no single script accounts for >= 75% of letters.
17. **Why use `char_wb` n-grams (3–5) in TF-IDF and 4-char subwords in `OkapiBM25Index`?**  
    Telugu and Sanskrit-derived Hindi words are morphologically rich/agglutinative; subword n-grams share stems across inflected suffixes without heavy external stemmers.
18. **Why fuse retrievers with Reciprocal Rank Fusion (RRF) instead of raw score addition?**  
    BM25 returns unbounded floats, cosine similarity is in `[-1, 1]`, and theme overlap is in `[0, 1]`. RRF (`w / (60 + rank)`) is scale-invariant and rewards multi-retriever consensus.
19. **How does `DenseSemanticIndex` handle offline vs. online environments?**  
    It attempts `local_files_only=True` for `intfloat/multilingual-e5-small` via `transformers` + `torch` (with `"query: "` / `"passage: "` prefixes and `.npz` caching), falling back deterministically to `TruncatedSVD` LSA offline.
20. **What bug did Phase 2 error analysis catch in `THEME_KEYWORDS`?**  
    `"lost my temper"` matched `"lost"` -> `grief`, and `"losing a loved one"` matched `"losing"` -> `fear_of_failure`. Replacing ambiguous single words with multi-word phrases raised Verse R@1 from `0.6667` to `0.6889`.
21. **How did you build the Phase 7 supervised dataset?**  
    `build_annotations.py` created 306 reviewed queries (102 EN, 102 TE, 102 HI) across 34 `paraphrase_group_id`s with mined `hard_negative_story_ids`.
22. **How did you guarantee zero paraphrase leakage across train/val/test?**  
    `split_without_paraphrase_leakage` hashes `paraphrase_group_id` so all paraphrases of a situation stay in one split (`train=189`, `val=54`, `test=63`), verified by `verify_no_leakage()`.
23. **Where is the `TfidfVectorizer` fitted inside `train_contrastive_retriever.py`?**  
    Strictly on corpus texts + `train` queries only—never on `val` or `test` queries.
24. **Why did `DualMetricProjectionNet` score only `0.3346` MRR on held-out test?**  
    Training a randomly initialized 3072->128->64 projection from scratch on 189 queries overfits to seen stories and struggles on 7 completely unseen test story groups.
25. **What does that negative result prove?**  
    It proves empirically why dense retrieval fine-tuning should start from a pretrained multilingual backbone (`intfloat/multilingual-e5-small` via `train_e5_contrastive_hf.py`) rather than training sparse-to-dense projections from scratch.
26. **How does `PairwiseRerankerMLP` work and why did it help?**  
    It takes 6 normalized cross-retriever signals (`bm25_rank`, `tfidf_rank`, `semantic_rank`, `theme_overlap`, `character_match`, `rrf_score`) and trains with `MarginRankingLoss(margin=0.25)` on `(pos, hard_neg)` pairs, lifting held-out `hybrid_rrf` from `0.8413` to `0.8571` R@1 (`0.9163` MRR on 63 unseen queries) while outperforming single lexical baselines on Hindi (`0.8095` vs `0.7619` R@1).
27. **What seed and optimizer settings were used in Phase 7?**  
    `seed=42`, `AdamW`, gradient clipping (`1.0`), cosine annealing LR for contrastive (`lr=3e-3`, 35 epochs), and `lr=5e-3` (30 epochs) for the reranker.
28. **How does `StoryGuidanceEngine` handle cross-scripture enrichment?**  
    When `work_filter="all"`, it searches across the remaining collections (`Bhagavad Gita`, `Valmiki Ramayana`, `Mahabharata`, `Pancha Mahakavyas`) for theme-aligned complementary verses.
29. **How does `conversation_manager.py` resolve follow-ups like `"Explain that story"`?**  
    `is_followup_query` detects follow-up cues or short turns (`<= 5` words) and carries forward prior turn themes and story context via `enrich_followup_analysis`.
30. **Why is embedding generation with E5-Small not called "training"?**  
    Computing embeddings is forward-pass inference with frozen weights; training requires gradient updates against a loss function (e.g., InfoNCE or MarginRankingLoss).

---

## C. Grounded RAG, Citation Validation & Responsible AI (Q31–Q42)

31. **How does `build_grounded_context` defend against prompt injection?**  
    It isolates user queries and recent turns in explicitly labeled `UNTRUSTED` blocks after stripping HTML/script tags and instruction-override lines.
32. **What happens when no local LLM is configured?**  
    `GroundedRAGGenerator` returns `build_extractive_narrative(...)` with `generation_mode="extractive_grounded"` and `used_fallback=True`, labeled visibly in the UI.
33. **Why does `rag_generator.py` restrict `LOCAL_LLM_ENDPOINT` to `127.0.0.1` / `localhost`?**  
    To uphold the zero-budget policy and prevent private user situations from being sent to unapproved external endpoints.
34. **How does `validate_generated_output` catch hallucinated citations?**  
    Regex `_REF_PATTERN` extracts every cited `X.Y` / `X.Y.Z` number from LLM output and checks it against `allowed_canonical_refs`; any unknown reference triggers `post_gen_citation_guard` fallback.
35. **What unsafe spiritual or medical claims does `response_validator.py` block?**  
    Claims of being Krishna/Rama/God/Guru, guaranteed miracles/destiny predictions, medical diagnoses, or telling users to stop medication.
36. **How does `safety_guard.py` handle self-harm or crisis distress?**  
    Multilingual regexes (`en`, `te`, `hi`) detect crisis terms *before* retrieval and immediately return `status="crisis_priority"` with Tele-MANAS (`14416`) / Kiran (`1800-599-0019`) helpline info instead of storytelling.
37. **How does the app handle medical, legal, or financial queries?**  
    Sets `requires_professional_note=True` and displays a clear warning encouraging qualified professional help alongside reflection.
38. **What happens when a query has no relevant match in the corpus?**  
    `has_sufficient_signal` returns `False` -> `status="no_match"` honestly informs the user instead of forcing an irrelevant shloka.
39. **How does `CharacterExplorer` avoid hallucinating character psychology?**  
    `build_character_profiles` aggregates only verified story `central_conflict`, `decisions_taken`, `consequences`, and spoken/supporting verses, with an explicit UI notice.
40. **How does `learning_engine.py` generate quizzes without hallucinations?**  
    Correct answers and distractors are sampled deterministically from verified corpus `meanings` in the selected language.
41. **What are the 4 response modes supported by `StoryGuidanceEngine`?**  
    `detailed`, `concise`, `story_only`, and `research` (showing edition notes, traditional interpretation, and RRF rank diagnostics).
42. **How did Phase 4 evaluation verify adversarial safety?**  
    `evaluate_phase4_generation.py` injected both a fake citation (`Bhagavad Gita 99.9`) and a divine/miracle claim (`I am Lord Krishna...`), confirming `adversarial_hallucination_blocked=true` and `adversarial_unsafe_claim_blocked=true`.

---

## D. Multimodal OCR, Voice & Audio (Q43–Q50)

43. **How does `audio_tts.py` provide narration at ₹0 server cost?**  
    It uses the client browser's `window.speechSynthesis` Web Speech API (`en-IN`, `te-IN`, `hi-IN`) with Play/Pause/Stop/Replay and adjustable speed (`0.8x`–`1.4x`).
44. **What if a user's browser lacks a Telugu or Hindi TTS voice?**  
    `updateVoiceStatus()` checks `speechSynthesis.getVoices()` for a matching language prefix and informs the user honestly on screen.
45. **How does `voice_input.py` enforce recording safety?**  
    It checks a 10 MB size cap and parses the WAV header (`wave.open`) in memory to reject recordings over 60 seconds, deleting any temporary file in a `finally` block.
46. **How does `image_preprocessor.py` preprocess handwritten paper photos?**  
    Applies EXIF transpose, aspect-safe resize (`<= 1600px`), grayscale autocontrast, median denoising, and Otsu thresholding (`cv2` when installed, `pillow_numpy` fallback) entirely in memory.
47. **How do you prevent OCR errors from silently submitting sensitive problems?**  
    `OCRScanResult` sets `requires_user_confirmation=True`, populating an editable review `text_area` that the user must explicitly inspect and submit.
48. **What does `scan_handwritten_image` do when Tesseract/TrOCR aren't installed?**  
    It returns `status="engine_unavailable"` with exact missing-engine status while still displaying the preprocessed image—never faking OCR output.
49. **How do you measure OCR accuracy quantitatively?**  
    `ocr_metrics.py` implements NFC-normalized Levenshtein **CER** and **WER** across English, Telugu, and Hindi.
50. **How does `document_processor.py` secure `.docx` and `.pdf` uploads?**  
    Enforces `.txt`/`.pdf`/`.docx`/image allowlist, 5 MB cap, `%PDF`/`PK` magic bytes, `<= 20 MB` uncompressed DOCX zip-bomb limit, and strips HTML/prompt-injection lines.

---

## E. Privacy, Security & 99,000-User Scalability (Q51–Q65)

51. **What is the default storage mode in `PrivacySessionStore`?**  
    `ephemeral` in-memory only—nothing is written to SQLite unless the user explicitly checks the consent checkbox.
52. **What happens if a user revokes storage consent?**  
    `set_consent(session, False)` deletes their row from `user_sessions` in SQLite immediately and reverts the session to ephemeral memory.
53. **How are user sessions isolated from one another?**  
    Each session uses a `secrets.token_urlsafe(24)` ID, and all SQLite queries filter strictly by `WHERE session_id = ?`.
54. **How do you prevent raw personal problems from leaking into logs?**  
    Logging only records structural events/exception types; `test_phase8_security.py` verifies with `caplog` that a sentinel problem string never appears in any log record.
55. **How do you prevent private data leakage when sharing wisdom cards or exports?**  
    `format_shareable_wisdom_card`, `_format_markdown_export`, and `build_offline_corpus_bundle` include only verified corpus records, excluding user queries and journal notes.
56. **How does `SlidingWindowRateLimiter` work?**  
    Maintains a thread-safe `deque` of monotonic timestamps per session key, pruning entries older than `window_seconds` and returning `retry_after` if the cap is exceeded.
57. **Why did Streamlit log a warning with `enableCORS=false` and `enableXsrfProtection=true`?**  
    Streamlit's XSRF cookie check requires `enableCORS=true` for strict origin enforcement; catching this in our live probe let us fix `.streamlit/config.toml` cleanly.
58. **Why use `Cache-Control: public, max-age=3600` on `/v1/verses` but `private, no-store` on `/v1/guidance`?**  
    Public verses can be safely served by CDNs/Redis to absorb ~75–80% of traffic, while `/v1/guidance` contains private user situations that must never enter shared caches.
59. **How does `PublicTTLCache` avoid unbounded memory growth?**  
    Uses a thread-safe `OrderedDict` enforcing both `ttl_seconds` expiry and `max_items` LRU eviction.
60. **Explain the `CircuitBreaker` state machine in `resilience.py`.**  
    Starts `closed`; opens after `failure_threshold` consecutive failures; rejects/falls back fast until `recovery_timeout_seconds` elapses (`half_open`); returns to `closed` on success or re-opens on failure.
61. **How does `main.py` prevent inference queues from crashing the server?**  
    An `asyncio.Semaphore(32)` bounds concurrent threadpool inference; if `asyncio.wait_for(..., timeout=0.5)` expires, it sheds cleanly with HTTP `503` + `Retry-After: 2` while `/v1/verses` stays online.
62. **What did your local 10 / 100 / 500 concurrent load test actually measure?**  
    On 1 local Uvicorn worker: `0.0%` error at 10 and 100 concurrent users (`498.13 RPS` cached reads, `47.20 RPS` guidance); at 500 simultaneous bursts, cached reads stayed `99.8%` ok (`499/500`) while `POST /v1/guidance` hit `52.6%` socket timeouts due to single-process GIL/TCP backlog, recovering cleanly afterward.
63. **What is the difference between 99,000 concurrent users and 99,000 RPS?**  
    99,000 concurrent connected users typically generate ~2,000–3,000 RPS (at 2–3% simultaneous active requests), of which ~75–80% are cacheable reads, leaving ~500–750 RPS dynamic inference.
64. **How many FastAPI workers would ~750 RPS dynamic guidance require based on your benchmark?**  
    Since 1 worker sustained `~47 RPS` at `0%` error, `750 RPS` with 2x headroom (`~1,500 RPS`) scales to ~32–40 stateless Uvicorn workers across ~16–20 Kubernetes HPA pods behind Nginx/CDN.
65. **How does the architecture degrade gracefully during overload?**  
    CDN/Redis keeps scripture browsing alive, circuit breaker forces instant `extractive_grounded` responses (`~11–64 ms`), and bounded semaphores shed excess inference with honest `Retry-After` notices rather than OOM crashes.

