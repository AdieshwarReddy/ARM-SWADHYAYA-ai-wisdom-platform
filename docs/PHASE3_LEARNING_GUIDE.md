# ADHI TATTVA — Phase 3 Technical Learning & Interview Guide

## 1. What We Built in Phase 3

1. **Four-Pillar Multi-Collection Corpus & Structural Catalogs:**
   - **Bhagavad Gita** (18-chapter catalog summing to 700 traditional verses + 11 verified representative verses)
   - **Valmiki Ramayana** (all 7 Kandas represented in `ramayana_sample.jsonl` + edition-controversy metadata in `kandas_metadata.json`)
   - **Mahabharata** (all 18 Parvas cataloged + Yaksha Prashna, Vidura Niti, and Bhishma's Anushasana teachings)
   - **Sanskrit Pancha Mahakavyas** (all 5 works: *Raghuvamsha*, *Kumarasambhava*, *Kiratarjuniya*, *Shishupala Vadha*, *Naishadha Charita*)
2. **Mahabharata–Bhagavad Gita De-Duplication (`corpus_ingestor.py` & `corpus_validator.py`):** Uses Unicode NFC normalization + punctuation/danda stripping (`normalize_sanskrit_fingerprint`) to catch duplicate Gita verses inside Mahabharata imports while preserving `parent_work_ref` links.
3. **License-Gated SARIT TEI-XML Parser (`parse_sarit_tei_xml`):** Inspects `<teiHeader><availability><licence>` before ingesting stanzas and forces `verification_status="unverified_draft"` until human review.
4. **Cross-Collection Retrieval & UI Separation:** Allows filtering across all 4 collections and tags `classical_mahakavya` separately from `scripture` / `itihasa`.

## 2. Interview Talking Points

- **How do you prevent Bhagavad Gita duplication inside the Mahabharata?** Canonical single-source storage in `bhagavad_gita/` with `parent_work_ref` metadata plus automated Sanskrit fingerprint de-duplication in both the ingestor and startup validator.
- **How do you prevent unreviewed scraped text from leaking into citations?** Two-stage gate: `parse_sarit_tei_xml` assigns `unverified_draft`, and `load_and_validate_corpus` excludes `unverified_draft` records from the active index.

## 3. Hands-On Exercise

1. Write a small sample SARIT TEI-XML file with a `<licence>CC-BY-4.0</licence>` header and run `parse_sarit_tei_xml` in Python to inspect the generated `unverified_draft` records.
2. Add a verse from Mahabharata Shanti Parva to `data/mahabharata/mahabharata_sample.jsonl` and confirm `python -m pytest -v` passes schema and deduplication checks.

