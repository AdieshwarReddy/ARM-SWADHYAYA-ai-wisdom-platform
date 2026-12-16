import React, { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  Bookmark,
  Check,
  Copy,
  Flag,
  RefreshCw,
  Share2,
  ShieldCheck,
  Sparkles,
  Square,
  ThumbsUp,
  Volume2,
} from "lucide-react";
import { api } from "../api";
import { AudioPlayerBar } from "../components/AudioPlayerBar";
import { QuestionComposer } from "../components/QuestionComposer";
import { VerseCard } from "../components/VerseCard";
import { BRAND } from "../config/branding";
import { UI_COPY, loc, speakBrowserText, stopBrowserSpeech } from "../i18n";
import {
  AdminTelemetry,
  ComposerSubmitPayload,
  ConversationTurn,
  GuidanceResponse,
  Lang,
  ResponseMode,
  StoryRecord,
  VerseRecord,
} from "../types";

interface AskPageProps {
  lang: Lang;
  sessionId?: string;
  savedStoryIds: string[];
  savedVerseIds: string[];
  initialMode?: ResponseMode;
  pendingSubmission?: (ComposerSubmitPayload & { id: number }) | null;
  resetTrigger?: number;
  capabilities?: AdminTelemetry["capabilities"] | null;
  onBookmark: (kind: "story" | "verse", itemId: string) => void;
  onConversationEvent?: (title: string, response: GuidanceResponse) => void;
}

interface ThreadEntry {
  id: string;
  query: string;
  response: GuidanceResponse;
}

const SUGGESTED_PROMPTS: Record<Lang, { label: string; text: string }[]> = {
  en: [
    {
      label: "Interview & Peer Comparison",
      text: "I am preparing for interviews, but I am afraid that I will fail. Everyone around me is getting jobs.",
    },
    {
      label: "Dharma Decision",
      text: "My personal ambitions clash with an ethical duty toward my family. How do I decide wisely?",
    },
    {
      label: "Restless Mind & Procrastination",
      text: "My mind gets distracted and I keep procrastinating on my exam preparation.",
    },
    {
      label: "Anger in Relationships",
      text: "I get angry easily and shout at people I care about.",
    },
  ],
  te: [
    {
      label: "ఇంటర్వ్యూ భయం",
      text: "నేను ఎంత కష్టపడినా ఫలితం రావడం లేదు. నాకు నిరాశగా ఉంది. నేను ఏమి చేయాలి?",
    },
    {
      label: "కుటుంబ కోపం",
      text: "నాకు చిన్న విషయాలకే కోపం వస్తోంది మరియు నా మాటలు ఇతరులను బాధపెడుతున్నాయి.",
    },
    {
      label: "ఏకాగ్రత లోపం",
      text: "చదువుపై దృష్టి పెట్టలేకపోతున్నాను, మనస్సు అస్థిరంగా ఉంది.",
    },
  ],
  hi: [
    {
      label: "असफलता का डर",
      text: "मैं बहुत मेहनत करता हूँ लेकिन मुझे सफलता नहीं मिल रही है। मुझे क्या करना चाहिए?",
    },
    {
      label: "क्रोध नियंत्रण",
      text: "मुझे छोटी-छोटी बातों पर गुस्सा आ जाता है और रिश्ते बिगड़ रहे हैं।",
    },
    {
      label: "चंचल मन और आलस्य",
      text: "मेरा मन बहुत चंचल है और पढ़ाई में ध्यान नहीं लगता।",
    },
  ],
};

export const AskPage: React.FC<AskPageProps> = ({
  lang,
  sessionId,
  savedStoryIds,
  savedVerseIds,
  initialMode = "detailed",
  pendingSubmission = null,
  resetTrigger = 0,
  capabilities = null,
  onBookmark,
  onConversationEvent,
}) => {
  const t = UI_COPY[lang];
  const abortRef = useRef<AbortController | null>(null);
  const [query, setQuery] = useState("");
  const [activeDraftQuery, setActiveDraftQuery] = useState("");
  const [mode, setMode] = useState<ResponseMode>(initialMode);
  const [workFilter, setWorkFilter] = useState("all");
  const [childrenSimple, setChildrenSimple] = useState(false);
  const [dharmaDecision, setDharmaDecision] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [thread, setThread] = useState<ThreadEntry[]>([]);
  const [history, setHistory] = useState<ConversationTurn[]>([]);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [feedbackSent, setFeedbackSent] = useState<"helpful" | "issue" | null>(null);
  const [compareTheme, setCompareTheme] = useState("fear_of_failure");
  const [crossCompare, setCrossCompare] = useState<{
    theme: string;
    stories_by_work: Record<string, StoryRecord[]>;
    verses_by_work: Record<string, VerseRecord[]>;
  } | null>(null);

  useEffect(() => {
    setMode(initialMode);
  }, [initialMode]);

  useEffect(() => {
    if (mode !== "research") return;
    void api
      .crossScriptureCompare(compareTheme)
      .then((res) => setCrossCompare(res))
      .catch(() => {});
  }, [mode, compareTheme]);

  useEffect(() => {
    if (resetTrigger > 0) {
      abortRef.current?.abort();
      setThread([]);
      setHistory([]);
      setQuery("");
      setActiveDraftQuery("");
      setErrorMsg("");
      setLoading(false);
    }
  }, [resetTrigger]);

  const handleStopGeneration = () => {
    abortRef.current?.abort();
    abortRef.current = null;
    setLoading(false);
    setErrorMsg("Response generation stopped.");
  };

  const submitQuery = async (payload: ComposerSubmitPayload) => {
    const q = payload.query.trim();
    if (!q) return;
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setLoading(true);
    setErrorMsg("");
    setCopiedId(null);
    setFeedbackSent(null);
    setActiveDraftQuery(q);

    try {
      const effectiveMode: ResponseMode = payload.childrenSimple
        ? "story_only"
        : payload.dharmaDecision && payload.mode === "detailed"
          ? "research"
          : payload.mode;
      const effectiveQuery = payload.dharmaDecision ? `Ethical dharma dilemma: ${q}` : q;
      const res = await api.askGuidance(
        {
          query: effectiveQuery,
          language: lang,
          mode: effectiveMode,
          work_filter: payload.workFilter,
          history,
        },
        sessionId,
        controller.signal
      );

      setThread((prev) => [
        ...prev,
        { id: `${Date.now()}-${prev.length}`, query: q, response: res },
      ]);
      setQuery("");
      setActiveDraftQuery("");
      onConversationEvent?.(q, res);
      if (res.status === "ok" && res.primary_story) {
        setHistory((prev) => [
          ...prev.slice(-4),
          { role: "user", content: q, verse_ids: [], themes: res.detected_themes },
          {
            role: "assistant",
            content: loc(res.primary_story?.story.summary, lang),
            story_id: res.primary_story?.story.story_id || null,
            verse_ids: res.supporting_verses.map((v) => v.verse_id),
            themes: res.detected_themes,
          },
        ]);
      }
    } catch (err) {
      if ((err as Error)?.name === "AbortError") {
        return;
      }
      setErrorMsg(err instanceof Error ? err.message : "Unable to reach guidance backend.");
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null;
      }
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!pendingSubmission) return;
    setWorkFilter(pendingSubmission.workFilter);
    setMode(pendingSubmission.mode);
    setChildrenSimple(pendingSubmission.childrenSimple);
    setDharmaDecision(pendingSubmission.dharmaDecision);
    void submitQuery(pendingSubmission);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingSubmission?.id]);

  const handleCopyAnswer = async (entry: ThreadEntry) => {
    const res = entry.response;
    if (!res.primary_story) return;
    const st = res.primary_story.story;
    const verse = res.supporting_verses[0];
    const text = [
      `${BRAND.name} — ${loc(st.title, lang)}`,
      loc(st.summary, lang),
      verse
        ? `${verse.canonical_ref}\n${verse.sanskrit_devanagari}\n${loc(verse.meanings, lang)}`
        : "",
      `Connection & Guidance: ${loc(st.modern_applications, lang)}`,
      `Reflection: ${loc(st.reflection_question, lang)}`,
    ]
      .filter(Boolean)
      .join("\n\n");
    await navigator.clipboard?.writeText(text).catch(() => {});
    setCopiedId(entry.id);
  };

  const latestEntry = thread[thread.length - 1] || null;
  const priorEntries = thread.slice(0, -1);

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5">
      {mode === "research" && (
        <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-bold text-navy dark:text-gold">
                Cross-Scripture Research Comparison
              </h2>
              <p className="text-xs text-navy/65 dark:text-ivory/65">
                Explore how Bhagavad Gita, Valmiki Ramayana, Mahabharata, and Mahakavyas address a shared life theme.
              </p>
            </div>
            <select
              aria-label="Compare theme across scriptures"
              value={compareTheme}
              onChange={(e) => setCompareTheme(e.target.value)}
              className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
            >
              <option value="fear_of_failure">Fear of Failure</option>
              <option value="anger">Anger</option>
              <option value="ethical_dilemma">Ethical Dilemma</option>
              <option value="grief">Grief</option>
              <option value="karma_dharma">Karma & Dharma</option>
              <option value="career_confusion">Career Confusion</option>
              <option value="anxiety_overthinking">Anxiety & Overthinking</option>
              <option value="ego">Ego & Humility</option>
            </select>
          </div>
          {crossCompare && (
            <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
              {Object.entries(crossCompare.stories_by_work).map(([w, list]) => (
                <div key={w} className="rounded-xl border border-gold/25 bg-ivory p-3 text-xs dark:bg-navy">
                  <div className="font-bold text-saffron">{w}</div>
                  {list.slice(0, 2).map((st) => (
                    <div key={st.story_id} className="mt-1 text-navy dark:text-ivory">
                      • <strong>{loc(st.title, lang)}</strong> ({st.section})
                    </div>
                  ))}
                  {(crossCompare.verses_by_work[w] || []).slice(0, 2).map((v) => (
                    <div key={v.verse_id} className="mt-0.5 text-[11px] text-sage dark:text-sage-soft">
                      Ref: {v.canonical_ref}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Suggested Real-Life Situations */}
      <div className="flex flex-wrap gap-2">
        {SUGGESTED_PROMPTS[lang].map((chip) => (
          <button
            key={chip.label}
            type="button"
            onClick={() =>
              void submitQuery({
                query: chip.text,
                workFilter,
                mode,
                childrenSimple,
                dharmaDecision,
              })
            }
            className="rounded-full border border-gold/40 bg-ivory-card px-3.5 py-1.5 text-xs font-medium text-navy transition hover:border-saffron hover:bg-saffron/10 dark:border-gold/30 dark:bg-navy-card dark:text-ivory"
          >
            {chip.label}
          </button>
        ))}
        {thread.length > 0 && (
          <button
            type="button"
            onClick={() => {
              abortRef.current?.abort();
              setThread([]);
              setHistory([]);
              setQuery("");
              setActiveDraftQuery("");
            }}
            className="ml-auto rounded-full border border-gold/35 px-3 py-1.5 text-xs font-medium text-navy/75 hover:border-saffron hover:text-saffron dark:text-ivory/75"
          >
            {t.clearHistory}
          </button>
        )}
      </div>

      {/* Prior Turns in Multi-Turn Conversation */}
      {priorEntries.map((entry) => {
        const st = entry.response.primary_story?.story;
        return (
          <div key={entry.id} className="space-y-2 border-l-2 border-gold/30 pl-3">
            <div className="ml-auto max-w-2xl rounded-xl border border-gold/30 bg-navy/90 px-3.5 py-2 text-xs text-ivory dark:bg-navy-light">
              {entry.query}
            </div>
            {st && (
              <div className="rounded-xl border border-gold/25 bg-ivory-card/80 p-3 text-xs text-navy dark:bg-navy-card dark:text-ivory">
                <span className="font-semibold text-gold">{loc(st.title, lang)}</span>{" "}
                <span className="text-navy/65 dark:text-ivory/65">
                  ({st.source_work} · {st.section})
                </span>
                <p className="mt-1 line-clamp-2 text-navy/85 dark:text-ivory/85">
                  {loc(st.summary, lang)}
                </p>
              </div>
            )}
          </div>
        );
      })}

      {/* Current Submitting Turn */}
      {(loading ? activeDraftQuery : latestEntry?.query) && (
        <div className="ml-auto max-w-2xl rounded-2xl rounded-br-sm border border-gold/40 bg-navy px-4 py-3 text-sm text-ivory shadow-sm dark:bg-navy-light">
          <div className="mb-0.5 text-[10px] font-semibold uppercase tracking-wider text-gold">
            Your Situation
          </div>
          <p className="leading-relaxed">{loading ? activeDraftQuery : latestEntry?.query}</p>
        </div>
      )}

      {loading && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-gold/35 bg-ivory-card p-5 text-sm text-navy/85 dark:bg-navy-card dark:text-ivory/85">
          <span>Finding authentic story, verified passages, and contextual guidance...</span>
          <button
            type="button"
            onClick={handleStopGeneration}
            className="inline-flex items-center gap-1 rounded-lg border border-saffron px-3 py-1 text-xs font-semibold text-saffron hover:bg-saffron/10"
          >
            <Square className="h-3 w-3" /> Stop generation
          </button>
        </div>
      )}

      {errorMsg && (
        <div className="rounded-xl border border-saffron bg-saffron/10 p-4 text-sm text-navy dark:text-ivory">
          {errorMsg}
        </div>
      )}

      {/* Latest Structured Response */}
      {!loading && latestEntry && latestEntry.response.status === "crisis_priority" && (
        <div className="rounded-2xl border-2 border-saffron bg-saffron/15 p-5 text-navy dark:text-ivory">
          <div className="flex items-center gap-2 text-lg font-bold">
            <AlertTriangle className="h-5 w-5 text-saffron" />
            {t.crisisTitle}
          </div>
          <p className="mt-2 text-sm leading-relaxed">{t.crisisBody}</p>
        </div>
      )}

      {!loading &&
        latestEntry &&
        (latestEntry.response.status === "no_match" ||
          latestEntry.response.status === "invalid_input") && (
          <div className="rounded-2xl border border-gold/40 bg-ivory-card p-5 text-sm text-navy dark:bg-navy-card dark:text-ivory">
            {latestEntry.response.error_key === "unknown_verse_ref"
              ? t.unknownRefNotice
              : t.noMatchNotice}
          </div>
        )}

      {!loading &&
        latestEntry &&
        latestEntry.response.status === "ok" &&
        latestEntry.response.primary_story && (() => {
          const response = latestEntry.response;
          const storyObj = response.primary_story!.story;
          const isKurukshetraOrGita =
            storyObj.source_work === "Bhagavad Gita" ||
            storyObj.characters.includes("Arjuna") ||
            storyObj.characters.includes("Krishna");

          return (
            <article className="space-y-4 rounded-2xl border border-gold/40 bg-ivory-card p-5 shadow-sm dark:border-gold/30 dark:bg-navy-card">
              {response.requires_professional_note && (
                <div className="rounded-xl border border-sage/40 bg-sage-soft px-3.5 py-2.5 text-xs text-sage dark:bg-sage/20 dark:text-sage-soft">
                  {t.medicalNote}
                </div>
              )}

              {/* Meta & Source Distinction */}
              <div className="flex flex-wrap items-center gap-2">
                {response.detected_themes.map((th) => (
                  <span
                    key={th}
                    className="rounded-full bg-gold/20 px-2.5 py-0.5 text-xs font-medium text-navy dark:text-gold"
                  >
                    {th.replace(/_/g, " ")}
                  </span>
                ))}
                {response.is_followup && (
                  <span className="rounded-full bg-sage/15 px-2.5 py-0.5 text-xs font-semibold text-sage dark:text-sage-soft">
                    Follow-up context kept
                  </span>
                )}
                <span className="ml-auto text-[11px] text-navy/60 dark:text-ivory/60">
                  {response.explanation?.retrieval_strategy} • {response.response_latency_ms} ms
                </span>
              </div>

              {/* 1. Understanding Your Situation */}
              {response.mode !== "story_only" && (
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-saffron">
                    Understanding Your Situation (AI Reflection)
                  </h3>
                  <p className="mt-1 whitespace-pre-line text-sm leading-relaxed text-navy dark:text-ivory/90">
                    {response.generated_synthesis}
                  </p>
                </div>
              )}

              {isKurukshetraOrGita && (
                <div className="overflow-hidden rounded-xl border border-gold/35">
                  <img
                    src="./assets/story-kurukshetra-dharma.jpg"
                    alt="Krishna and Arjuna dialogue illustration"
                    className="h-48 w-full object-cover object-center sm:h-60"
                  />
                </div>
              )}

              {/* 2. A Story for You */}
              <div className="space-y-2.5">
                <div>
                  <h3 className="text-base font-bold text-navy dark:text-ivory">
                    A Story for You — {loc(storyObj.title, lang)}
                  </h3>
                  <p className="mt-0.5 text-xs font-medium text-navy/65 dark:text-ivory/65">
                    {storyObj.source_work} • {storyObj.section} • Characters:{" "}
                    {storyObj.characters.join(", ")}
                  </p>
                </div>
                <p className="text-sm leading-relaxed text-navy dark:text-ivory/90">
                  {loc(storyObj.summary, lang)}
                </p>

                {response.mode !== "concise" && (
                  <div className="grid grid-cols-1 gap-2.5 rounded-xl border border-gold/25 bg-ivory/80 p-3 text-xs dark:bg-navy/70 sm:grid-cols-3">
                    <div>
                      <span className="font-semibold text-gold">Conflict: </span>
                      <span className="text-navy/85 dark:text-ivory/85">
                        {loc(storyObj.central_conflict, lang)}
                      </span>
                    </div>
                    <div>
                      <span className="font-semibold text-saffron">Decision: </span>
                      <span className="text-navy/85 dark:text-ivory/85">
                        {loc(storyObj.decisions_taken, lang)}
                      </span>
                    </div>
                    <div>
                      <span className="font-semibold text-sage dark:text-sage-soft">
                        Consequence:{" "}
                      </span>
                      <span className="text-navy/85 dark:text-ivory/85">
                        {loc(storyObj.consequences, lang)}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              {/* 3. Scriptural Wisdom */}
              <div className="space-y-2">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-gold">
                  Scriptural Wisdom (Verified Canonical Passages)
                </h4>
                {response.supporting_verses.map((v) => (
                  <VerseCard
                    key={v.verse_id}
                    verse={v}
                    lang={lang}
                    saved={savedVerseIds.includes(v.verse_id)}
                    onToggleSave={(vid) => onBookmark("verse", vid)}
                    onListen={(txt) => speakBrowserText(txt, lang)}
                    compact={response.mode === "concise" || response.mode === "story_only"}
                  />
                ))}
              </div>

              {/* 4, 5 & 6. Connection to Your Life, Practical Guidance, Reflection */}
              {response.mode !== "story_only" && (
                <div className="space-y-3 rounded-xl bg-ivory p-4 dark:bg-navy">
                  <div>
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-saffron">
                      Connection to Your Life
                    </h4>
                    <p className="mt-1 text-sm leading-relaxed text-navy dark:text-ivory/90">
                      {loc(storyObj.modern_applications, lang)}
                    </p>
                  </div>

                  <div className="grid grid-cols-1 gap-4 border-t border-gold/20 pt-3 sm:grid-cols-2">
                    <div>
                      <h4 className="text-sm font-semibold text-sage dark:text-sage-soft">
                        Practical Guidance
                      </h4>
                      <ul className="mt-1.5 list-disc space-y-1 pl-4 text-sm text-navy dark:text-ivory/90">
                        {(storyObj.practical_actions[lang] || storyObj.practical_actions.en).map(
                          (act, i) => (
                            <li key={i}>{act}</li>
                          )
                        )}
                      </ul>
                    </div>
                    <div>
                      <h4 className="text-sm font-semibold text-saffron">Reflection</h4>
                      <p className="mt-1.5 text-sm italic text-navy dark:text-ivory/90">
                        {loc(storyObj.reflection_question, lang)}
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* 7. Related Wisdom */}
              {(response.additional_verses.length > 0 ||
                response.cross_scripture_verses.length > 0) &&
                response.mode !== "story_only" && (
                  <details className="rounded-xl border border-gold/30 p-3">
                    <summary className="cursor-pointer text-xs font-semibold text-navy dark:text-gold">
                      Related Wisdom & Cross-Scripture Passages (
                      {response.additional_verses.length + response.cross_scripture_verses.length})
                    </summary>
                    <div className="mt-3 space-y-2">
                      {[...response.additional_verses, ...response.cross_scripture_verses].map(
                        (rv) => (
                          <VerseCard key={rv.verse_id} verse={rv} lang={lang} compact />
                        )
                      )}
                    </div>
                  </details>
                )}

              {/* 8. Sources & Verification Audit */}
              {response.explanation && (
                <details
                  open={response.mode === "research"}
                  className="rounded-xl border border-gold/30 p-3"
                >
                  <summary className="flex cursor-pointer items-center gap-1.5 text-xs font-semibold text-navy dark:text-gold">
                    <Sparkles className="h-3.5 w-3.5" />
                    Sources & Verification Audit ({response.explanation.retrieval_strategy})
                  </summary>
                  <div className="mt-2 space-y-1 text-xs text-navy/80 dark:text-ivory/80">
                    <p className="flex items-center gap-1.5 text-sage dark:text-sage-soft">
                      <ShieldCheck className="h-3.5 w-3.5" />
                      Original scriptural quotations are retrieved verbatim from public-domain
                      datasets; practical reflection is educational AI synthesis.
                    </p>
                    <p>
                      Cited:{" "}
                      {[
                        ...response.supporting_verses,
                        ...response.additional_verses,
                        ...response.cross_scripture_verses,
                      ]
                        .map((v) => v.canonical_ref)
                        .join(" · ")}
                    </p>
                    <p>
                      BM25 rank: {response.explanation.bm25_rank ?? "-"} · TF-IDF rank:{" "}
                      {response.explanation.tfidf_rank ?? "-"} · Semantic (
                      {response.explanation.semantic_backend}) rank:{" "}
                      {response.explanation.semantic_rank ?? "-"} · Citations verified:{" "}
                      {String(response.citations_verified)}
                    </p>
                  </div>
                </details>
              )}

              {/* Full Interactive Audio Narration Controls (Section 12) */}
              <AudioPlayerBar
                lang={lang}
                fullText={`${response.generated_synthesis}. ${loc(storyObj.summary, lang)}. ${loc(
                  storyObj.modern_applications,
                  lang
                )}`}
                storyText={loc(storyObj.summary, lang)}
                meaningText={
                  response.supporting_verses[0]
                    ? loc(response.supporting_verses[0].meanings, lang)
                    : loc(storyObj.modern_applications, lang)
                }
              />

              {/* Action Row */}
              <div className="flex flex-wrap items-center gap-2 border-t border-gold/25 pt-3 text-xs">
                <button
                  type="button"
                  onClick={() =>
                    speakBrowserText(
                      `${loc(storyObj.summary, lang)}. ${loc(storyObj.modern_applications, lang)}`,
                      lang
                    )
                  }
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  <Volume2 className="h-3.5 w-3.5 text-saffron" />
                  {t.listen}
                </button>
                <button
                  type="button"
                  onClick={stopBrowserSpeech}
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-2.5 py-1.5 text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  <Square className="h-3 w-3" /> {t.stopAudio}
                </button>
                <button
                  type="button"
                  onClick={() =>
                    void submitQuery({
                      query: latestEntry.query,
                      workFilter,
                      mode,
                      childrenSimple,
                      dharmaDecision,
                    })
                  }
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  <RefreshCw className="h-3.5 w-3.5 text-gold" />
                  Regenerate
                </button>
                <button
                  type="button"
                  onClick={() => onBookmark("story", storyObj.story_id)}
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  <Bookmark className="h-3.5 w-3.5 text-gold" />
                  {savedStoryIds.includes(storyObj.story_id) ? t.saved : t.save}
                </button>
                <button
                  type="button"
                  onClick={() => void handleCopyAnswer(latestEntry)}
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  {copiedId === latestEntry.id ? (
                    <Check className="h-3.5 w-3.5 text-sage" />
                  ) : (
                    <Copy className="h-3.5 w-3.5" />
                  )}
                  {copiedId === latestEntry.id ? "Copied" : t.copy}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    if (navigator.share) {
                      void navigator
                        .share({
                          title: loc(storyObj.title, lang),
                          text: `${loc(storyObj.title, lang)} — ${loc(
                            storyObj.reflection_question,
                            lang
                          )}`,
                        })
                        .catch(() => {});
                    } else {
                      void handleCopyAnswer(latestEntry);
                    }
                  }}
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  <Share2 className="h-3.5 w-3.5" />
                  {t.share}
                </button>
                <button
                  type="button"
                  onClick={async () => {
                    await api.sendFeedback(true).catch(() => {});
                    setFeedbackSent("helpful");
                  }}
                  className={`ml-auto inline-flex min-h-[36px] items-center gap-1 rounded-lg border px-3 py-1.5 font-medium ${
                    feedbackSent === "helpful"
                      ? "border-sage bg-sage text-white"
                      : "border-gold/35 text-navy dark:text-ivory"
                  }`}
                >
                  <ThumbsUp className="h-3.5 w-3.5" />
                  {t.helpful}
                </button>
                <button
                  type="button"
                  onClick={async () => {
                    await api.sendFeedback(false).catch(() => {});
                    setFeedbackSent("issue");
                  }}
                  className={`inline-flex min-h-[36px] items-center gap-1 rounded-lg border px-3 py-1.5 font-medium ${
                    feedbackSent === "issue"
                      ? "border-saffron bg-saffron text-white"
                      : "border-gold/35 text-navy dark:text-ivory"
                  }`}
                >
                  <Flag className="h-3.5 w-3.5" />
                  {t.reportIssue}
                </button>
              </div>
            </article>
          );
        })()}

      {/* Persistent Bottom Conversational Composer with Stop Generation */}
      <div className="sticky bottom-16 z-10 md:bottom-2">
        <QuestionComposer
          lang={lang}
          value={query}
          onChange={setQuery}
          workFilter={workFilter}
          onWorkFilterChange={setWorkFilter}
          mode={mode}
          onModeChange={setMode}
          childrenSimple={childrenSimple}
          onChildrenSimpleChange={setChildrenSimple}
          dharmaDecision={dharmaDecision}
          onDharmaDecisionChange={setDharmaDecision}
          onSubmit={submitQuery}
          onStop={handleStopGeneration}
          loading={loading}
          capabilities={capabilities}
          compactHint
        />
      </div>
    </div>
  );
};
