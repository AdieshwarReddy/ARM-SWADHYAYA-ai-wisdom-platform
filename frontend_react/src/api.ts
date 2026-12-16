import {
  AdminTelemetry,
  CharacterProfile,
  ConversationTurn,
  GuidanceResponse,
  Lang,
  LibraryCollection,
  ResponseMode,
  StoryRecord,
  SourceRecord,
  UserSessionRecord,
  VerseRecord,
} from "./types";

const BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) || "";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!resp.ok) {
    const msg = await resp.text().catch(() => `HTTP ${resp.status}`);
    throw new Error(msg || `HTTP ${resp.status}`);
  }
  return (await resp.json()) as T;
}

export const api = {
  getDaily: () => requestJson<{ date: string; verse: VerseRecord; story: StoryRecord | null }>("/v1/daily"),
  getLibraryCollections: () =>
    requestJson<{ corpus_verses: number; corpus_stories: number; items: LibraryCollection[] }>(
      "/v1/library/collections"
    ),
  getVerses: (work = "all", limit = 200, section = "all") =>
    requestJson<{ total: number; items: VerseRecord[] }>(
      `/v1/verses?work=${encodeURIComponent(work)}&section=${encodeURIComponent(section)}&limit=${limit}`
    ),
  getStories: (theme = "all", work = "all") =>
    requestJson<{ total: number; items: StoryRecord[] }>(
      `/v1/stories?theme=${encodeURIComponent(theme)}&work=${encodeURIComponent(work)}`
    ),
  getCharacters: () => requestJson<{ total: number; items: CharacterProfile[] }>("/v1/characters"),
  getGraph: (nodeType = "all", limit = 60) =>
    requestJson<{
      summary: { total_nodes: number; total_edges: number; node_counts: Record<string, number> };
      nodes: { node_id: string; node_type: string; label: string }[];
      edges: { source: string; relation: string; target: string }[];
    }>(`/v1/graph?node_type=${encodeURIComponent(nodeType)}&limit=${limit}`),
  getFlashcards: (track: "all" | "beginner" | "philosophical" = "all") =>
    requestJson<{ total: number; items: { track: string; verse: VerseRecord }[] }>(
      `/v1/learning/flashcards?track=${track}`
    ),
  getQuiz: (lang: Lang) =>
    requestJson<{
      language: Lang;
      total: number;
      items: {
        question_id: string;
        prompt: string;
        options: string[];
        correct_index: number;
        explanation: string;
        canonical_ref: string;
      }[];
    }>(`/v1/learning/quiz?lang=${lang}`),
  askGuidance: (
    payload: {
      query: string;
      language: Lang;
      mode: ResponseMode;
      work_filter: string;
      history: ConversationTurn[];
    },
    sessionToken?: string,
    signal?: AbortSignal
  ) =>
    requestJson<GuidanceResponse>("/v1/guidance", {
      method: "POST",
      body: JSON.stringify(payload),
      headers: sessionToken ? { "X-Session-Token": sessionToken } : undefined,
      signal,
    }),
  uploadDocument: (filename: string, contentBase64: string) =>
    requestJson<{
      ok: boolean;
      file_type: string;
      extracted_text: string;
      char_count?: number;
      injection_stripped: boolean;
      requires_ocr: boolean;
      error_code?: string | null;
      warnings: string[];
    }>("/v1/multimodal/document", {
      method: "POST",
      body: JSON.stringify({ filename, content_base64: contentBase64 }),
    }),
  scanImageOcr: (imageBase64: string, language: Lang, rotateDegrees: 0 | 90 | 180 | 270 = 0) =>
    requestJson<{
      status: string;
      extracted_text: string;
      backend_used: string;
      otsu_threshold?: number | null;
      preprocessed_png_base64?: string | null;
      message: string;
      warnings: string[];
    }>("/v1/multimodal/ocr", {
      method: "POST",
      body: JSON.stringify({
        image_base64: imageBase64,
        language,
        rotate_degrees: rotateDegrees,
      }),
    }),
  transcribeVoice: (audioBase64: string, language: Lang) =>
    requestJson<{
      status: string;
      transcript: string;
      duration_seconds: number;
      backend_used: string;
      message: string;
    }>("/v1/multimodal/voice", {
      method: "POST",
      body: JSON.stringify({ audio_base64: audioBase64, language }),
    }),
  createSession: (language: Lang) =>
    requestJson<UserSessionRecord>("/v1/session/create", {
      method: "POST",
      body: JSON.stringify({ language }),
    }),
  getSession: (sid: string) => requestJson<UserSessionRecord>(`/v1/session/${sid}`),
  setConsent: (sid: string, granted: boolean) =>
    requestJson<UserSessionRecord>(`/v1/session/${sid}/consent`, {
      method: "POST",
      body: JSON.stringify({ granted }),
    }),
  bookmark: (sid: string, kind: "story" | "verse", itemId: string, action: "add" | "remove") =>
    requestJson<UserSessionRecord>(`/v1/session/${sid}/bookmark`, {
      method: "POST",
      body: JSON.stringify({ kind, item_id: itemId, action }),
    }),
  addReflection: (
    sid: string,
    payload: {
      note: string;
      category: string;
      themes: string[];
      matched_story_id?: string | null;
    }
  ) =>
    requestJson<UserSessionRecord>(`/v1/session/${sid}/reflection`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  deleteReflection: (sid: string, reflectionId: string) =>
    requestJson<UserSessionRecord>(`/v1/session/${sid}/reflection/${reflectionId}`, {
      method: "DELETE",
    }),
  recordQuiz: (sid: string, score: number, total: number) =>
    requestJson<UserSessionRecord>(`/v1/session/${sid}/quiz`, {
      method: "POST",
      body: JSON.stringify({ score, total }),
    }),
  deleteSession: (sid: string) =>
    requestJson<{ deleted: boolean }>(`/v1/session/${sid}`, { method: "DELETE" }),
  sendFeedback: (helpful: boolean) =>
    requestJson<{ recorded: boolean }>("/v1/feedback", {
      method: "POST",
      body: JSON.stringify({ helpful }),
    }),
  getAdminTelemetry: () => requestJson<AdminTelemetry>("/v1/admin/telemetry"),
  getSources: () => requestJson<{ sources?: SourceRecord[] }>("/v1/sources"),
  crossScriptureCompare: (theme: string) =>
    requestJson<{
      theme: string;
      bridge_count: number;
      bridges: { node_id: string; label: string; node_type: string; work: string }[];
      stories_by_work: Record<string, StoryRecord[]>;
      verses_by_work: Record<string, VerseRecord[]>;
    }>(`/v1/research/cross-scripture?theme=${encodeURIComponent(theme)}`),
};

export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const res = String(reader.result || "");
      const idx = res.indexOf(",");
      resolve(idx >= 0 ? res.slice(idx + 1) : res);
    };
    reader.onerror = () => reject(new Error("Could not read file"));
    reader.readAsDataURL(file);
  });
}
