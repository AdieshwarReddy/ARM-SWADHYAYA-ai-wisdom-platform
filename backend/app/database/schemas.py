"""Pydantic v2 models for ADHI TATTVA corpus, stories, sessions, and responses."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class MultilingualText(BaseModel):
    """Localized text across English, Telugu, and Hindi."""

    en: str = Field(min_length=1)
    te: str = Field(min_length=1)
    hi: str = Field(min_length=1)


class MultilingualActionList(BaseModel):
    """Localized list of practical actions."""

    en: list[str]
    te: list[str]
    hi: list[str]


class VerseTranslations(BaseModel):
    """Verified public-domain or literal English translations."""

    en_public_domain: str = Field(min_length=1)


class VerseRecord(BaseModel):
    """Unified scripture and classical literary verse schema."""

    verse_id: str = Field(pattern=r"^[a-z0-9_]+$")
    work: str
    work_category: Literal["scripture", "itihasa", "classical_mahakavya", "philosophy"]
    author_or_tradition: str
    edition: str
    edition_notes: Optional[str] = None
    section_type: Literal["Chapter", "Kanda_Sarga", "Parva_Adhyaya", "Sarga", "Sutra"]
    section_number: str
    section_name: str
    verse_number: str
    canonical_ref: str
    speaker: Optional[str] = None
    parent_work_ref: Optional[str] = None
    sanskrit_devanagari: str = Field(min_length=1)
    transliteration_iast: str = Field(min_length=1)
    translations: VerseTranslations
    translator: str
    meanings: MultilingualText
    philosophical_context: MultilingualText
    practical_application: MultilingualText
    themes: list[str] = Field(min_length=1)
    related_story_ids: list[str] = Field(default_factory=list)
    source_id: str
    source_url: str
    license: str
    retrieval_date: str
    verification_status: Literal[
        "verified_public_domain", "reviewed_phase1_seed", "unverified_draft"
    ]
    reviewer: str
    dataset_version: str


class StoryRecord(BaseModel):
    """Structured authentic story / episode record."""

    story_id: str = Field(pattern=r"^[a-z0-9_]+$")
    title: MultilingualText
    source_work: str
    edition: str
    section: str
    supporting_verse_ids: list[str] = Field(min_length=1)
    characters: list[str] = Field(min_length=1)
    situation: MultilingualText
    central_conflict: MultilingualText
    decisions_taken: MultilingualText
    consequences: MultilingualText
    themes: list[str] = Field(min_length=1)
    summary: MultilingualText
    traditional_interpretation: MultilingualText
    modern_applications: MultilingualText
    practical_actions: MultilingualActionList
    reflection_question: MultilingualText
    is_fictional: Literal[False] = False
    source_license: str
    verification_status: Literal[
        "verified_public_domain", "reviewed_phase1_seed", "unverified_draft"
    ]
    reviewer: str


class ReflectionNote(BaseModel):
    """User-authored reflection note stored only with consent."""

    reflection_id: str
    created_at: str
    category: Literal[
        "gratitude",
        "daily_responsibilities",
        "emotional_reflection",
        "nishkama_karma",
        "attachments",
        "next_intentions",
    ] = "emotional_reflection"
    themes: list[str] = Field(default_factory=list)
    matched_story_id: Optional[str] = None
    note: str = Field(min_length=1, max_length=2000)


class ConversationTurn(BaseModel):
    """Single conversational turn held in volatile session state (or consented SQLite)."""

    role: Literal["user", "assistant"]
    content: str
    story_id: Optional[str] = None
    verse_ids: list[str] = Field(default_factory=list)
    themes: list[str] = Field(default_factory=list)


class UserSessionRecord(BaseModel):
    """Privacy-first anonymous session state."""

    session_id: str = Field(min_length=16)
    storage_mode: Literal["ephemeral", "consented_local_sqlite"] = "ephemeral"
    consent_granted: bool = False
    consent_timestamp: Optional[str] = None
    preferred_language: Literal["en", "te", "hi"] = "en"
    accessibility_large_text: bool = False
    theme_mode: Literal["light", "dark"] = "light"
    saved_verse_ids: list[str] = Field(default_factory=list)
    saved_story_ids: list[str] = Field(default_factory=list)
    reflections: list[ReflectionNote] = Field(default_factory=list)
    conversation_history: list[ConversationTurn] = Field(default_factory=list)
    quiz_scores: list[dict] = Field(default_factory=list)
    created_at: str
    retention_expires_at: Optional[str] = None


class SafetyCheckResult(BaseModel):
    """Outcome of input validation and safety boundary screening."""

    is_valid: bool
    error_key: Optional[str] = None
    sanitized_query: str = ""
    crisis_detected: bool = False
    requires_professional_note: bool = False
    prompt_injection_detected: bool = False


class RetrievedStory(BaseModel):
    """Story candidate paired with relevance score and matched themes."""

    story: StoryRecord
    score: float
    matched_themes: list[str] = Field(default_factory=list)


class RetrievedVerse(BaseModel):
    """Verse candidate paired with relevance score."""

    verse: VerseRecord
    score: float


class RetrievalExplanation(BaseModel):
    """Transparent breakdown of why a story and verses were selected."""

    detected_language: str = "en"
    intent: str = "life_problem_guidance"
    mentioned_characters: list[str] = Field(default_factory=list)
    retrieval_strategy: str = "hybrid_rrf"
    semantic_backend: str = "tfidf_svd_lsa"
    bm25_rank: Optional[int] = None
    semantic_rank: Optional[int] = None
    tfidf_rank: Optional[int] = None
    theme_overlap_count: int = 0
    character_matched: bool = False
    rrf_score: float = 0.0


class GuidanceResponse(BaseModel):
    """Grounded, citation-validated guidance payload."""

    status: Literal["ok", "crisis_priority", "no_match", "invalid_input"]
    language: Literal["en", "te", "hi"]
    mode: Literal["detailed", "concise", "story_only", "research"]
    detected_themes: list[str] = Field(default_factory=list)
    primary_story: Optional[RetrievedStory] = None
    supporting_verses: list[VerseRecord] = Field(default_factory=list)
    additional_verses: list[VerseRecord] = Field(default_factory=list)
    cross_scripture_verses: list[VerseRecord] = Field(default_factory=list)
    explanation: Optional[RetrievalExplanation] = None
    generated_synthesis: str = ""
    generation_mode: Literal["local_rag_llm", "extractive_grounded"] = "extractive_grounded"
    used_fallback: bool = True
    fallback_reason: Optional[str] = None
    safety_output_passed: bool = True
    is_followup: bool = False
    requires_professional_note: bool = False
    crisis_detected: bool = False
    error_key: Optional[str] = None
    citations_verified: bool = True
    response_latency_ms: float = 0.0

