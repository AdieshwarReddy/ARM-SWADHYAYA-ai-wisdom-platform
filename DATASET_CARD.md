# ADHI TATTVA — Dataset Card (Phase 3 Multi-Collection Corpus)

**Dataset Version:** `0.2.0-phase3`  
**Last Verified:** 2026-12-15

## 1. Verified Corpus Composition

| Collection | File | Verified Verses | Structural Catalog | Category |
| --- | --- | ---: | --- | --- |
| Bhagavad Gita | `data/bhagavad_gita/gita_sample.jsonl` | 11 | 18 Chapters / 700 traditional verses (`chapters_metadata.json`) | `scripture` |
| Valmiki Ramayana | `data/ramayana/ramayana_sample.jsonl` | 7 (all 7 Kandas) | 7 Kandas with edition notes (`kandas_metadata.json`) | `itihasa` |
| Mahabharata | `data/mahabharata/mahabharata_sample.jsonl` | 4 | 18 Parvas with Gita de-duplication (`parvas_metadata.json`) | `itihasa` |
| Sanskrit Pancha Mahakavyas | `data/pancha_mahakavyas/mahakavyas_sample.jsonl` | 5 (all 5 works) | 5 Mahakavyas (`mahakavyas_metadata.json`) | `classical_mahakavya` |
| Authentic Stories | `data/stories/stories_sample.jsonl` | 14 structured episodes | Linked to verified `supporting_verse_ids` across EN/TE/HI | Multi-work |

## 2. Structural & Ethical Safeguards

1. **Clear Distinction of Authority:** `work_category` strictly separates `scripture` and `itihasa` from `classical_mahakavya` (literary epics evaluated for *rasa*, *alankara*, and ethical reflection).
2. **Bhagavad Gita–Mahabharata De-Duplication:** Bhagavad Gita records carry `parent_work_ref: "Mahabharata, Bhishma Parva"`. Both `ml/preprocessing/corpus_ingestor.py` and `corpus_validator.py` reject duplicate Gita verses during Mahabharata ingestion using normalized Sanskrit fingerprints.
3. **Edition Transparency:** `kandas_metadata.json` and verse `edition_notes` explicitly document Baroda Critical Edition vs. Vulgate numbering variations and scholarly discussion around Bala/Uttara Kanda strata.
4. **License-Enforced Ingestion (`parse_sarit_tei_xml`):** Rejects TEI-XML files lacking an explicit open license (`CC-BY`, `CC-BY-SA`, `Public Domain`, `CC0`) and labels unreviewed bulk extracts as `unverified_draft` so they cannot surface as verified citations until reviewed.
5. **Future Expansion (`data/future_collections.json`):** Prepared manifest for Vedas, Upanishads, Brahma Sutras, Yoga Sutras, Ashtavakra Gita, Vivekachudamani, Telugu classics, and permission-gated Swadhyay teachings (`blocked_requires_explicit_license`).

## 3. Honest Coverage Limitation

- The JSONL files currently hold **27 verified verses** and **14 verified stories** spanning all four major pillars and all 7 Ramayana Kandas / 5 Pancha Mahakavyas. Complete verse-by-verse bulk import (all 700 Gita verses, ~24,000 Ramayana verses, ~100,000 Mahabharata verses) is supported structurally and procedurally via `ml/preprocessing/corpus_ingestor.py` once verified open-license bulk sources are downloaded and reviewed.
