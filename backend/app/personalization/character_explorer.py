"""Evidence-grounded character intelligence derived strictly from verified corpus records."""

from __future__ import annotations

from dataclasses import dataclass, field

from backend.app.database.schemas import StoryRecord, VerseRecord
from backend.app.validation.corpus_validator import VerifiedCorpus


@dataclass(frozen=True)
class CharacterProfile:
    """Verified character dossier built solely from corpus stories and spoken verses."""

    name: str
    works: list[str] = field(default_factory=list)
    stories: list[StoryRecord] = field(default_factory=list)
    verses: list[VerseRecord] = field(default_factory=list)
    themes: list[str] = field(default_factory=list)


def build_character_profiles(corpus: VerifiedCorpus) -> dict[str, CharacterProfile]:
    """Aggregate verified stories and verses for every character in the corpus."""
    char_stories: dict[str, list[StoryRecord]] = {}
    for story in corpus.stories:
        for char_name in story.characters:
            char_stories.setdefault(char_name, []).append(story)

    char_verses: dict[str, list[VerseRecord]] = {}
    for verse in corpus.verses:
        if verse.speaker:
            for char_name in char_stories:
                if char_name.lower() in verse.speaker.lower():
                    char_verses.setdefault(char_name, []).append(verse)

    profiles: dict[str, CharacterProfile] = {}
    for char_name in sorted(char_stories):
        stories = char_stories[char_name]
        seen_vids = {v.verse_id for v in char_verses.get(char_name, [])}
        verses = list(char_verses.get(char_name, []))
        for st in stories:
            for vid in st.supporting_verse_ids:
                if vid not in seen_vids and (v_rec := corpus.get_verse(vid)) is not None:
                    verses.append(v_rec)
                    seen_vids.add(vid)

        works = sorted({st.source_work for st in stories} | {v.work for v in verses})
        themes = sorted({t for st in stories for t in st.themes})
        profiles[char_name] = CharacterProfile(
            name=char_name,
            works=works,
            stories=stories,
            verses=verses,
            themes=themes,
        )
    return profiles

