"""Flashcards, study tracks, and interactive quizzes generated from verified corpus records."""

from __future__ import annotations

from dataclasses import dataclass, field

from backend.app.database.schemas import VerseRecord
from backend.app.validation.corpus_validator import VerifiedCorpus


@dataclass(frozen=True)
class QuizQuestion:
    """Single multiple-choice reflection/comprehension question grounded in verified records."""

    question_id: str
    prompt: str
    options: list[str]
    correct_index: int
    explanation: str
    canonical_ref: str


@dataclass(frozen=True)
class StudyFlashcard:
    """Verse flashcard with front (reference + Sanskrit) and back (IAST + meaning + action)."""

    verse: VerseRecord
    track: str  # "beginner" | "philosophical"


def build_flashcards(
    corpus: VerifiedCorpus, track: str = "all"
) -> list[StudyFlashcard]:
    """Build study flashcards separated into beginner (narrative/practical) vs philosophical tracks."""
    cards: list[StudyFlashcard] = []
    for v in corpus.verses:
        v_track = (
            "philosophical"
            if v.work_category in ("scripture", "classical_mahakavya")
            and any(t in v.themes for t in ("karma_dharma", "spiritual_confusion", "ethical_dilemma"))
            else "beginner"
        )
        if track == "all" or track == v_track:
            cards.append(StudyFlashcard(verse=v, track=v_track))
    return cards


def build_verified_quiz(corpus: VerifiedCorpus, lang: str = "en") -> list[QuizQuestion]:
    """Generate deterministic quiz questions strictly from verified verses (no invented facts)."""
    if len(corpus.verses) < 4:
        return []

    questions: list[QuizQuestion] = []
    # Pick up to 5 representative verses across the corpus
    step = max(1, len(corpus.verses) // 5)
    selected = corpus.verses[::step][:5]

    for idx, verse in enumerate(selected):
        correct_meaning = getattr(verse.meanings, lang, verse.meanings.en)
        distractors: list[str] = []
        for offset in (1, 2, 3):
            other = corpus.verses[(corpus.verses.index(verse) + offset) % len(corpus.verses)]
            other_meaning = getattr(other.meanings, lang, other.meanings.en)
            if other_meaning != correct_meaning and other_meaning not in distractors:
                distractors.append(other_meaning)
        options = [correct_meaning, *distractors[:3]]
        # Deterministic rotation based on idx so correct answer isn't always option 0
        rot = idx % len(options)
        rotated = options[rot:] + options[:rot]
        correct_idx = rotated.index(correct_meaning)

        if lang == "te":
            prompt = f"'{verse.canonical_ref}' ({verse.transliteration_iast.splitlines()[0]}) యొక్క ప్రధాన భావం ఏమిటి?"
            expl = f"సరైన వివరణ ({verse.canonical_ref}): {correct_meaning}"
        elif lang == "hi":
            prompt = f"'{verse.canonical_ref}' ({verse.transliteration_iast.splitlines()[0]}) का मुख्य संदेश क्या है?"
            expl = f"सही संदर्भ ({verse.canonical_ref}): {correct_meaning}"
        else:
            prompt = f"Which core teaching matches {verse.canonical_ref} ({verse.transliteration_iast.splitlines()[0]})?"
            expl = f"Verified explanation ({verse.canonical_ref}): {correct_meaning}"

        questions.append(
            QuizQuestion(
                question_id=f"quiz_{verse.verse_id}",
                prompt=prompt,
                options=rotated,
                correct_index=correct_idx,
                explanation=expl,
                canonical_ref=verse.canonical_ref,
            )
        )
    return questions

