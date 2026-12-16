import React, { useEffect, useState } from "react";
import { BookOpen, Download, HelpCircle, Users, Volume2 } from "lucide-react";
import { api } from "../api";
import { KnowledgeGraphView } from "../components/KnowledgeGraphView";
import { VerseCard } from "../components/VerseCard";
import { loc, speakBrowserText } from "../i18n";
import { CharacterProfile, Lang, StoryRecord, VerseRecord } from "../types";

export const LibraryPage: React.FC<{
  lang: Lang;
  savedVerseIds: string[];
  onToggleSaveVerse: (vid: string) => void;
}> = ({ lang, savedVerseIds, onToggleSaveVerse }) => {
  const [work, setWork] = useState("all");
  const [verses, setVerses] = useState<VerseRecord[]>([]);
  const [search, setSearch] = useState("");

  useEffect(() => {
    void api
      .getVerses(work, 100)
      .then((res) => setVerses(res.items))
      .catch(() => {});
  }, [work]);

  const filtered = verses.filter((v) => {
    if (!search.trim()) return true;
    const q = search.toLowerCase();
    return (
      v.canonical_ref.toLowerCase().includes(q) ||
      v.work.toLowerCase().includes(q) ||
      loc(v.meanings, lang).toLowerCase().includes(q) ||
      v.transliteration_iast.toLowerCase().includes(q)
    );
  });

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <BookOpen className="h-5 w-5 text-gold" />
        <h2 className="text-lg font-bold text-navy dark:text-ivory">Verified Scripture Library</h2>
        <div className="ml-auto flex flex-wrap gap-2">
          <select
            aria-label="Filter collection"
            value={work}
            onChange={(e) => setWork(e.target.value)}
            className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="all">All Collections (51)</option>
            <option value="Bhagavad Gita">Bhagavad Gita</option>
            <option value="Valmiki Ramayana">Valmiki Ramayana</option>
            <option value="Mahabharata">Mahabharata</option>
            <option value="Pancha Mahakavyas">Pancha Mahakavyas</option>
          </select>
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter verse, ref, meaning..."
            className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs text-navy dark:bg-navy dark:text-ivory"
          />
        </div>
      </div>

      <div className="space-y-3">
        {filtered.map((v) => (
          <VerseCard
            key={v.verse_id}
            verse={v}
            lang={lang}
            saved={savedVerseIds.includes(v.verse_id)}
            onToggleSave={onToggleSaveVerse}
            onListen={(txt) => speakBrowserText(txt, lang)}
          />
        ))}
      </div>
    </div>
  );
};

export const StoriesAndGraphPage: React.FC<{
  lang: Lang;
  savedStoryIds: string[];
  onToggleSaveStory: (sid: string) => void;
}> = ({ lang, savedStoryIds, onToggleSaveStory }) => {
  const [subTab, setSubTab] = useState<"stories" | "characters" | "graph">("stories");
  const [stories, setStories] = useState<StoryRecord[]>([]);
  const [characters, setCharacters] = useState<CharacterProfile[]>([]);
  const [selectedTheme, setSelectedTheme] = useState("all");

  useEffect(() => {
    void api.getStories(selectedTheme, "all").then((r) => setStories(r.items)).catch(() => {});
  }, [selectedTheme]);

  useEffect(() => {
    void api.getCharacters().then((r) => setCharacters(r.items)).catch(() => {});
  }, []);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        {(
          [
            ["stories", "Story Explorer (23)"],
            ["characters", "Character Explorer"],
            ["graph", "Knowledge Graph"],
          ] as const
        ).map(([k, label]) => (
          <button
            key={k}
            type="button"
            onClick={() => setSubTab(k)}
            className={`min-h-[40px] rounded-xl border px-4 py-2 text-xs font-semibold transition ${
              subTab === k
                ? "border-gold bg-navy text-ivory"
                : "border-gold/35 bg-ivory-card text-navy dark:bg-navy-card dark:text-ivory"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {subTab === "stories" && (
        <div className="space-y-3">
          <div className="rounded-xl border border-gold/35 bg-ivory-card p-3 dark:bg-navy-card">
            <select
              aria-label="Filter theme"
              value={selectedTheme}
              onChange={(e) => setSelectedTheme(e.target.value)}
              className="w-full rounded-lg border border-gold/40 bg-ivory px-3 py-2 text-xs font-medium text-navy dark:bg-navy dark:text-ivory sm:w-auto"
            >
              <option value="all">All 23 Life Situation Themes</option>
              <option value="fear_of_failure">Fear of Failure</option>
              <option value="anxiety_overthinking">Anxiety & Overthinking</option>
              <option value="anger">Anger</option>
              <option value="career_confusion">Career Confusion</option>
              <option value="procrastination">Procrastination</option>
              <option value="family_problems">Family Problems</option>
              <option value="ethical_dilemma">Ethical Dilemma</option>
              <option value="grief">Grief</option>
            </select>
          </div>

          {stories.map((st) => (
            <div
              key={st.story_id}
              className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-bold text-navy dark:text-ivory">{loc(st.title, lang)}</h3>
                <button
                  type="button"
                  onClick={() => onToggleSaveStory(st.story_id)}
                  className="rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy dark:text-ivory"
                >
                  {savedStoryIds.includes(st.story_id) ? "Saved" : "Save Story"}
                </button>
              </div>
              <p className="mt-1 text-xs text-saffron">
                {st.source_work} • {st.section} • {st.characters.join(", ")}
              </p>
              <p className="mt-2 text-sm text-navy/90 dark:text-ivory/90">{loc(st.summary, lang)}</p>
              <p className="mt-2 text-xs text-sage dark:text-sage-soft">
                <strong>Application:</strong> {loc(st.modern_applications, lang)}
              </p>
            </div>
          ))}
        </div>
      )}

      {subTab === "characters" && (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {characters.map((ch) => (
            <div
              key={ch.name}
              className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card"
            >
              <div className="flex items-center gap-2">
                <Users className="h-4 w-4 text-saffron" />
                <h3 className="font-bold text-navy dark:text-ivory">{ch.name}</h3>
              </div>
              <p className="mt-1 text-xs text-navy/70 dark:text-ivory/70">
                Works: {ch.works.join(", ")}
              </p>
              <p className="mt-1.5 text-xs text-sage dark:text-sage-soft">
                Stories: {ch.stories.length} · Verses: {ch.verses.length}
              </p>
            </div>
          ))}
        </div>
      )}

      {subTab === "graph" && (
        <div className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
          <KnowledgeGraphView />
        </div>
      )}
    </div>
  );
};

export const DailyAndLearningPage: React.FC<{
  mode: "daily" | "learning";
  lang: Lang;
  sessionId?: string;
}> = ({ mode, lang, sessionId }) => {
  const [daily, setDaily] = useState<{ date: string; verse: VerseRecord; story: StoryRecord | null } | null>(null);
  const [quiz, setQuiz] = useState<
    {
      question_id: string;
      prompt: string;
      options: string[];
      correct_index: number;
      explanation: string;
      canonical_ref: string;
    }[]
  >([]);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [scoreMsg, setScoreMsg] = useState("");
  const [cards, setCards] = useState<{ track: string; verse: VerseRecord }[]>([]);

  useEffect(() => {
    if (mode === "daily") {
      void api.getDaily().then(setDaily).catch(() => {});
    } else {
      void api.getQuiz(lang).then((r) => setQuiz(r.items)).catch(() => {});
      void api.getFlashcards("all").then((r) => setCards(r.items.slice(0, 6))).catch(() => {});
    }
  }, [mode, lang]);

  if (mode === "daily") {
    return (
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
          <div>
            <h2 className="text-lg font-bold text-navy dark:text-ivory">Daily Shloka & Story</h2>
            <p className="text-xs text-navy/65 dark:text-ivory/65">{daily?.date}</p>
          </div>
          <a
            href="/v1/offline-bundle"
            download="adhi_tattva_offline_corpus.json"
            className="inline-flex min-h-[38px] items-center gap-1.5 rounded-xl border border-gold/45 px-3 py-1.5 text-xs font-semibold text-navy hover:bg-gold/15 dark:text-ivory"
          >
            <Download className="h-3.5 w-3.5 text-saffron" />
            Offline Library (.json)
          </a>
        </div>
        {daily?.verse && (
          <VerseCard
            verse={daily.verse}
            lang={lang}
            onListen={(txt) => speakBrowserText(txt, lang)}
          />
        )}
        {daily?.story && (
          <div className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
            <h3 className="font-bold text-navy dark:text-ivory">{loc(daily.story.title, lang)}</h3>
            <p className="mt-2 text-sm text-navy/90 dark:text-ivory/90">
              {loc(daily.story.summary, lang)}
            </p>
            <p className="mt-2 text-xs italic text-saffron">
              Reflection: {loc(daily.story.reflection_question, lang)}
            </p>
          </div>
        )}
      </div>
    );
  }

  const submitQuiz = async () => {
    let score = 0;
    quiz.forEach((q) => {
      if (answers[q.question_id] === q.correct_index) score += 1;
    });
    setScoreMsg(`Score: ${score} / ${quiz.length}`);
    if (sessionId && quiz.length > 0) {
      await api.recordQuiz(sessionId, score, quiz.length).catch(() => {});
    }
  };

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <div className="flex items-center gap-2">
          <HelpCircle className="h-5 w-5 text-saffron" />
          <h2 className="text-lg font-bold text-navy dark:text-ivory">
            Sanskrit Flashcards & Verified Wisdom Quiz
          </h2>
        </div>
        <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
          {cards.map((c) => (
            <div
              key={c.verse.verse_id}
              className="rounded-xl border border-gold/30 bg-ivory p-3 dark:bg-navy"
            >
              <span className="text-[11px] font-semibold uppercase text-saffron">
                {c.track} • {c.verse.canonical_ref}
              </span>
              <p className="mt-1 text-sm font-semibold text-navy dark:text-ivory">
                {c.verse.sanskrit_devanagari}
              </p>
              <p className="mt-1 text-xs text-navy/75 dark:text-ivory/75">
                {loc(c.verse.meanings, lang)}
              </p>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <h3 className="font-bold text-navy dark:text-ivory">
          Sanskrit Key Terms & Pronunciation (From Verified Passages)
        </h3>
        <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          {[
            {
              term: "निष्काम कर्म",
              iast: "Niṣkāma Karma (Bhagavad Gita 2.47)",
              en: "Sincere, dedicated action offered without anxious clinging to results.",
              te: "ఫలితాలపై ఆత్రుత లేకుండా నిబద్ధతతో కర్తవ్యాన్ని నిర్వర్తించడం.",
              hi: "फल की चिंता या आसक्ति के बिना पूरी निष्ठा से कर्तव्य कर्म करना।",
            },
            {
              term: "समत्वम्",
              iast: "Samatvam (Bhagavad Gita 2.48)",
              en: "Steadiness and equanimity of mind amidst both success and setback.",
              te: "జయాపజయాలలో మనస్సును సమంగా, స్థిరంగా ఉంచుకోవడం.",
              hi: "सफलता और असफलता दोनों में मन का संतुलन बनाए रखना।",
            },
            {
              term: "अभ्यास • वैराग्य",
              iast: "Abhyāsa & Vairāgya (Bhagavad Gita 6.35)",
              en: "Patient steady practice combined with stepping back from distractions.",
              te: "ఓపికతో కూడిన నిరంతర అభ్యాసం మరియు అనవసర వ్యామోహాలను తగ్గించుకోవడం.",
              hi: "धैर्यपूर्ण निरंतर अभ्यास और अनावश्यक भटकावों से दूरी।",
            },
            {
              term: "अनिर्वेदः",
              iast: "Anirvedaḥ (Valmiki Ramayana 5.12.10)",
              en: "Unbroken spirit — refusing to give in to despair even after repeated hurdles.",
              te: "ఎన్ని ఆటంకాలు ఎదురైనా నిరాశకు లొంగని స్థిరమైన ఉత్సాహం.",
              hi: "कठिनाइयों के बाद भी निराशा को मन पर हावी न होने देना।",
            },
          ].map((item) => (
            <div
              key={item.iast}
              className="rounded-xl border border-gold/30 bg-ivory p-3 dark:bg-navy"
            >
              <div className="flex items-center justify-between gap-2">
                <div>
                  <div className="text-base font-bold text-navy dark:text-ivory">{item.term}</div>
                  <div className="text-[11px] italic text-saffron">{item.iast}</div>
                </div>
                <button
                  type="button"
                  onClick={() => speakBrowserText(item[lang] || item.en, lang)}
                  className="inline-flex min-h-[32px] items-center gap-1 rounded-lg border border-gold/35 px-2 text-xs text-navy dark:text-ivory"
                >
                  <Volume2 className="h-3.5 w-3.5 text-saffron" />
                  Listen
                </button>
              </div>
              <p className="mt-1.5 text-xs text-navy/85 dark:text-ivory/85">{item[lang] || item.en}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="space-y-3 rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <h3 className="font-bold text-navy dark:text-ivory">Reflection & Meaning Self-Check</h3>
        {quiz.map((q, qi) => (
          <div key={q.question_id} className="space-y-1.5 border-b border-gold/20 pb-3">
            <p className="text-sm font-semibold text-navy dark:text-ivory">
              {qi + 1}. {q.prompt}
            </p>
            {q.options.map((opt, oi) => (
              <label key={oi} className="flex cursor-pointer items-center gap-2 text-xs text-navy/90 dark:text-ivory/90">
                <input
                  type="radio"
                  name={q.question_id}
                  checked={answers[q.question_id] === oi}
                  onChange={() => setAnswers((p) => ({ ...p, [q.question_id]: oi }))}
                  className="accent-saffron"
                />
                <span>{opt}</span>
              </label>
            ))}
          </div>
        ))}
        <button
          type="button"
          onClick={submitQuiz}
          className="min-h-[40px] rounded-xl bg-saffron px-4 py-2 text-xs font-semibold text-white hover:bg-saffron-deep"
        >
          Check Answers
        </button>
        {scoreMsg && <p className="text-sm font-bold text-sage dark:text-sage-soft">{scoreMsg}</p>}
      </div>
    </div>
  );
};
