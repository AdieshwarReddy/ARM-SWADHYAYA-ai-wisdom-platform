"""Tests for Phase 3 multi-collection corpus, catalogs, deduplication, and TEI ingestion."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema

from backend.app.core.config import CONFIG
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus
from ml.preprocessing.corpus_ingestor import (
    deduplicate_against_gita,
    parse_sarit_tei_xml,
)


def test_all_four_collections_and_stories_match_json_schemas() -> None:
    s_schema = json.loads(
        (CONFIG.data_dir / "schemas" / "scripture_schema.json").read_text(encoding="utf-8")
    )
    st_schema = json.loads(
        (CONFIG.data_dir / "schemas" / "story_schema.json").read_text(encoding="utf-8")
    )

    verse_files = [
        CONFIG.gita_path,
        CONFIG.ramayana_path,
        CONFIG.mahabharata_path,
        CONFIG.mahakavyas_path,
    ]
    for vf in verse_files:
        for line in vf.read_text(encoding="utf-8").splitlines():
            if line.strip():
                jsonschema.validate(json.loads(line), s_schema)

    for line in CONFIG.stories_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            jsonschema.validate(json.loads(line), st_schema)


def test_structural_catalogs_cover_all_required_sections() -> None:
    gita_meta = json.loads(
        (CONFIG.data_dir / "bhagavad_gita" / "chapters_metadata.json").read_text(encoding="utf-8")
    )
    assert len(gita_meta["chapters"]) == 18
    assert sum(c["verse_count"] for c in gita_meta["chapters"]) == 700

    ram_meta = json.loads(
        (CONFIG.data_dir / "ramayana" / "kandas_metadata.json").read_text(encoding="utf-8")
    )
    assert len(ram_meta["kandas"]) == 7

    mb_meta = json.loads(
        (CONFIG.data_dir / "mahabharata" / "parvas_metadata.json").read_text(encoding="utf-8")
    )
    assert len(mb_meta["parvas"]) == 18

    kavya_meta = json.loads(
        (CONFIG.data_dir / "pancha_mahakavyas" / "mahakavyas_metadata.json").read_text(
            encoding="utf-8"
        )
    )
    assert len(kavya_meta["works"]) == 5


def test_gita_mahabharata_deduplication_prevents_duplicate_records(tmp_path: Path) -> None:
    corpus = load_and_validate_corpus()
    gita_verses = [v for v in corpus.verses if v.work == "Bhagavad Gita"]

    # Simulate an accidental Mahabharata Bhishma Parva import of BG 2.47
    bg_247 = next(v for v in gita_verses if v.verse_id == "bg_02_047").model_dump()
    dup_mb = {
        **bg_247,
        "verse_id": "mb_06_026_047",
        "work": "Mahabharata",
        "canonical_ref": "Mahabharata 6.26.47",
    }
    dedup_res = deduplicate_against_gita(gita_verses, [dup_mb])
    assert dedup_res.accepted_count == 0
    assert dedup_res.skipped_duplicates == ["mb_06_026_047"]

    # Also verify corpus_validator rejects it directly
    dup_file = tmp_path / "dup_mb.jsonl"
    dup_file.write_text(json.dumps(dup_mb) + "\n", encoding="utf-8")
    bad_corpus = load_and_validate_corpus(
        verse_paths=[CONFIG.gita_path, dup_file],
        stories_path=CONFIG.stories_path,
    )
    assert not bad_corpus.report.is_valid
    assert any("Duplicate Bhagavad Gita verse" in e for e in bad_corpus.report.errors)


def test_sarit_tei_xml_enforces_open_license_and_unverified_status() -> None:
    open_tei = """<?xml version="1.0" encoding="UTF-8"?>
    <TEI xmlns="http://www.tei-c.org/ns/1.0">
      <teiHeader>
        <fileDesc>
          <titleStmt><title>Raghuvamsha</title><author>Kalidasa</author></titleStmt>
          <publicationStmt>
            <availability><licence>Creative Commons Attribution-ShareAlike (CC-BY-SA)</licence></availability>
          </publicationStmt>
        </fileDesc>
      </teiHeader>
      <text><body><lg n="1"><l>वागर्थाविव सम्पृक्तौ</l><l>जगतः पितरौ वन्दे</l></lg></body></text>
    </TEI>"""
    res = parse_sarit_tei_xml(open_tei, "km_ragh", "Raghuvamsha")
    assert res.accepted_count == 1
    assert res.records[0]["verification_status"] == "unverified_draft"

    restricted_tei = open_tei.replace(
        "Creative Commons Attribution-ShareAlike (CC-BY-SA)",
        "All Rights Reserved - Commercial Prohibited",
    )
    rejected = parse_sarit_tei_xml(restricted_tei, "km_ragh", "Raghuvamsha")
    assert rejected.accepted_count == 0
    assert len(rejected.rejected_license) == 1

    nc_tei = open_tei.replace(
        "Creative Commons Attribution-ShareAlike (CC-BY-SA)",
        "Creative Commons CC-BY-NC-4.0 Non-Commercial",
    )
    rejected_nc = parse_sarit_tei_xml(nc_tei, "km_ragh", "Raghuvamsha")
    assert rejected_nc.accepted_count == 0
    assert len(rejected_nc.rejected_license) == 1


def test_cross_collection_filters_for_mahabharata_and_mahakavyas() -> None:
    engine = StoryGuidanceEngine(load_and_validate_corpus())

    mb_resp = engine.answer_problem(
        "I am overwhelmed by multiplying worries and ethical dilemmas.",
        work_filter="Mahabharata",
    )
    assert mb_resp.status == "ok"
    assert mb_resp.primary_story is not None
    assert mb_resp.primary_story.story.source_work == "Mahabharata"

    kavya_resp = engine.answer_problem(
        "Should I rush into a big career decision or think deliberately first?",
        work_filter="Pancha Mahakavyas",
    )
    assert kavya_resp.status == "ok"
    assert kavya_resp.primary_story is not None
    assert kavya_resp.supporting_verses[0].work_category == "classical_mahakavya"


def test_ingest_corpus_cli_enforces_licenses_and_deduplication(tmp_path: Path) -> None:
    from scripts.ingest_corpus import ingest_tei_file

    bg_247_line = "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन ।</l><l>मा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि ॥"
    mb_tei = f"""<?xml version="1.0" encoding="UTF-8"?>
    <TEI xmlns="http://www.tei-c.org/ns/1.0">
      <teiHeader>
        <fileDesc>
          <titleStmt><title>Mahabharata Bhishma Parva</title><author>Vyasa</author></titleStmt>
          <publicationStmt><availability><licence>CC-BY-4.0</licence></availability></publicationStmt>
        </fileDesc>
      </teiHeader>
      <text><body>
        <lg n="26"><l>{bg_247_line}</l></lg>
        <lg n="58"><l>उत्थानेनामृतं लब्धमुत्थानेनासुरा हताः</l></lg>
      </body></text>
    </TEI>"""
    xml_path = tmp_path / "mb_sample.xml"
    xml_path.write_text(mb_tei, encoding="utf-8")
    out_path = tmp_path / "draft.jsonl"

    res = ingest_tei_file(
        input_xml=xml_path,
        work_name="Mahabharata",
        prefix="mb_draft",
        work_category="itihasa",
        output_jsonl=out_path,
        dry_run=False,
    )
    assert res["status"] == "ok"
    assert res["verification_status"] == "unverified_draft"
    assert res["accepted_count"] == 1
    assert len(res["skipped_duplicates"]) == 1
    assert out_path.exists()

    # Non-open license must be rejected cleanly
    bad_xml = tmp_path / "restricted.xml"
    bad_xml.write_text(mb_tei.replace("CC-BY-4.0", "Proprietary Restricted"), encoding="utf-8")
    rej = ingest_tei_file(bad_xml, "Mahabharata", "mb_bad", dry_run=True)
    assert rej["status"] == "rejected_license"
    assert rej["accepted_count"] == 0

