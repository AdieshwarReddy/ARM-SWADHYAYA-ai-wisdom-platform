"""Phase 1 multi-label theme classifier and TF-IDF + theme-overlap retriever."""

from __future__ import annotations

import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.app.database.schemas import (
    RetrievedStory,
    RetrievedVerse,
    StoryRecord,
    VerseRecord,
)
from backend.app.validation.corpus_validator import VerifiedCorpus

# Multilingual problem classification lexicon (English, Telugu, Hindi)
THEME_KEYWORDS: dict[str, tuple[str, ...]] = {
    "fear_of_failure": (
        "fail",
        "failure",
        "failed",
        "afraid",
        "fear",
        "terrified",
        "reject",
        "rejection",
        "interview",
        "outcome",
        "result",
        "results",
        "భయం",
        "విఫలం",
        "ఓడిపోతా",
        "ఇంటర్వ్యూ",
        "असफल",
        "डर",
        "भय",
        "इंटरव्यू",
        "हार",
    ),
    "anxiety_overthinking": (
        "anxiety",
        "anxious",
        "overthink",
        "overthinking",
        "worry",
        "worried",
        "restless",
        "stress",
        "stressed",
        "nervous",
        "ఆందోళన",
        "ఆలోచన",
        "నిలకడ",
        "चिंता",
        "घबराहट",
        "तनाव",
        "भटकता",
    ),
    "anger": (
        "angry",
        "anger",
        "mad",
        "rage",
        "furious",
        "irritated",
        "frustrated",
        "shout",
        "yell",
        "yelling",
        "temper",
        "lost my temper",
        "short-tempered",
        "resentment",
        "outburst",
        "కోపం",
        "ఆగ్రహం",
        "విసుగు",
        "गुस्सा",
        "क्रोध",
        "चिढ़",
    ),
    "ego": (
        "ego",
        "pride",
        "arrogant",
        "stubborn",
        "insult",
        "respect",
        "feedback",
        "criticism",
        "అహంకారం",
        "గర్వం",
        "మొండి",
        "अहंकार",
        "घमंड",
        "ज़िद",
    ),
    "jealousy": (
        "jealous",
        "jealousy",
        "envy",
        "comparing",
        "comparison",
        "everyone around me",
        "others are getting",
        "friends are getting",
        "classmates",
        "left behind",
        "seeing others",
        "ఈర్ష్య",
        "పోలిక",
        "అందరికీ",
        "ईर्ष्या",
        "तुलना",
        "सभी को",
    ),
    "greed": (
        "greed",
        "greedy",
        "craving",
        "never enough",
        "money obsession",
        "లోభం",
        "दुराशा",
        "लालच",
    ),
    "loneliness": (
        "lonely",
        "loneliness",
        "alone",
        "isolated",
        "no one understands",
        "ఒంటరి",
        "ఒంటరితనం",
        "अकेला",
        "अकेलापन",
    ),
    "relationship_difficulties": (
        "relationship",
        "friend",
        "partner",
        "trust",
        "argument",
        "conflict",
        "hurt",
        "సంబంధ",
        "వాగ్వాదం",
        "మిత్ర",
        "रिश्त",
        "दोस्त",
        "विवाद",
    ),
    "family_problems": (
        "family",
        "parents",
        "father",
        "mother",
        "brother",
        "sister",
        "home",
        "కుటుంబ",
        "అమ్మానాన్న",
        "ఇంట్లో",
        "परिवार",
        "माता",
        "पिता",
        "घर",
    ),
    "career_confusion": (
        "career",
        "job",
        "jobs",
        "work",
        "interview",
        "placement",
        "promotion",
        "unemployed",
        "కెరీర్",
        "ఉద్యోగ",
        "పని",
        "करियर",
        "नौकरी",
        "रोजगार",
    ),
    "academic_pressure": (
        "exam",
        "exams",
        "study",
        "studying",
        "grades",
        "college",
        "academic",
        "semester",
        "marks",
        "చదువు",
        "పరీక్ష",
        "మార్కులు",
        "पढ़ाई",
        "परीक्षा",
        "अंक",
    ),
    "financial_difficulties": (
        "financial",
        "financial loss",
        "money loss",
        "business loss",
        "lost money",
        "money",
        "salary",
        "income",
        "savings",
        "debt",
        "loan",
        "loans",
        "bankrupt",
        "poverty",
        "ఆర్థిక",
        "డబ్బు",
        "అప్పు",
        "आर्थिक",
        "पैसा",
        "कर्ज",
    ),
    "lack_of_discipline": (
        "discipline",
        "focus",
        "concentrate",
        "concentration",
        "habit",
        "routine",
        "distract",
        "distracted",
        "క్రమశిక్షణ",
        "ఏకాగ్రత",
        "అలవాటు",
        "अनुशासन",
        "एकाग्रता",
        "ध्यान",
    ),
    "procrastination": (
        "procrastinate",
        "procrastination",
        "lazy",
        "delay",
        "postpone",
        "putting off",
        "వాయిదా",
        "బద్ధకం",
        "टालमटोल",
        "टालता",
        "आलस्य",
    ),
    "attachment": (
        "attached",
        "attachment",
        "let go",
        "letting go",
        "clinging",
        "expectation",
        "ఆసక్తి",
        "మమకారం",
        "ఆశ",
        "आसक्ति",
        "मोह",
        "अपेक्षा",
    ),
    "grief": (
        "grief",
        "bereavement",
        "passed away",
        "loved one",
        "losing a loved one",
        "lost someone",
        "died",
        "death",
        "mourning",
        "heartbroken",
        "sad",
        "temporary",
        "impermanence",
        "దుఃఖం",
        "నష్టం",
        "వియోగం",
        "బాధ",
        "शोक",
        "दुख",
        "दुखी",
        "नुकसान",
    ),
    "loss_of_confidence": (
        "confidence",
        "self-doubt",
        "doubt myself",
        "discouraged",
        "hopeless",
        "worthless",
        "give up",
        "quit",
        "ఆత్మవిశ్వాసం",
        "నిరుత్సాహ",
        "నిరాశ",
        "आत्मविश्वास",
        "हताश",
        "निराश",
        "हार मान",
    ),
    "decision_making": (
        "decide",
        "decision",
        "confused",
        "choice",
        "choose",
        "dilemma",
        "uncertain",
        "నిర్ణయం",
        "అయోమయం",
        "సందేహం",
        "निर्णय",
        "उलझन",
        "दुविधा",
    ),
    "ethical_dilemma": (
        "ethical",
        "right or wrong",
        "moral",
        "honest",
        "integrity",
        "duty",
        "fair",
        "నైతిక",
        "ధర్మ",
        "నిజాయితీ",
        "नैतिक",
        "धर्म",
        "ईमानदार",
    ),
    "leadership_challenges": (
        "leader",
        "leadership",
        "team",
        "manage",
        "responsibility",
        "authority",
        "నాయకత్వ",
        "బాధ్యత",
        "नेतृत्व",
        "जिम्मेदारी",
    ),
    "lack_of_purpose": (
        "purpose",
        "meaning",
        "direction",
        "aimless",
        "lost in life",
        "లక్ష్యం",
        "దిశ",
        "उद्देश्य",
        "दिशा",
    ),
    "spiritual_confusion": (
        "spiritual",
        "god",
        "bhakti",
        "moksha",
        "karma",
        "dharma",
        "ఆధ్యాత్మిక",
        "భక్తి",
        "మోక్ష",
        "आध्यात्मिक",
        "भक्ति",
        "मोक्ष",
    ),
    "karma_dharma": (
        "karma",
        "dharma",
        "nishkama",
        "duty",
        "effort",
        "కర్మ",
        "ధర్మ",
        "నిష్కామ",
        "कर्म",
        "धर्म",
        "निष्काम",
    ),
}


_THEME_PATTERNS: dict[str, tuple[re.Pattern[str] | str, ...]] = {
    theme_id: tuple(
        re.compile(rf"\b{re.escape(kw)}\b") if kw.isascii() else kw
        for kw in keywords
    )
    for theme_id, keywords in THEME_KEYWORDS.items()
}


_NEGATION_WINDOW_RE = re.compile(
    r"(?:\b(?:not|no|never|neither|nor|don't|do not|didn't|did not|isn't|aren't)\b|"
    r"(?:కాదు|లేదు|నहीं|मत))\s*(?:\S+\s+){0,2}$",
    re.IGNORECASE,
)


def _match_non_negated(lowered: str, pat: re.Pattern[str] | str) -> bool:
    if isinstance(pat, re.Pattern):
        for match in pat.finditer(lowered):
            prefix = lowered[max(0, match.start() - 32) : match.start()]
            if not _NEGATION_WINDOW_RE.search(prefix):
                return True
        return False
    idx = lowered.find(pat)
    while idx != -1:
        prefix = lowered[max(0, idx - 24) : idx]
        if not _NEGATION_WINDOW_RE.search(prefix):
            return True
        idx = lowered.find(pat, idx + len(pat))
    return False


def classify_problem_themes(query: str) -> list[str]:
    """Classify a user situation into relevant life themes using boundary + negation guards."""
    lowered = query.lower()
    scores: list[tuple[int, str]] = []
    for theme_id, patterns in _THEME_PATTERNS.items():
        hits = sum(1 for pat in patterns if _match_non_negated(lowered, pat))
        if hits > 0:
            scores.append((hits, theme_id))
    scores.sort(key=lambda item: (-item[0], item[1]))
    return [theme_id for _, theme_id in scores[:4]]


def _story_to_search_text(story: StoryRecord) -> str:
    parts = [
        story.source_work,
        story.section,
        " ".join(story.characters),
        " ".join(story.themes),
        story.title.en,
        story.title.te,
        story.title.hi,
        story.situation.en,
        story.situation.te,
        story.situation.hi,
        story.central_conflict.en,
        story.summary.en,
        story.summary.te,
        story.summary.hi,
        story.modern_applications.en,
        story.modern_applications.te,
        story.modern_applications.hi,
    ]
    return " ".join(parts)


def _verse_to_search_text(verse: VerseRecord) -> str:
    parts = [
        verse.work,
        verse.canonical_ref,
        verse.section_name,
        verse.speaker or "",
        " ".join(verse.themes),
        verse.transliteration_iast,
        verse.translations.en_public_domain,
        verse.meanings.en,
        verse.meanings.te,
        verse.meanings.hi,
        verse.practical_application.en,
        verse.practical_application.te,
        verse.practical_application.hi,
    ]
    return " ".join(parts)


class Phase1Retriever:
    """Combines TF-IDF character-word similarity with multilingual theme matching."""

    def __init__(self, corpus: VerifiedCorpus) -> None:
        self.corpus = corpus
        self._story_docs = [_story_to_search_text(s) for s in corpus.stories]
        self._verse_docs = [_verse_to_search_text(v) for v in corpus.verses]

        # char_wb handles English + Telugu + Hindi substrings smoothly without language-specific stemmers.
        self._story_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self._story_matrix = (
            self._story_vec.fit_transform(self._story_docs) if self._story_docs else None
        )

        self._verse_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self._verse_matrix = (
            self._verse_vec.fit_transform(self._verse_docs) if self._verse_docs else None
        )

    def retrieve_stories(
        self,
        query: str,
        detected_themes: list[str],
        work_filter: str = "all",
        top_k: int = 3,
    ) -> list[RetrievedStory]:
        """Rank authentic stories by TF-IDF similarity and multi-label theme overlap."""
        if not self.corpus.stories or self._story_matrix is None:
            return []

        q_vec = self._story_vec.transform([query])
        sims = cosine_similarity(q_vec, self._story_matrix).flatten()
        theme_set = set(detected_themes)

        ranked: list[RetrievedStory] = []
        for idx, story in enumerate(self.corpus.stories):
            if work_filter != "all" and story.source_work != work_filter:
                continue
            matched = [t for t in story.themes if t in theme_set]
            theme_bonus = (len(matched) / max(len(theme_set), 1)) * 0.55 if theme_set else 0.0
            tfidf_score = float(sims[idx])
            combined = round(0.45 * tfidf_score + theme_bonus, 4)
            ranked.append(
                RetrievedStory(story=story, score=combined, matched_themes=matched)
            )

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:top_k]

    def retrieve_verses(
        self,
        query: str,
        detected_themes: list[str],
        work_filter: str = "all",
        exclude_ids: set[str] | None = None,
        top_k: int = 3,
    ) -> list[RetrievedVerse]:
        """Rank verified verses by TF-IDF similarity and theme overlap."""
        if not self.corpus.verses or self._verse_matrix is None:
            return []

        excluded = exclude_ids or set()
        q_vec = self._verse_vec.transform([query])
        sims = cosine_similarity(q_vec, self._verse_matrix).flatten()
        theme_set = set(detected_themes)

        ranked: list[RetrievedVerse] = []
        for idx, verse in enumerate(self.corpus.verses):
            if verse.verse_id in excluded:
                continue
            if work_filter != "all" and verse.work != work_filter:
                continue
            matched_count = sum(1 for t in verse.themes if t in theme_set)
            theme_bonus = (matched_count / max(len(theme_set), 1)) * 0.55 if theme_set else 0.0
            combined = round(0.45 * float(sims[idx]) + theme_bonus, 4)
            ranked.append(RetrievedVerse(verse=verse, score=combined))

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:top_k]

    def has_sufficient_signal(
        self, detected_themes: list[str], top_story: RetrievedStory | None
    ) -> bool:
        """Determine whether the match is genuine rather than forced."""
        if top_story is None:
            return False
        if detected_themes and top_story.matched_themes:
            return True
        return float(np.clip(top_story.score, 0.0, 1.0)) >= 0.05

