"""Query normalization, intent classification, and entity extraction."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from backend.app.retrieval.language_detector import DetectedLang, detect_query_language
from backend.app.retrieval.phase1_retriever import classify_problem_themes

CHARACTER_ALIASES: dict[str, tuple[str, ...]] = {
    "Arjuna": ("arjuna", "arjun", "अर्जुन", "అర్జునుడు", "అర్జున"),
    "Krishna": ("krishna", "krsna", "कृष्ण", "కృష్ణుడు", "కృష్ణ"),
    "Rama": ("rama", "ram", "राम", "రాముడు", "రామ"),
    "Sita": ("sita", "seeta", "सीता", "సీత", "సీతమ్మ"),
    "Lakshmana": ("lakshmana", "laxman", "लक्ष्मण", "లక్ష్మణుడు", "లక్ష్మణ"),
    "Hanuman": ("hanuman", "hanumantha", "हनुमान", "హనుమంతుడు", "హనుమ"),
    "Bharata": ("bharata", "bharat", "भरत", "భరతుడు", "భరత"),
    "Ravana": ("ravana", "ravan", "रावण", "రావణుడు", "రావణ"),
    "Maricha": ("maricha", "मारीच", "మారీచుడు", "మారీచ"),
    "Yudhishthira": ("yudhishthira", "yudhishthir", "युधिष्ठिर", "యుధిష్ఠిరుడు", "ధర్మరాజు"),
    "Vidura": ("vidura", "vidur", "विदुर", "విదురుడు"),
    "Bhishma": ("bhishma", "भीष्म", "భీష్ముడు"),
    "Karna": ("karna", "karn", "कर्ण", "కర్ణుడు", "కర్ణ"),
    "Dhritarashtra": ("dhritarashtra", "धृतराष्ट्र", "ధృతరాష్ట్రుడు"),
    "Vibhishana": ("vibhishana", "vibhishan", "विभीषण", "విభీషణుడు"),
    "Draupadi": ("draupadi", "द्रौपदी", "ద్రౌపది"),
    "Nala": ("nala", "नल", "నలుడు"),
    "Damayanti": ("damayanti", "दमयंती", "దమయంతి"),
}

_CHARACTER_PATTERNS: dict[str, tuple[re.Pattern[str] | str, ...]] = {
    canonical: tuple(
        re.compile(rf"\b{re.escape(alias)}\b") if alias.isascii() else alias
        for alias in aliases
    )
    for canonical, aliases in CHARACTER_ALIASES.items()
}

_EXPLICIT_VERSE_NUM_RE = re.compile(r"\b(\d{1,3}\.\d{1,3}(?:\.\d{1,3})?)\b")

_SCRIPTURE_LOOKUP_RE = re.compile(
    r"\b(chapter|verse|shloka|sloka|kanda|sarga|bg\s*\d|gita\s*\d+\.\d+|\d+\.\d+)\b|"
    r"(అధ్యాయం|శ్లోకం|కాండ|अध्याय|श्लोक|कांड)",
    re.IGNORECASE,
)
_STORY_INTENT_RE = re.compile(
    r"\b(story|episode|tale|example|happened)\b|(కథ|ఘట్టం|कथा|प्रसंग|कहानी)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class QueryAnalysis:
    """Structured understanding of the user's input prior to retrieval."""

    normalized_query: str
    detected_language: DetectedLang
    intent: str
    detected_themes: list[str] = field(default_factory=list)
    mentioned_characters: list[str] = field(default_factory=list)
    requested_verse_refs: tuple[str, ...] = ()


def normalize_query(text: str) -> str:
    """Normalize Unicode NFC and collapse redundant whitespace."""
    nfc = unicodedata.normalize("NFC", text or "")
    return re.sub(r"\s+", " ", nfc).strip()


def analyze_query(raw_query: str) -> QueryAnalysis:
    """Extract normalized text, language, intent, themes, and characters."""
    norm = normalize_query(raw_query)
    lowered = norm.lower()
    lang = detect_query_language(norm)
    themes = classify_problem_themes(norm)

    characters = [
        canonical
        for canonical, patterns in _CHARACTER_PATTERNS.items()
        if any(
            (pat.search(lowered) if isinstance(pat, re.Pattern) else pat in lowered)
            for pat in patterns
        )
    ]
    verse_refs = tuple(_EXPLICIT_VERSE_NUM_RE.findall(norm))

    if _SCRIPTURE_LOOKUP_RE.search(norm) or verse_refs:
        intent = "scripture_lookup"
    elif characters and not themes:
        intent = "character_inquiry"
    elif _STORY_INTENT_RE.search(norm):
        intent = "story_request"
    else:
        intent = "life_problem_guidance"

    return QueryAnalysis(
        normalized_query=norm,
        detected_language=lang,
        intent=intent,
        detected_themes=themes,
        mentioned_characters=characters,
        requested_verse_refs=verse_refs,
    )

