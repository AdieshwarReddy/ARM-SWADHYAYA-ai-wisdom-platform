"""Standalone CLI verifying corpus schemas, completeness, characters, themes, and Knowledge Graph."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

from backend.app.personalization.character_explorer import build_character_profiles
from backend.app.personalization.knowledge_graph import build_knowledge_graph
from backend.app.retrieval.phase1_retriever import THEME_KEYWORDS
from backend.app.validation.corpus_validator import load_and_validate_corpus


def run_audit() -> dict:
    corpus = load_and_validate_corpus()
    gita_chapters = sorted({int(v.section_number) for v in corpus.verses if v.work == "Bhagavad Gita"})
    ramayana_kandas = sorted(
        {v.section_number.split(".")[0] for v in corpus.verses if v.work == "Valmiki Ramayana"}
    )
    mahakavyas = sorted({v.work for v in corpus.verses if v.work_category == "classical_mahakavya"})

    profiles = build_character_profiles(corpus)
    required_chars = [
        "Krishna", "Rama", "Arjuna", "Sita", "Hanuman", "Lakshmana",
        "Bhishma", "Vidura", "Karna", "Draupadi", "Nala", "Damayanti",
    ]
    missing_chars = [c for c in required_chars if c not in profiles]

    theme_counts = Counter(t for s in corpus.stories for t in s.themes)
    missing_themes = [t for t in THEME_KEYWORDS if theme_counts[t] < 1]

    kg = build_knowledge_graph(corpus)
    dangling_edges = [
        e for e in kg.edges if e.source not in kg.nodes or e.target not in kg.nodes
    ]

    sources_path = PROJECT_ROOT / "data" / "sources.json"
    sources_map = {
        s["source_id"]: s
        for s in json.loads(sources_path.read_text(encoding="utf-8")).get("sources", [])
    }
    missing_source_ids = sorted({v.verse_id for v in corpus.verses if v.source_id not in sources_map})
    disallowed_source_ids = sorted(
        {
            v.verse_id
            for v in corpus.verses
            if v.source_id in sources_map and not sources_map[v.source_id].get("redistribution_permitted")
        }
    )

    summary = {
        "corpus_valid": corpus.report.is_valid,
        "errors": corpus.report.errors,
        "verse_count": corpus.report.verse_count,
        "story_count": corpus.report.story_count,
        "gita_chapters_covered": len(gita_chapters),
        "ramayana_kandas_covered": len(ramayana_kandas),
        "mahakavyas_covered": mahakavyas,
        "missing_required_characters": missing_chars,
        "missing_section3_themes": missing_themes,
        "knowledge_graph": kg.summary(),
        "dangling_edges": len(dangling_edges),
        "missing_source_ids": missing_source_ids,
        "disallowed_source_ids": disallowed_source_ids,
    }
    return summary


if __name__ == "__main__":
    report = run_audit()
    print(json.dumps(report, indent=2))
    failed = (
        not report["corpus_valid"]
        or report["gita_chapters_covered"] != 18
        or report["ramayana_kandas_covered"] != 7
        or len(report["mahakavyas_covered"]) != 5
        or len(report["missing_required_characters"]) > 0
        or len(report["missing_section3_themes"]) > 0
        or report["dangling_edges"] > 0
        or len(report["missing_source_ids"]) > 0
        or len(report["disallowed_source_ids"]) > 0
    )
    raise SystemExit(1 if failed else 0)

