"""License-enforced CLI for bulk SARIT TEI-XML ingestion and Mahabharata-Gita deduplication.

Usage example:
    python scripts/ingest_corpus.py --input-xml data/raw/sample.xml --work-name "Raghuvamsha" --prefix km_ragh_draft --dry-run
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

from backend.app.validation.corpus_validator import load_and_validate_corpus
from ml.preprocessing.corpus_ingestor import (
    deduplicate_against_gita,
    parse_sarit_tei_xml,
)


def ingest_tei_file(
    input_xml: Path,
    work_name: str,
    prefix: str,
    work_category: str = "classical_mahakavya",
    output_jsonl: Path | None = None,
    dry_run: bool = False,
) -> dict:
    """Parse TEI-XML with strict open-license check, Gita deduplication, and draft output."""
    if not input_xml.exists():
        raise FileNotFoundError(f"Input TEI-XML not found: {input_xml}")

    xml_text = input_xml.read_text(encoding="utf-8")
    parsed = parse_sarit_tei_xml(
        xml_content=xml_text,
        work_id_prefix=prefix,
        work_name=work_name,
        work_category=work_category,
    )
    if parsed.rejected_license:
        return {
            "status": "rejected_license",
            "rejected_license": parsed.rejected_license,
            "accepted_count": 0,
            "skipped_duplicates": [],
            "output_path": None,
        }

    corpus = load_and_validate_corpus()
    gita_verses = [v for v in corpus.verses if v.work == "Bhagavad Gita"]
    dedup = deduplicate_against_gita(gita_verses, parsed.records)

    out_path = output_jsonl or (
        PROJECT_ROOT / "data" / "processed" / f"{prefix}_unverified_draft.jsonl"
    )
    if not dry_run and dedup.records:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in dedup.records) + "\n",
            encoding="utf-8",
        )

    return {
        "status": "ok",
        "work_name": work_name,
        "verification_status": "unverified_draft",
        "accepted_count": dedup.accepted_count,
        "skipped_duplicates": dedup.skipped_duplicates,
        "rejected_license": parsed.rejected_license,
        "dry_run": dry_run,
        "output_path": None if dry_run else str(out_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="License-gated TEI-XML bulk ingestion CLI.")
    parser.add_argument("--input-xml", type=Path, required=True)
    parser.add_argument("--work-name", required=True)
    parser.add_argument("--prefix", required=True)
    parser.add_argument(
        "--category",
        default="classical_mahakavya",
        choices=["scripture", "itihasa", "classical_mahakavya", "philosophy"],
    )
    parser.add_argument("--output-jsonl", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    result = ingest_tei_file(
        input_xml=args.input_xml,
        work_name=args.work_name,
        prefix=args.prefix,
        work_category=args.category,
        output_jsonl=args.output_jsonl,
        dry_run=args.dry_run,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["status"] != "ok" else 0


if __name__ == "__main__":
    raise SystemExit(main())

