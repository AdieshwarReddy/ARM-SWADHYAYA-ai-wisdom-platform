export type Lang = "en" | "te" | "hi";
export type ResponseMode = "detailed" | "concise" | "story_only" | "research";
export type NavTab =
  | "home"
  | "ask"
  | "library"
  | "stories"
  | "characters"
  | "daily"
  | "learning"
  | "journal"
  | "saved"
  | "research"
  | "settings"
  | "about"
  | "admin";

export interface SourceRecord {
  source_id: string;
  title: string;
  author?: string;
  work?: string;
  edition?: string;
  license: string;
  status: string;
  url?: string;
  redistribution_permitted?: boolean;
  notes?: string;
}

export interface RecentConversationPreview {
  id: string;
  title: string;
  lang: Lang;
  timestamp: string;
  response?: GuidanceResponse | null;
}

export interface ComposerSubmitPayload {
  query: string;
  workFilter: string;
  mode: ResponseMode;
  childrenSimple: boolean;
  dharmaDecision: boolean;
}

export interface MultilingualText {
  en: string;
  te: string;
  hi: string;
}

export interface MultilingualActionList {
  en: string[];
  te: string[];
  hi: string[];
}

export interface VerseRecord {
  verse_id: string;
  work: string;
  work_category: string;
  section_type: string;
  section_number: string;
  section_name: string;
  verse_number: string;
  canonical_ref: string;
  speaker?: string | null;
  sanskrit_devanagari: string;
  transliteration_iast: string;
  translations: { en_public_domain: string };
  meanings: MultilingualText;
  philosophical_context: MultilingualText;
  practical_application: MultilingualText;
  themes: string[];
  source_url: string;
  license: string;
  verification_status: string;
}

export interface StoryRecord {
  story_id: string;
  title: MultilingualText;
  source_work: string;
  section: string;
  characters: string[];
  central_conflict: MultilingualText;
  decisions_taken: MultilingualText;
  consequences: MultilingualText;
  themes: string[];
  summary: MultilingualText;
  traditional_interpretation: MultilingualText;
  modern_applications: MultilingualText;
  practical_actions: MultilingualActionList;
  reflection_question: MultilingualText;
  supporting_verse_ids: string[];
}

export interface RetrievalExplanation {
  detected_language: string;
  intent: string;
  mentioned_characters: string[];
  retrieval_strategy: string;
  semantic_backend: string;
  bm25_rank?: number | null;
  semantic_rank?: number | null;
  tfidf_rank?: number | null;
  theme_overlap_count: number;
  character_matched: boolean;
  rrf_score: number;
}

export interface GuidanceResponse {
  status: "ok" | "crisis_priority" | "no_match" | "invalid_input";
  language: Lang;
  mode: ResponseMode;
  detected_themes: string[];
  primary_story: {
    story: StoryRecord;
    score: number;
    matched_themes: string[];
  } | null;
  supporting_verses: VerseRecord[];
  additional_verses: VerseRecord[];
  cross_scripture_verses: VerseRecord[];
  explanation: RetrievalExplanation | null;
  generated_synthesis: string;
  generation_mode: string;
  safety_output_passed: boolean;
  is_followup: boolean;
  requires_professional_note: boolean;
  crisis_detected: boolean;
  error_key?: string | null;
  citations_verified: boolean;
  response_latency_ms: number;
}

export interface CollectionSectionInfo {
  section_number: string;
  section_name: string;
  verse_count: number;
}

export interface LibraryCollection {
  key: string;
  title: string;
  attribution: string;
  edition_note: string;
  description: string;
  section_label: string;
  expected_sections_total: number;
  covered_sections_count: number;
  sections: CollectionSectionInfo[];
  verified_verses: number;
  expected_verses_total: number | null;
  completeness_pct: number | null;
  verified_stories: number;
  languages: string[];
  license: string;
  verification_status: "complete" | "partial_starter_corpus";
}

export interface CharacterProfile {
  name: string;
  works: string[];
  themes: string[];
  stories: StoryRecord[];
  verses: VerseRecord[];
  kg_relations?: { relation: string; target_label: string; target_type: string }[];
}

export interface ReflectionNote {
  reflection_id: string;
  created_at: string;
  category:
    | "gratitude"
    | "daily_responsibilities"
    | "emotional_reflection"
    | "nishkama_karma"
    | "attachments"
    | "next_intentions";
  themes: string[];
  matched_story_id?: string | null;
  note: string;
}

export interface ConversationTurn {
  role: "user" | "assistant";
  content: string;
  story_id?: string | null;
  verse_ids: string[];
  themes: string[];
}

export interface UserSessionRecord {
  session_id: string;
  storage_mode: "ephemeral" | "consented_local_sqlite";
  consent_granted: boolean;
  preferred_language: Lang;
  saved_verse_ids: string[];
  saved_story_ids: string[];
  reflections: ReflectionNote[];
  quiz_scores: { recorded_at: string; score: number; total: number }[];
  created_at: string;
  retention_expires_at?: string | null;
}

export interface AdminTelemetry {
  privacy_notice: string;
  corpus: {
    valid: boolean;
    verses: number;
    stories: number;
    kg_nodes: number;
    kg_edges: number;
  };
  runtime: {
    retrieval_strategy: string;
    semantic_backend: string;
    generation_mode: string;
    circuit_breaker_state: string;
    total_guidance_requests: number;
    shed_requests: number;
    public_cache_hits: number;
    public_cache_misses: number;
    feedback_helpful: number;
    feedback_corrections: number;
  };
  capabilities: {
    opencv: boolean;
    tesseract: boolean;
    trocr_cached: boolean;
    faster_whisper: boolean;
    openai_whisper: boolean;
  };
  cost_inr: number;
}
