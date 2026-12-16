import React, { useState } from "react";
import {
  BookOpen,
  Bookmark,
  BookmarkCheck,
  Briefcase,
  ChevronDown,
  ChevronUp,
  Compass,
  Flame,
  Heart,
  Leaf,
  Share2,
  Shield,
  ShieldCheck,
  Sparkles,
  Square,
  Target,
  Volume2,
} from "lucide-react";
import { QuestionComposer } from "../components/QuestionComposer";
import { BRAND } from "../config/branding";
import { UI_COPY, loc, speakBrowserText, stopBrowserSpeech } from "../i18n";
import {
  AdminTelemetry,
  ComposerSubmitPayload,
  Lang,
  ResponseMode,
  StoryRecord,
  VerseRecord,
} from "../types";

interface HomePageProps {
  lang: Lang;
  onLangChange: (lang: Lang) => void;
  dailyVerse: VerseRecord | null;
  dailyStory: StoryRecord | null;
  savedVerseIds: string[];
  onToggleSaveVerse: (verseId: string) => void;
  onNavigateTab: (tab: "daily" | "stories", themeFilter?: string) => void;
  onSubmitQuestion: (payload: ComposerSubmitPayload) => void;
  capabilities?: AdminTelemetry["capabilities"] | null;
}

interface LifeCard {
  id: string;
  theme: string;
  icon: React.ReactNode;
  title: Record<Lang, string>;
  sampleQuery: Record<Lang, string>;
}

const PRIMARY_CARDS: LifeCard[] = [
  {
    id: "career",
    theme: "career_confusion",
    icon: <Target className="h-4 w-4 text-gold" />,
    title: { en: "Career & Success", te: "కెరీర్ & విజయం", hi: "करियर और सफलता" },
    sampleQuery: {
      en: "I am working hard, but my friends are getting jobs and I feel confused about my career. What should I do?",
      te: "నేను ఎంతో కష్టపడుతున్నాను కానీ నా స్నేహితులకు ఉద్యోగాలు వస్తున్నాయి, నా కెరీర్ గురించి గందరగోళంగా ఉంది.",
      hi: "मैं बहुत मेहनत कर रहा हूँ लेकिन मेरे दोस्तों को नौकरी मिल रही है और मैं करियर को लेकर असमंजस में हूँ।",
    },
  },
  {
    id: "peace",
    theme: "anxiety_overthinking",
    icon: <Leaf className="h-4 w-4 text-sage dark:text-sage-soft" />,
    title: { en: "Peace of Mind", te: "మనశ్శాంతి", hi: "मन की शांति" },
    sampleQuery: {
      en: "My mind keeps overthinking worst-case outcomes and I cannot find inner peace.",
      te: "నా మనస్సు నిరంతరం ఆందోళనతో ఆలోచిస్తోంది, ప్రశాంతత దొరకడం లేదు.",
      hi: "मेरा मन लगातार चिंता और विचारों में उलझा रहता है, शांति नहीं मिल रही है।",
    },
  },
  {
    id: "love",
    theme: "relationship_difficulties",
    icon: <Heart className="h-4 w-4 text-saffron" />,
    title: { en: "Love & Relationships", te: "ప్రేమ & సంబంధాలు", hi: "प्रेम और संबंध" },
    sampleQuery: {
      en: "Harsh words and misunderstandings are hurting trust in my close relationships.",
      te: "కఠినమైన మాటలు మరియు అపార్థాలు నా సన్నిహిత సంబంధాలలో నమ్మకాన్ని దెబ్బతీస్తున్నాయి.",
      hi: "कठोर शब्दों और गलतफहमियों के कारण मेरे करीबी रिश्तों में विश्वास टूट रहा है।",
    },
  },
  {
    id: "discipline",
    theme: "discipline_practice",
    icon: <Sparkles className="h-4 w-4 text-gold" />,
    title: { en: "Discipline & Growth", te: "క్రమశిక్షణ & ఎదుగుదల", hi: "अनुशासन और विकास" },
    sampleQuery: {
      en: "I struggle to stay consistent with my studies and procrastinate every day.",
      te: "నేను చదువులో నిరంతర క్రమశిక్షణ పాటించలేకపోతున్నాను మరియు వాయిదా వేస్తున్నాను.",
      hi: "मैं अपनी पढ़ाई में नियमित नहीं रह पाता और हर काम टालता रहता हूँ।",
    },
  },
  {
    id: "dharma",
    theme: "ethical_dilemma",
    icon: <Compass className="h-4 w-4 text-saffron" />,
    title: { en: "Dharma & Purpose", te: "ధర్మం & జీవిత లక్ష్యం", hi: "धर्म और जीवन उद्देश्य" },
    sampleQuery: {
      en: "I face a tough choice between personal gain and doing what is ethically right.",
      te: "వ్యక్తిగత లాభం మరియు ధర్మబద్ధమైన కర్తవ్యం మధ్య కఠినమైన నిర్ణయం తీసుకోవాల్సి వస్తోంది.",
      hi: "मुझे व्यक्तिगत लाभ और सही कर्तव्य (धर्म) के बीच कठिन चुनाव करना है।",
    },
  },
  {
    id: "fear",
    theme: "fear_of_failure",
    icon: <Shield className="h-4 w-4 text-gold" />,
    title: { en: "Fear & Uncertainty", te: "భయం & అనిశ్చితి", hi: "भय और अनिश्चितता" },
    sampleQuery: {
      en: "I am afraid of failing even when I put in honest effort.",
      te: "నిజాయితీగా ప్రయత్నించినా ఓడిపోతానేమో అనే భయం నన్ను ఆపుతోంది.",
      hi: "ईमानदार प्रयास के बाद भी मुझे असफलता का डर सताता है।",
    },
  },
];

const MORE_CARDS: LifeCard[] = [
  {
    id: "anger",
    theme: "anger",
    icon: <Flame className="h-4 w-4 text-saffron" />,
    title: { en: "Anger Control", te: "కోప నియంత్రణ", hi: "क्रोध नियंत्रण" },
    sampleQuery: {
      en: "I lose my temper easily over small frustrations and regret it afterwards.",
      te: "చిన్న విషయాలకే నాకు త్వరగా కోపం వస్తుంది, ఆ తర్వాత బాధపడతాను.",
      hi: "मुझे छोटी-छोटी बातों पर बहुत जल्दी गुस्सा आ जाता है और बाद में पछतावा होता है।",
    },
  },
  {
    id: "grief",
    theme: "grief",
    icon: <Leaf className="h-4 w-4 text-sage dark:text-sage-soft" />,
    title: { en: "Grief & Loss", te: "దుఃఖం & నష్టం", hi: "शोक और दुःख" },
    sampleQuery: {
      en: "I lost someone dear to me and feel overwhelmed by grief.",
      te: "నాకు ఎంతో ఇష్టమైన వారిని కోల్పోయాను, తీవ్రమైన దుఃఖంతో ఉన్నాను.",
      hi: "मैंने अपने किसी प्रियजन को खो दिया है और गहरे शोक में हूँ।",
    },
  },
  {
    id: "family",
    theme: "family_problems",
    icon: <Briefcase className="h-4 w-4 text-gold" />,
    title: { en: "Family Responsibilities", te: "కుటుంబ బాధ్యతలు", hi: "पारिवारिक जिम्मेदारियाँ" },
    sampleQuery: {
      en: "There is tension at home over family duties and expectations.",
      te: "కుటుంబ బాధ్యతలు మరియు అంచనాల విషయంలో ఇంట్లో ఒత్తిడి ఉంది.",
      hi: "परिवार की जिम्मेदारियों और अपेक्षाओं को लेकर घर में तनाव रहता है।",
    },
  },
];

export const HomePage: React.FC<HomePageProps> = ({
  lang,
  onLangChange,
  dailyVerse,
  dailyStory,
  savedVerseIds,
  onToggleSaveVerse,
  onNavigateTab,
  onSubmitQuestion,
  capabilities = null,
}) => {
  const t = UI_COPY[lang];
  const [draftQuery, setDraftQuery] = useState("");
  const [workFilter, setWorkFilter] = useState("all");
  const [mode, setMode] = useState<ResponseMode>("detailed");
  const [childrenSimple, setChildrenSimple] = useState(false);
  const [dharmaDecision, setDharmaDecision] = useState(false);
  const [focusTick, setFocusTick] = useState(0);
  const [showMoreThemes, setShowMoreThemes] = useState(false);
  const [speakingDaily, setSpeakingDaily] = useState(false);
  const [shareNote, setShareNote] = useState("");

  const handleCardSelect = (card: LifeCard) => {
    setDraftQuery(card.sampleQuery[lang] || card.sampleQuery.en);
    setFocusTick((n) => n + 1);
  };

  const handleShareDaily = async () => {
    if (!dailyVerse) return;
    const text = `${BRAND.name} — ${dailyVerse.canonical_ref}\n${dailyVerse.sanskrit_devanagari}\n${loc(
      dailyVerse.meanings,
      lang
    )}`;
    if (navigator.share) {
      await navigator.share({ title: dailyVerse.canonical_ref, text }).catch(() => {});
    } else {
      await navigator.clipboard?.writeText(text).catch(() => {});
      setShareNote("Copied!");
      setTimeout(() => setShareNote(""), 2000);
    }
  };

  const allCards = showMoreThemes ? [...PRIMARY_CARDS, ...MORE_CARDS] : PRIMARY_CARDS;
  const isDailySaved = dailyVerse ? savedVerseIds.includes(dailyVerse.verse_id) : false;

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      {/* Serene Compact Hero Banner (keeps composer cleanly above the fold) */}
      <section className="relative overflow-hidden rounded-2xl border border-gold/35 bg-ivory-card shadow-sm dark:border-gold/25 dark:bg-navy-card">
        <div className="relative h-36 w-full overflow-hidden sm:h-48">
          <img
            src="./assets/hero-temple-light.jpg"
            alt="Sunrise temple sanctuary beside lotus waters"
            className="h-full w-full object-cover object-center"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-navy/80 via-navy/20 to-transparent" />
          <div className="absolute left-3 top-3 inline-flex items-center gap-1.5 rounded-full border border-gold/50 bg-navy/80 px-2.5 py-1 text-[11px] font-medium text-ivory backdrop-blur-sm">
            <ShieldCheck className="h-3.5 w-3.5 text-sage-soft" />
            <span>{t.privateBadge}</span>
          </div>
          <div className="absolute right-3 top-3 flex items-center gap-1.5">
            {dailyVerse && (
              <>
                <button
                  type="button"
                  aria-label="Share Daily Wisdom"
                  onClick={() => void handleShareDaily()}
                  className="inline-flex h-8 w-8 items-center justify-center rounded-full border border-gold/40 bg-navy/75 text-ivory backdrop-blur-sm transition hover:bg-gold hover:text-navy"
                >
                  <Share2 className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  aria-label="Bookmark Daily Verse"
                  onClick={() => onToggleSaveVerse(dailyVerse.verse_id)}
                  className="inline-flex h-8 w-8 items-center justify-center rounded-full border border-gold/40 bg-navy/75 text-ivory backdrop-blur-sm transition hover:bg-gold hover:text-navy"
                >
                  {isDailySaved ? (
                    <BookmarkCheck className="h-3.5 w-3.5 text-gold" />
                  ) : (
                    <Bookmark className="h-3.5 w-3.5" />
                  )}
                </button>
              </>
            )}
          </div>
        </div>
      </section>

      {/* Welcome Headline & Central ChatGPT-style Composer */}
      <section className="space-y-4">
        <div className="text-center">
          <h2 className="text-xl font-bold tracking-tight text-navy dark:text-gold sm:text-2xl">
            {t.heroTitle}
          </h2>
          <p className="mx-auto mt-1 max-w-2xl text-xs leading-relaxed text-navy/75 dark:text-ivory/80 sm:text-sm">
            {t.heroSubtitle}
          </p>
        </div>

        <QuestionComposer
          lang={lang}
          value={draftQuery}
          onChange={setDraftQuery}
          workFilter={workFilter}
          onWorkFilterChange={setWorkFilter}
          mode={mode}
          onModeChange={setMode}
          childrenSimple={childrenSimple}
          onChildrenSimpleChange={setChildrenSimple}
          dharmaDecision={dharmaDecision}
          onDharmaDecisionChange={setDharmaDecision}
          onSubmit={onSubmitQuestion}
          capabilities={capabilities}
          autoFocusTrigger={focusTick}
        />

        {/* Inline Language Quick Selection */}
        <div className="flex items-center justify-center gap-4 text-xs sm:text-sm">
          {(
            [
              ["en", "English"],
              ["te", "తెలుగు"],
              ["hi", "हिन्दी"],
            ] as const
          ).map(([code, label]) => (
            <button
              key={code}
              type="button"
              onClick={() => onLangChange(code)}
              className={`rounded-full px-3 py-1 font-medium transition ${
                lang === code
                  ? "bg-gold/25 text-navy ring-1 ring-gold/60 dark:text-gold"
                  : "text-navy/65 hover:text-navy dark:text-ivory/65 dark:hover:text-ivory"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </section>

      {/* Explore Life's Questions — 6 Cards + Expandable More */}
      <section className="space-y-2.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-xs font-semibold tracking-wider text-navy/70 dark:text-ivory/75">
            {t.exploreQuestionsTitle}
          </h3>
          <button
            type="button"
            onClick={() => setShowMoreThemes((v) => !v)}
            className="inline-flex items-center gap-1 text-xs font-medium text-saffron hover:underline dark:text-gold"
          >
            {showMoreThemes ? (
              <>
                {t.showLessBtn} <ChevronUp className="h-3.5 w-3.5" />
              </>
            ) : (
              <>
                {t.exploreMoreBtn} <ChevronDown className="h-3.5 w-3.5" />
              </>
            )}
          </button>
        </div>

        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          {allCards.map((card) => (
            <div
              key={card.id}
              className="group flex min-w-0 items-center justify-between gap-2 rounded-xl border border-gold/30 bg-ivory-card p-3 shadow-sm transition hover:border-gold dark:border-gold/20 dark:bg-navy-card sm:p-3.5"
            >
              <button
                type="button"
                onClick={() => handleCardSelect(card)}
                className="flex min-w-0 flex-1 items-center gap-2.5 text-left sm:gap-3"
              >
                <div className="shrink-0 rounded-lg border border-gold/30 bg-ivory p-2 dark:bg-navy">
                  {card.icon}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="truncate text-sm font-semibold text-navy group-hover:text-saffron dark:text-ivory dark:group-hover:text-gold">
                    {card.title[lang] || card.title.en}
                  </div>
                  <div className="truncate text-[11px] text-navy/60 dark:text-ivory/60">
                    {card.sampleQuery[lang] || card.sampleQuery.en}
                  </div>
                </div>
              </button>

              <button
                type="button"
                title="Browse matching stories"
                aria-label={`Browse ${card.title.en} stories`}
                onClick={() => onNavigateTab("stories", card.theme)}
                className="shrink-0 rounded-lg border border-gold/30 px-2 py-1 text-[11px] font-medium text-navy/75 hover:border-saffron hover:text-saffron dark:text-ivory/75 dark:hover:text-gold"
              >
                <BookOpen className="h-3.5 w-3.5" />
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* Daily Wisdom Card */}
      {dailyVerse && (
        <section className="rounded-2xl border border-gold/35 bg-ivory-card p-4 shadow-sm dark:border-gold/25 dark:bg-navy-card sm:p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-[11px] font-semibold uppercase tracking-widest text-gold">
              {t.dailyLabel} • {dailyVerse.canonical_ref}
            </span>
            {shareNote && (
              <span className="text-[11px] font-medium text-sage dark:text-sage-soft">
                {shareNote}
              </span>
            )}
          </div>

          <p className="mt-2 whitespace-pre-line text-base font-semibold leading-relaxed text-navy dark:text-ivory sm:text-lg">
            {dailyVerse.sanskrit_devanagari}
          </p>
          <p className="mt-1 text-xs italic text-navy/65 dark:text-ivory/70">
            {dailyVerse.transliteration_iast}
          </p>
          <p className="mt-2 text-sm leading-relaxed text-navy/90 dark:text-ivory/90">
            {loc(dailyVerse.meanings, lang)}
          </p>

          {dailyStory && (
            <div className="mt-2.5 rounded-xl border border-gold/20 bg-ivory/80 px-3 py-2 text-xs text-navy/80 dark:bg-navy/70 dark:text-ivory/80">
              <strong className="text-saffron dark:text-gold">Linked Episode:</strong>{" "}
              {loc(dailyStory.title, lang)} ({dailyStory.source_work})
            </div>
          )}

          <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-gold/20 pt-3 text-xs">
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => {
                  if (speakingDaily) {
                    stopBrowserSpeech();
                    setSpeakingDaily(false);
                  } else {
                    const started = speakBrowserText(loc(dailyVerse.meanings, lang), lang);
                    setSpeakingDaily(started);
                  }
                }}
                className="inline-flex min-h-[34px] items-center gap-1.5 rounded-lg border border-gold/35 px-2.5 py-1 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
              >
                {speakingDaily ? (
                  <>
                    <Square className="h-3 w-3 text-saffron" /> {t.stopAudio}
                  </>
                ) : (
                  <>
                    <Volume2 className="h-3.5 w-3.5 text-saffron" /> {t.listen}
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => onNavigateTab("daily")}
                className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/35 px-3 py-1 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
              >
                {t.readMore}
              </button>
            </div>

            <div className="flex items-center gap-1.5">
              <button
                type="button"
                aria-label="Bookmark daily shloka"
                onClick={() => onToggleSaveVerse(dailyVerse.verse_id)}
                className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/35 px-2.5 py-1 text-navy hover:bg-gold/15 dark:text-ivory"
              >
                {isDailySaved ? (
                  <BookmarkCheck className="h-3.5 w-3.5 text-sage dark:text-sage-soft" />
                ) : (
                  <Bookmark className="h-3.5 w-3.5 text-gold" />
                )}
                <span>{isDailySaved ? t.saved : t.save}</span>
              </button>

              <button
                type="button"
                aria-label="Share daily shloka"
                onClick={() => void handleShareDaily()}
                className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/35 px-2.5 py-1 text-navy hover:bg-gold/15 dark:text-ivory"
              >
                <Share2 className="h-3.5 w-3.5" />
                <span>{t.share}</span>
              </button>
            </div>
          </div>
        </section>
      )}
    </div>
  );
};
