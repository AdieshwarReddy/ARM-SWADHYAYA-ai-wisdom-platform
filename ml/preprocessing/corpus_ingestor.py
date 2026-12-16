"""License-aware SARIT TEI-XML parser and Mahabharata-Gita deduplication pipeline."""

from __future__ import annotations

import re
import unicodedata
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Iterable

from backend.app.database.schemas import VerseRecord

_TEI_NS = {"tei": "http://www.tei-c.org/ns/1.0"}
_ALLOWED_OPEN_LICENSES = ("cc-by", "cc by", "public domain", "cc0")
_RESTRICTED_LICENSE_RE = re.compile(
    r"(non[- ]?commercial|\bby[- ]?nc\b|nc[- ]?sa|nc[- ]?nd|\bno[- ]?derivatives\b|all rights reserved)",
    re.IGNORECASE,
)


@dataclass
class IngestionReport:
    """Summary of a bulk ingestion or deduplication pass."""

    accepted_count: int = 0
    skipped_duplicates: list[str] = field(default_factory=list)
    rejected_license: list[str] = field(default_factory=list)
    records: list[dict] = field(default_factory=list)


def normalize_sanskrit_fingerprint(text: str) -> str:
    """Create a canonical punctuation-stripped NFC fingerprint for deduplication."""
    nfc = unicodedata.normalize("NFC", text or "").lower()
    # Strip dandas, verse numerals, and whitespace so Gita vs Mahabharata matches cleanly.
    cleaned = re.sub(r"[।॥\d\-–—\s\.,;:'\"|]+", "", nfc)
    return cleaned


def deduplicate_against_gita(
    gita_verses: Iterable[VerseRecord],
    candidate_records: Iterable[dict],
) -> IngestionReport:
    """Skip candidate Mahabharata verses that duplicate already-canonical Bhagavad Gita verses."""
    gita_prints = {
        normalize_sanskrit_fingerprint(v.sanskrit_devanagari) for v in gita_verses
    }
    report = IngestionReport()
    for rec in candidate_records:
        fp = normalize_sanskrit_fingerprint(rec.get("sanskrit_devanagari", ""))
        if rec.get("work") == "Mahabharata" and fp and fp in gita_prints:
            report.skipped_duplicates.append(rec.get("verse_id", rec.get("canonical_ref", "unknown")))
            continue
        report.records.append(rec)
        report.accepted_count += 1
    return report


def parse_sarit_tei_xml(
    xml_content: str,
    work_id_prefix: str,
    work_name: str,
    work_category: str = "classical_mahakavya",
    source_url: str = "https://github.com/sarit/SARIT-corpus",
) -> IngestionReport:
    """Parse a SARIT TEI-XML string only if an open redistributable license is declared in teiHeader."""
    root = ET.fromstring(xml_content)
    report = IngestionReport()

    # Check license in <teiHeader>
    licence_el = root.find(".//tei:availability/tei:licence", _TEI_NS)
    if licence_el is None:
        licence_el = root.find(".//availability/licence")
    licence_text = "".join(licence_el.itertext()).strip() if licence_el is not None else ""
    lowered_licence = licence_text.lower()
    if _RESTRICTED_LICENSE_RE.search(lowered_licence) or not any(
        tok in lowered_licence for tok in _ALLOWED_OPEN_LICENSES
    ):
        report.rejected_license.append(
            f"{work_name}: missing or non-open TEI licence ('{licence_text or 'none'}')"
        )
        return report

    author_el = root.find(".//tei:titleStmt/tei:author", _TEI_NS)
    if author_el is None:
        author_el = root.find(".//titleStmt/author")
    author = "".join(author_el.itertext()).strip() if author_el is not None else "Classical Author"

    # Extract stanzas (<lg>) across <div> sargas/chapters
    stanzas = root.findall(".//tei:text//tei:lg", _TEI_NS)
    if not stanzas:
        stanzas = root.findall(".//text//lg")

    for idx, lg in enumerate(stanzas, start=1):
        lines = [
            "".join(line.itertext()).strip()
            for line in (lg.findall("tei:l", _TEI_NS) or lg.findall("l"))
        ]
        verse_text = "\n".join(line for line in lines if line)
        if not verse_text:
            continue
        sarga_num = lg.attrib.get("n", str(idx))
        verse_id = f"{work_id_prefix}_{idx:04d}"
        record = {
            "verse_id": verse_id,
            "work": work_name,
            "work_category": work_category,
            "author_or_tradition": author,
            "edition": "SARIT TEI-XML",
            "edition_notes": None,
            "section_type": "Sarga",
            "section_number": sarga_num,
            "section_name": f"{work_name} {sarga_num}",
            "verse_number": str(idx),
            "canonical_ref": f"{work_name} {sarga_num}.{idx}",
            "speaker": author,
            "parent_work_ref": None,
            "sanskrit_devanagari": verse_text,
            "transliteration_iast": "[Pending IAST transliteration]",
            "translations": {"en_public_domain": "[Pending verified translation]"},
            "translator": "Pending verification",
            "meanings": {
                "en": "[Pending reviewed English summary]",
                "te": "[Pending reviewed Telugu summary]",
                "hi": "[Pending reviewed Hindi summary]",
            },
            "philosophical_context": {"en": "", "te": "", "hi": ""},
            "practical_application": {"en": "", "te": "", "hi": ""},
            "themes": ["spiritual_confusion"],
            "related_story_ids": [],
            "source_id": "ref_sarit_tei",
            "source_url": source_url,
            "license": licence_text,
            "retrieval_date": "2026-12-15",
            "verification_status": "unverified_draft",
            "reviewer": "Automated SARIT Ingestor (Unreviewed Draft)",
            "dataset_version": "0.2.0-phase3",
        }
        report.records.append(record)
        report.accepted_count += 1

    return report

