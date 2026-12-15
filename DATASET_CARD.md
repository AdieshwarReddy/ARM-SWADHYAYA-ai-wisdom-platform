# ADHI TATTVA — Dataset Card (Phase 1 Seed Corpus)

**Dataset Version:** `0.1.0-phase1`  
**Last Verified:** 2026-12-15

## 1. Composition

| Collection | File | Record Count | Status |
| --- | --- | --- | --- |
| Bhagavad Gita (Seed) | `data/bhagavad_gita/gita_sample.jsonl` | 8 verses (Chapters 2, 6, 18) | `verified_public_domain` / `reviewed_phase1_seed` |
| Valmiki Ramayana (Seed) | `data/ramayana/ramayana_sample.jsonl` | 4 verses (Ayodhya, Aranya, Kishkindha, Sundara Kandas) | `reviewed_phase1_seed` |
| Authentic Story Episodes | `data/stories/stories_sample.jsonl` | 7 structured stories | `reviewed_phase1_seed` |

## 2. Provenance & Separation of Layers

1. **Original Sanskrit (`sanskrit_devanagari`) & IAST (`transliteration_iast`):** Public Domain ancient root text. Preserved separately and never modified at inference time.
2. **Public-Domain Historical Translations (`translations.en_public_domain`):**
   - K. T. Telang (1882, *Sacred Books of the East*, Vol. 8) for Bhagavad Gita 2.47, 2.48, 2.62, 2.63, 6.5, 6.35.
   - ADHI TATTVA literal English renderings from Public Domain Sanskrit for Bhagavad Gita 2.7, 18.63, and the 4 Ramayana verses.
3. **Multilingual Meanings, Practical Guidance, and Story Narratives (`meanings`, `summary`, `practical_actions`, `reflection_question`):** Authored for ADHI TATTVA in English, Telugu (`తెలుగు`), and Hindi (`हिन्दी`) under `CC-BY-4.0`.
4. **Cross-Reference Handling:** Bhagavad Gita records carry `parent_work_ref` pointing to `Mahabharata, Bhishma Parva` so future Phase 3 Mahabharata ingestion will link rather than duplicate verses.

## 3. Automated Validation Rules (`corpus_validator.py`)

- JSON Schema & Pydantic v2 validation for every verse and story record.
- Rejection of duplicate `verse_id`, `canonical_ref`, and `story_id`.
- Detection of corrupt Unicode replacement characters (`\ufffd`).
- Verification that every `supporting_verse_ids` entry in `stories_sample.jsonl` resolves to an existing verified verse.
- Exclusion of any record marked `unverified_draft`.

## 4. Known Phase 1 Limitations

- This is a **seed corpus** (12 verses, 7 stories) designed to prove end-to-end schema integrity, retrieval, citation validation, and multilingual UI before Phase 3 full-corpus ingestion.
- It does not yet cover all 700 Gita verses, full Valmiki Ramayana Kandas, Mahabharata Parvas, or Pancha Mahakavyas.
- Telugu and Hindi explanations are project-authored seed texts and should undergo native scholarly review as the corpus scales.

