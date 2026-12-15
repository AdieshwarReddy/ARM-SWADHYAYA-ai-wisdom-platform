"""Loads, validates, and serves verified scripture verses and story records."""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional

from backend.app.core.config import CONFIG
from backend.app.database.schemas import StoryRecord, VerseRecord
from ml.preprocessing.corpus_ingestor import normalize_sanskrit_fingerprint


@dataclass
class ValidationReport:
    """Summary of automated corpus quality and integrity checks."""

    verse_count: int = 0
    story_count: int = 0
    counts_by_category: dict[str, int] = field(default_factory=dict)
    counts_by_work: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


class VerifiedCorpus:
    """In-memory validated store of verses and stories with citation lookup."""

    def __init__(
        self,
        verses: list[VerseRecord],
        stories: list[StoryRecord],
        report: ValidationReport,
    ) -> None:
        self.verses = verses
        self.stories = stories
        self.report = report
        self.verses_by_id: dict[str, VerseRecord] = {v.verse_id: v for v in verses}
        self.stories_by_id: dict[str, StoryRecord] = {s.story_id: s for s in stories}

    def get_verse(self, verse_id: str) -> Optional[VerseRecord]:
        return self.verses_by_id.get(verse_id)

    def get_story(self, story_id: str) -> Optional[StoryRecord]:
        return self.stories_by_id.get(story_id)

    def validate_response_citations(
        self, story_id: Optional[str], verse_ids: Iterable[str]
    ) -> bool:
        """Ensure every referenced story and verse exists in the verified corpus."""
        if story_id is not None and story_id not in self.stories_by_id:
            return False
        return all(vid in self.verses_by_id for vid in verse_ids)


def _read_jsonl(path: Path) -> list[dict]:
    records: list[dict] = []
    if not path.exists():
        return records
    with path.open("r", encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                records.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Malformed JSON in {path.name} line {line_no}: {exc}") from exc
    return records


def _has_corrupt_unicode(text: str) -> bool:
    if "\ufffd" in text:
        return True
    normalized = unicodedata.normalize("NFC", text)
    return "\ufffd" in normalized


def load_and_validate_corpus(
    verse_paths: Optional[list[Path]] = None,
    stories_path: Optional[Path] = None,
) -> VerifiedCorpus:
    """Load verse and story JSONL files and run integrity & deduplication checks."""
    v_paths = verse_paths or [
        CONFIG.gita_path,
        CONFIG.ramayana_path,
        CONFIG.mahabharata_path,
        CONFIG.mahakavyas_path,
    ]
    s_path = stories_path or CONFIG.stories_path

    report = ValidationReport()
    verses: list[VerseRecord] = []
    stories: list[StoryRecord] = []
    seen_verse_ids: set[str] = set()
    seen_canonical_refs: set[str] = set()
    seen_story_ids: set[str] = set()
    gita_fingerprints: set[str] = set()

    for path in v_paths:
        if not path.exists():
            report.errors.append(f"Missing verse corpus file: {path}")
            continue
        for raw in _read_jsonl(path):
            verse = VerseRecord.model_validate(raw)
            if verse.verse_id in seen_verse_ids:
                report.errors.append(f"Duplicate verse_id detected: {verse.verse_id}")
                continue
            if verse.canonical_ref in seen_canonical_refs:
                report.errors.append(
                    f"Duplicate canonical_ref detected: {verse.canonical_ref}"
                )
                continue
            if _has_corrupt_unicode(verse.sanskrit_devanagari) or _has_corrupt_unicode(
                verse.transliteration_iast
            ):
                report.errors.append(f"Unicode corruption in verse: {verse.verse_id}")
                continue
            if verse.verification_status == "unverified_draft":
                report.warnings.append(f"Unverified draft verse excluded: {verse.verse_id}")
                continue

            fp = normalize_sanskrit_fingerprint(verse.sanskrit_devanagari)
            if verse.work == "Bhagavad Gita":
                gita_fingerprints.add(fp)
            elif verse.work == "Mahabharata" and fp in gita_fingerprints:
                report.errors.append(
                    f"Duplicate Bhagavad Gita verse inside Mahabharata: {verse.verse_id}"
                )
                continue

            seen_verse_ids.add(verse.verse_id)
            seen_canonical_refs.add(verse.canonical_ref)
            verses.append(verse)
            report.counts_by_category[verse.work_category] = (
                report.counts_by_category.get(verse.work_category, 0) + 1
            )
            report.counts_by_work[verse.work] = (
                report.counts_by_work.get(verse.work, 0) + 1
            )

    if not s_path.exists():
        report.errors.append(f"Missing story corpus file: {s_path}")
    else:
        for raw in _read_jsonl(s_path):
            story = StoryRecord.model_validate(raw)
            if story.story_id in seen_story_ids:
                report.errors.append(f"Duplicate story_id detected: {story.story_id}")
                continue
            missing_refs = [
                vid for vid in story.supporting_verse_ids if vid not in seen_verse_ids
            ]
            if missing_refs:
                report.errors.append(
                    f"Story {story.story_id} cites unknown verse_ids: {missing_refs}"
                )
                continue
            if story.verification_status == "unverified_draft":
                report.warnings.append(f"Unverified draft story excluded: {story.story_id}")
                continue
            seen_story_ids.add(story.story_id)
            stories.append(story)

    report.verse_count = len(verses)
    report.story_count = len(stories)
    return VerifiedCorpus(verses=verses, stories=stories, report=report)

