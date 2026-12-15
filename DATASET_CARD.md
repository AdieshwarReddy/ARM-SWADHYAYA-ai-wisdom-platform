# ADHI TATTVA — Dataset Card (Multi-Collection Corpus: All 18 Gita Chapters, 7 Kandas, Core Parvas, All 5 Mahakavyas)

**Dataset Version:** `0.3.4-corpus-mahakavya`  
**Last Verified:** 2026-12-15

## 1. Verified Corpus Composition

| Collection | File | Verified Verses | Structural Catalog | Category |
| --- | --- | ---: | --- | --- |
| Bhagavad Gita | `data/bhagavad_gita/gita_sample.jsonl` | 26 (all 18 Chapters: Ch. 1–18 + BG 9.26, 16.21) | 18 Chapters / 700 traditional verses (`chapters_metadata.json`) | `scripture` |
| Valmiki Ramayana | `data/ramayana/ramayana_sample.jsonl` | 8 (all 7 Kandas + Sita Sundara Kanda 5.21.3) | 7 Kandas with edition notes (`kandas_metadata.json`) | `itihasa` |
| Mahabharata | `data/mahabharata/mahabharata_sample.jsonl` | 10 (Adi, Vana/Yaksha, Udyoga/Vidura & Karna, Shanti, Anushasana Parvas) | 18 Parvas with Gita de-duplication (`parvas_metadata.json`) | `itihasa` |
| Sanskrit Pancha Mahakavyas | `data/pancha_mahakavyas/mahakavyas_sample.jsonl` | 7 (all 5 works + Raghuvamsha 1.7 & Kumarasambhava 5.86) | 5 Mahakavyas (`mahakavyas_metadata.json`) | `classical_mahakavya` |
| Authentic Stories | `data/stories/stories_sample.jsonl` | 23 structured episodes (every work, all 12 core characters & all 23 Section 3 themes) | Linked to verified `supporting_verse_ids` across EN/TE/HI | Multi-work |
| Retrieval Annotations | `data/annotations/retrieval_annotations_v1.jsonl` | 306 reviewed queries | 34 paraphrase groups (102 EN / 102 TE / 102 HI) + hard negatives | Evaluation & Training |

## 2. Structural & Ethical Safeguards

1. **Clear Distinction of Authority:** `work_category` strictly separates `scripture` and `itihasa` from `classical_mahakavya` (literary epics evaluated for *rasa*, *alankara*, and ethical reflection).
2. **Bhagavad Gita–Mahabharata De-Duplication:** Bhagavad Gita records carry `parent_work_ref: "Mahabharata, Bhishma Parva"`. Both `ml/preprocessing/corpus_ingestor.py` and `corpus_validator.py` reject duplicate Gita verses during Mahabharata ingestion using normalized Sanskrit fingerprints.
3. **Edition Transparency:** `kandas_metadata.json` and verse `edition_notes` explicitly document Baroda Critical Edition vs. Vulgate numbering variations and scholarly discussion around Bala/Uttara Kanda strata.
4. **License-Enforced Ingestion (`parse_sarit_tei_xml`):** Rejects TEI-XML files lacking an explicit open license (`CC-BY`, `CC-BY-SA`, `Public Domain`, `CC0`) and labels unreviewed bulk extracts as `unverified_draft` so they cannot surface as verified citations until reviewed.
5. **Future Expansion (`data/future_collections.json`):** Prepared manifest for Vedas, Upanishads, Brahma Sutras, Yoga Sutras, Ashtavakra Gita, Vivekachudamani, Telugu classics, and permission-gated Swadhyay teachings (`blocked_requires_explicit_license`).

## 3. Honest Coverage Limitation

- The verified JSONL corpus now holds **51 verified verses** (spanning **all 18 Bhagavad Gita chapters**, **all 7 Valmiki Ramayana Kandas**, **Mahabharata** across Adi/Vana/Udyoga/Shanti/Anushasana Parvas, and **all 5 Sanskrit Pancha Mahakavyas**), **23 verified stories** (every collection & Mahakavya represented with dedicated episodes, **all 12 featured Section 16 characters**, and **all 23 Section 3 life-situation themes**), and **306 reviewed multilingual annotations** (`102` EN / `102` TE / `102` HI). Complete verse-by-verse bulk import (all 700 Gita verses, ~24,000 Ramayana verses, ~100,000 Mahabharata verses) is supported structurally and procedurally via `ml/preprocessing/corpus_ingestor.py` and `scripts/ingest_corpus.py` (with automated license checks and Gita-Mahabharata deduplication exporting `unverified_draft` JSONL files) once verified open-license bulk sources are downloaded and reviewed.
