import React, { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  Bookmark,
  Check,
  Copy,
  FileUp,
  Flag,
  Mic,
  Send,
  Share2,
  Sparkles,
  Square,
  ThumbsUp,
  Volume2,
} from "lucide-react";
import { api, fileToBase64 } from "../api";
import { VerseCard } from "../components/VerseCard";
import { UI_COPY, loc, speakBrowserText, stopBrowserSpeech } from "../i18n";
import { ConversationTurn, GuidanceResponse, Lang, ResponseMode } from "../types";

interface AskPageProps {
  lang: Lang;
  sessionId?: string;
  savedStoryIds: string[];
  savedVerseIds: string[];
  askIntent?: "problem" | "voice" | "scan" | null;
  onClearIntent?: () => void;
  onBookmark: (kind: "story" | "verse", itemId: string) => void;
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
      text: "I lose my temper easily over small things and hurt people close to me.",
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
  askIntent,
  onClearIntent,
  onBookmark,
}) => {
  const t = UI_COPY[lang];
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<ResponseMode>("detailed");
  const [workFilter, setWorkFilter] = useState("all");
  const [childrenSimple, setChildrenSimple] = useState(false);
  const [dharmaDecision, setDharmaDecision] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [response, setResponse] = useState<GuidanceResponse | null>(null);
  const [history, setHistory] = useState<ConversationTurn[]>([]);
  const [uploadNotice, setUploadNotice] = useState("");
  const [ocrPreviewB64, setOcrPreviewB64] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState<"helpful" | "issue" | null>(null);
  const [listeningMic, setListeningMic] = useState(false);

  useEffect(() => {
    if (!askIntent) return;
    if (askIntent === "scan") {
      setUploadNotice("Ready to scan: click 'Scan / Upload' below to select a handwritten photo or .txt/.docx/.pdf.");
    } else if (askIntent === "voice") {
      setUploadNotice("Ready for voice: click 'Voice' below to dictate in EN / TE / HI (editable before submitting).");
    } else if (askIntent === "problem") {
      textareaRef.current?.focus();
    }
    onClearIntent?.();
  }, [askIntent, onClearIntent]);

  const submitQuery = async (overrideText?: string) => {
    const q = (overrideText ?? query).trim();
    if (!q) return;
    setLoading(true);
    setErrorMsg("");
    setCopied(false);
    setFeedbackSent(null);
    try {
      const effectiveMode: ResponseMode = childrenSimple
        ? "story_only"
        : dharmaDecision && mode === "detailed"
          ? "research"
          : mode;
      const effectiveQuery = dharmaDecision ? `Ethical dharma dilemma: ${q}` : q;
      const res = await api.askGuidance(
        {
          query: effectiveQuery,
          language: lang,
          mode: effectiveMode,
          work_filter: workFilter,
          history,
        },
        sessionId
      );
      setResponse(res);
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
      setErrorMsg(err instanceof Error ? err.message : "Unable to reach guidance backend.");
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (ev: React.ChangeEvent<HTMLInputElement>) => {
    const file = ev.target.files?.[0];
    if (!file) return;
    setUploadNotice("");
    setOcrPreviewB64(null);
    try {
      const b64 = await fileToBase64(file);
      const ext = file.name.toLowerCase();
      if (ext.endsWith(".png") || ext.endsWith(".jpg") || ext.endsWith(".jpeg")) {
        const ocr = await api.scanImageOcr(b64, lang);
        if (ocr.preprocessed_png_base64) {
          setOcrPreviewB64(ocr.preprocessed_png_base64);
        }
        if (ocr.extracted_text) {
          setQuery(ocr.extracted_text);
        }
        setUploadNotice(
          ocr.status === "ok"
            ? "Handwritten text extracted — please review before submitting."
            : ocr.message || `OCR status: ${ocr.status}`
        );
      } else {
        const doc = await api.uploadDocument(file.name, b64);
        if (!doc.ok) {
          setUploadNotice(`Upload rejected (${doc.error_code || "invalid_file"}).`);
        } else {
          if (doc.extracted_text) setQuery(doc.extracted_text);
          setUploadNotice(
            doc.injection_stripped
              ? "Document extracted & prompt-injection lines stripped. Review before submitting."
              : doc.warnings[0] || "Document extracted cleanly — please review before submitting."
          );
        }
      }
    } catch (err) {
      setUploadNotice(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      ev.target.value = "";
    }
  };

  const handleVoiceMic = () => {
    const win = window as unknown as {
      SpeechRecognition?: new () => {
        lang: string;
        interimResults: boolean;
        onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        onend: () => void;
        start: () => void;
      };
      webkitSpeechRecognition?: new () => {
        lang: string;
        interimResults: boolean;
        onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        onend: () => void;
        start: () => void;
      };
    };
    const Rec = win.SpeechRecognition || win.webkitSpeechRecognition;
    if (!Rec) {
      setUploadNotice(
        "Browser live SpeechRecognition is unavailable here (and local faster-whisper is not installed on server). Type your question or upload a document."
      );
      return;
    }
    const recognition = new Rec();
    recognition.lang = lang === "te" ? "te-IN" : lang === "hi" ? "hi-IN" : "en-IN";
    recognition.interimResults = false;
    setListeningMic(true);
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || "";
      if (transcript) {
        setQuery((prev) => (prev ? `${prev} ${transcript}` : transcript));
      }
    };
    recognition.onerror = () => {
      setListeningMic(false);
      setUploadNotice("Microphone capture cancelled or unavailable — type and review below.");
    };
    recognition.onend = () => setListeningMic(false);
    recognition.start();
  };

  const handleCopyAnswer = async () => {
    if (!response?.primary_story) return;
    const st = response.primary_story.story;
    const verse = response.supporting_verses[0];
    const text = [
      `ADHI TATTVA — ${loc(st.title, lang)}`,
      loc(st.summary, lang),
      verse ? `${verse.canonical_ref}\n${verse.sanskrit_devanagari}\n${loc(verse.meanings, lang)}` : "",
      `Practical Guidance: ${loc(st.modern_applications, lang)}`,
      `Reflection: ${loc(st.reflection_question, lang)}`,
    ]
      .filter(Boolean)
      .join("\n\n");
    await navigator.clipboard?.writeText(text).catch(() => {});
    setCopied(true);
  };

  const storyObj = response?.primary_story?.story || null;
  const isKurukshetraOrGita =
    storyObj?.source_work === "Bhagavad Gita" ||
    storyObj?.characters.includes("Arjuna") ||
    storyObj?.characters.includes("Krishna");

  return (
    <div className="space-y-5">
      {/* Suggested Real-Life Situations */}
      <div className="flex flex-wrap gap-2">
        {SUGGESTED_PROMPTS[lang].map((chip) => (
          <button
            key={chip.label}
            type="button"
            onClick={() => {
              setQuery(chip.text);
              void submitQuery(chip.text);
            }}
            className="rounded-full border border-gold/40 bg-ivory-card px-3.5 py-1.5 text-xs font-medium text-navy transition hover:border-saffron hover:bg-saffron/10 dark:border-gold/30 dark:bg-navy-card dark:text-ivory"
          >
            {chip.label}
          </button>
        ))}
      </div>

      {/* ChatGPT-simple Composer Card with Inline Image/Doc & Voice Controls */}
      <div className="rounded-2xl border border-gold/45 bg-ivory-card p-4 shadow-sm dark:border-gold/30 dark:bg-navy-card">
        <div className="mb-3 flex flex-wrap items-center gap-2 text-xs">
          <select
            aria-label="Collection filter"
            value={workFilter}
            onChange={(e) => setWorkFilter(e.target.value)}
            className="rounded-lg border border-gold/40 bg-ivory px-2.5 py-1.5 font-medium text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="all">All Verified Sources</option>
            <option value="Bhagavad Gita">Bhagavad Gita</option>
            <option value="Valmiki Ramayana">Valmiki Ramayana</option>
            <option value="Mahabharata">Mahabharata</option>
            <option value="Pancha Mahakavyas">Pancha Mahakavyas</option>
          </select>

          <select
            aria-label="Response mode"
            value={mode}
            onChange={(e) => setMode(e.target.value as ResponseMode)}
            className="rounded-lg border border-gold/40 bg-ivory px-2.5 py-1.5 font-medium text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="detailed">Detailed Guidance</option>
            <option value="concise">Concise</option>
            <option value="story_only">Simple / Story Only</option>
            <option value="research">Research & Citations</option>
          </select>

          <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-gold/40 px-2.5 py-1.5 font-medium text-navy dark:text-ivory">
            <input
              type="checkbox"
              checked={childrenSimple}
              onChange={(e) => setChildrenSimple(e.target.checked)}
              className="accent-saffron"
            />
            Children&apos;s Story View
          </label>

          <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-gold/40 px-2.5 py-1.5 font-medium text-navy dark:text-ivory">
            <input
              type="checkbox"
              checked={dharmaDecision}
              onChange={(e) => setDharmaDecision(e.target.checked)}
              className="accent-sage"
            />
            Dharma Decision Mode
          </label>
        </div>

        <textarea
          ref={textareaRef}
          rows={3}
          maxLength={2000}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={t.askPromptPlaceholder}
          className="w-full resize-y rounded-xl border border-gold/35 bg-ivory p-3 text-sm text-navy placeholder:text-navy/50 focus:border-saffron focus:outline-none dark:border-gold/25 dark:bg-navy dark:text-ivory dark:placeholder:text-ivory/50"
        />

        {uploadNotice && (
          <div className="mt-2 rounded-lg border border-gold/40 bg-ivory-soft px-3 py-2 text-xs text-navy dark:bg-navy-light dark:text-ivory">
            {uploadNotice}
          </div>
        )}

        {ocrPreviewB64 && (
          <div className="mt-2">
            <img
              src={`data:image/png;base64,${ocrPreviewB64}`}
              alt="Otsu preprocessed scan preview"
              className="max-h-36 rounded-lg border border-gold/40"
            />
          </div>
        )}

        <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <input
              ref={fileInputRef}
              type="file"
              accept=".png,.jpg,.jpeg,.txt,.docx,.pdf"
              onChange={handleFileUpload}
              className="hidden"
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              title="Upload photo of handwritten text or .txt/.docx/.pdf"
              className="inline-flex min-h-[40px] items-center gap-1.5 rounded-xl border border-gold/40 px-3 py-1.5 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
            >
              <FileUp className="h-4 w-4 text-saffron" />
              Scan / Upload
            </button>
            <button
              type="button"
              onClick={handleVoiceMic}
              className={`inline-flex min-h-[40px] items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-medium ${
                listeningMic
                  ? "border-saffron bg-saffron text-white"
                  : "border-gold/40 text-navy hover:bg-gold/15 dark:text-ivory"
              }`}
            >
              <Mic className="h-4 w-4" />
              {listeningMic ? "Listening..." : "Voice"}
            </button>
            {history.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setHistory([]);
                  setResponse(null);
                  setQuery("");
                }}
                className="min-h-[40px] rounded-xl border border-gold/30 px-3 py-1.5 text-xs text-navy/75 hover:bg-gold/10 dark:text-ivory/75"
              >
                New Chat
              </button>
            )}
          </div>

          <button
            type="button"
            disabled={loading || !query.trim()}
            onClick={() => submitQuery()}
            className="inline-flex min-h-[44px] items-center gap-2 rounded-full bg-saffron px-5 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-saffron-deep disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Send className="h-4 w-4" />
            {loading ? "Thinking..." : "Ask Tattva"}
          </button>
        </div>
      </div>

      {errorMsg && (
        <div className="rounded-xl border border-saffron bg-saffron/10 p-4 text-sm text-navy dark:text-ivory">
          {errorMsg}
        </div>
      )}

      {/* Structured Response Card matching Image 5 */}
      {response && response.status === "crisis_priority" && (
        <div className="rounded-2xl border-2 border-saffron bg-saffron/15 p-5 text-navy dark:text-ivory">
          <div className="flex items-center gap-2 text-lg font-bold">
            <AlertTriangle className="h-5 w-5 text-saffron" />
            {t.crisisTitle}
          </div>
          <p className="mt-2 text-sm leading-relaxed">{t.crisisBody}</p>
        </div>
      )}

      {response && (response.status === "no_match" || response.status === "invalid_input") && (
        <div className="rounded-2xl border border-gold/40 bg-ivory-card p-5 text-sm text-navy dark:bg-navy-card dark:text-ivory">
          {response.error_key === "unknown_verse_ref" ? t.unknownRefNotice : t.noMatchNotice}
        </div>
      )}

      {response && response.status === "ok" && storyObj && (
        <article className="space-y-4 rounded-2xl border border-gold/40 bg-ivory-card p-5 shadow-sm dark:border-gold/30 dark:bg-navy-card">
          {response.requires_professional_note && (
            <div className="rounded-xl border border-sage/40 bg-sage-soft px-3.5 py-2.5 text-xs text-sage dark:bg-sage/20 dark:text-sage-soft">
              {t.medicalNote}
            </div>
          )}

          {/* Meta badges */}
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

          {response.mode !== "story_only" && (
            <div>
              <h3 className="text-sm font-semibold uppercase tracking-wide text-saffron">
                Understanding your situation
              </h3>
              <p className="mt-1 whitespace-pre-line text-sm leading-relaxed text-navy dark:text-ivory/90">
                {response.generated_synthesis}
              </p>
            </div>
          )}

          {/* Non-watermarked story artwork for Gita / Kurukshetra */}
          {isKurukshetraOrGita && (
            <div className="overflow-hidden rounded-xl border border-gold/35">
              <img
                src="./assets/story-kurukshetra-dharma.jpg"
                alt="Krishna and Arjuna dialogue illustration"
                className="h-52 w-full object-cover object-center sm:h-64"
              />
            </div>
          )}

          <div>
            <h3 className="text-base font-bold text-navy dark:text-ivory">
              A relevant story — {loc(storyObj.title, lang)}
            </h3>
            <p className="mt-1 text-xs font-medium text-navy/65 dark:text-ivory/65">
              {storyObj.source_work} • {storyObj.section}
            </p>
            <p className="mt-2 text-sm leading-relaxed text-navy dark:text-ivory/90">
              {loc(storyObj.summary, lang)}
            </p>
          </div>

          <div className="space-y-3">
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

          {response.mode !== "story_only" && (
            <div className="grid grid-cols-1 gap-4 rounded-xl bg-ivory p-4 dark:bg-navy sm:grid-cols-2">
              <div>
                <h4 className="text-sm font-semibold text-sage dark:text-sage-soft">
                  Apply this wisdom to your life
                </h4>
                <ul className="mt-2 list-disc space-y-1 pl-4 text-sm text-navy dark:text-ivory/90">
                  {(storyObj.practical_actions[lang] || storyObj.practical_actions.en).map(
                    (act, i) => (
                      <li key={i}>{act}</li>
                    )
                  )}
                </ul>
              </div>
              <div>
                <h4 className="text-sm font-semibold text-saffron">Reflection Question</h4>
                <p className="mt-2 text-sm italic text-navy dark:text-ivory/90">
                  {loc(storyObj.reflection_question, lang)}
                </p>
              </div>
            </div>
          )}

          {response.cross_scripture_verses.length > 0 && response.mode !== "story_only" && (
            <details className="rounded-xl border border-gold/30 p-3">
              <summary className="cursor-pointer text-xs font-semibold text-navy dark:text-gold">
                Cross-Scripture Perspectives ({response.cross_scripture_verses.length})
              </summary>
              <div className="mt-3 space-y-2">
                {response.cross_scripture_verses.map((cv) => (
                  <VerseCard key={cv.verse_id} verse={cv} lang={lang} compact />
                ))}
              </div>
            </details>
          )}

          {response.explanation && (
            <details open={response.mode === "research"} className="rounded-xl border border-gold/30 p-3">
              <summary className="flex cursor-pointer items-center gap-1.5 text-xs font-semibold text-navy dark:text-gold">
                <Sparkles className="h-3.5 w-3.5" />
                Retrieval & Verification Audit ({response.explanation.retrieval_strategy})
              </summary>
              <p className="mt-2 text-xs text-navy/80 dark:text-ivory/80">
                BM25 rank: {response.explanation.bm25_rank ?? "-"} · TF-IDF rank:{" "}
                {response.explanation.tfidf_rank ?? "-"} · Semantic ({response.explanation.semantic_backend}) rank:{" "}
                {response.explanation.semantic_rank ?? "-"} · RRF score: {response.explanation.rrf_score} ·
                Citations verified: {String(response.citations_verified)}
              </p>
            </details>
          )}

          {/* Action Row matching Image 5 */}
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
              <Square className="h-3 w-3" /> Stop
            </button>
            <button
              type="button"
              onClick={() => onBookmark("story", storyObj.story_id)}
              className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
            >
              <Bookmark className="h-3.5 w-3.5 text-gold" />
              {savedStoryIds.includes(storyObj.story_id) ? "Saved" : t.save}
            </button>
            <button
              type="button"
              onClick={handleCopyAnswer}
              className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1.5 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-sage" /> : <Copy className="h-3.5 w-3.5" />}
              {copied ? "Copied" : t.copy}
            </button>
            <button
              type="button"
              onClick={() => {
                if (navigator.share) {
                  void navigator
                    .share({
                      title: loc(storyObj.title, lang),
                      text: `${loc(storyObj.title, lang)} — ${loc(storyObj.reflection_question, lang)}`,
                    })
                    .catch(() => {});
                } else {
                  void handleCopyAnswer();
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
      )}
    </div>
  );
};
