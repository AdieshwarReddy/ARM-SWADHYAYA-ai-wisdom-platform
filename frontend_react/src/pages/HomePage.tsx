import React from "react";
import { ArrowRight, BookOpen, MessageCircle, Mic, ScanText, ShieldCheck } from "lucide-react";
import { UI_COPY, loc } from "../i18n";
import { Lang, NavTab, StoryRecord, VerseRecord } from "../types";

interface HomePageProps {
  lang: Lang;
  darkMode: boolean;
  dailyVerse: VerseRecord | null;
  dailyStory: StoryRecord | null;
  onNavigate: (tab: NavTab) => void;
  onQuickAction: (action: "problem" | "voice" | "scan" | "library") => void;
}

export const HomePage: React.FC<HomePageProps> = ({
  lang,
  darkMode,
  dailyVerse,
  onNavigate,
  onQuickAction,
}) => {
  const t = UI_COPY[lang];
  const heroImage = darkMode ? "./assets/hero-mandala-dark.jpg" : "./assets/hero-temple-light.jpg";

  return (
    <div className="space-y-6">
      {/* Hero Banner Card matching peaceful design concept */}
      <section className="overflow-hidden rounded-2xl border border-gold/40 bg-ivory-card shadow-sm dark:border-gold/30 dark:bg-navy-card">
        <div className="relative h-56 w-full overflow-hidden sm:h-72">
          <img
            src={heroImage}
            alt="Serene classical sanctuary"
            className="h-full w-full object-cover object-center"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-navy/85 via-navy/25 to-transparent" />
          <span className="absolute right-3 top-3 inline-flex items-center gap-1 rounded-full border border-gold/50 bg-navy/80 px-3 py-1 text-xs font-medium text-ivory backdrop-blur-sm">
            <ShieldCheck className="h-3.5 w-3.5 text-sage-soft" />
            {t.privateBadge}
          </span>
        </div>

        <div className="bg-navy p-5 text-ivory sm:p-7">
          <p className="text-xs font-semibold tracking-widest text-gold">{t.heroOverline}</p>
          <h2 className="mt-1 text-2xl font-bold tracking-tight text-ivory sm:text-3xl">
            {t.heroTitle}
          </h2>
          <p className="mt-2 max-w-2xl text-sm text-ivory/80 sm:text-base">{t.heroSubtitle}</p>
          <button
            type="button"
            onClick={() => onNavigate("ask")}
            className="mt-4 inline-flex min-h-[44px] w-full items-center justify-center gap-2 rounded-full bg-ivory px-6 py-2.5 text-sm font-semibold text-navy transition hover:bg-gold/20 hover:text-ivory sm:w-auto"
          >
            {t.beginBtn}
            <ArrowRight className="h-4 w-4" />
          </button>
        </div>
      </section>

      {/* How can we help you today? 4 Quick-Action Cards */}
      <section>
        <h3 className="mb-3 text-base font-semibold text-navy dark:text-ivory">{t.howHelp}</h3>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <button
            type="button"
            onClick={() => onQuickAction("problem")}
            className="flex items-start gap-3.5 rounded-xl border border-gold/35 bg-ivory-card p-4 text-left transition hover:border-saffron hover:shadow-sm dark:border-gold/25 dark:bg-navy-card"
          >
            <div className="rounded-lg bg-saffron/15 p-2.5 text-saffron">
              <MessageCircle className="h-5 w-5" />
            </div>
            <div>
              <div className="font-semibold text-navy dark:text-ivory">{t.cardProblemTitle}</div>
              <p className="mt-0.5 text-xs text-navy/70 dark:text-ivory/75">{t.cardProblemDesc}</p>
            </div>
          </button>

          <button
            type="button"
            onClick={() => onQuickAction("voice")}
            className="flex items-start gap-3.5 rounded-xl border border-gold/35 bg-ivory-card p-4 text-left transition hover:border-saffron hover:shadow-sm dark:border-gold/25 dark:bg-navy-card"
          >
            <div className="rounded-lg bg-sage/15 p-2.5 text-sage dark:text-sage-soft">
              <Mic className="h-5 w-5" />
            </div>
            <div>
              <div className="font-semibold text-navy dark:text-ivory">{t.cardSpeakTitle}</div>
              <p className="mt-0.5 text-xs text-navy/70 dark:text-ivory/75">{t.cardSpeakDesc}</p>
            </div>
          </button>

          <button
            type="button"
            onClick={() => onQuickAction("scan")}
            className="flex items-start gap-3.5 rounded-xl border border-gold/35 bg-ivory-card p-4 text-left transition hover:border-saffron hover:shadow-sm dark:border-gold/25 dark:bg-navy-card"
          >
            <div className="rounded-lg bg-gold/20 p-2.5 text-saffron-deep dark:text-gold">
              <ScanText className="h-5 w-5" />
            </div>
            <div>
              <div className="font-semibold text-navy dark:text-ivory">{t.cardScanTitle}</div>
              <p className="mt-0.5 text-xs text-navy/70 dark:text-ivory/75">{t.cardScanDesc}</p>
            </div>
          </button>

          <button
            type="button"
            onClick={() => onQuickAction("library")}
            className="flex items-start gap-3.5 rounded-xl border border-gold/35 bg-ivory-card p-4 text-left transition hover:border-saffron hover:shadow-sm dark:border-gold/25 dark:bg-navy-card"
          >
            <div className="rounded-lg bg-navy/10 p-2.5 text-navy dark:bg-gold/15 dark:text-gold">
              <BookOpen className="h-5 w-5" />
            </div>
            <div>
              <div className="font-semibold text-navy dark:text-ivory">{t.cardFindTitle}</div>
              <p className="mt-0.5 text-xs text-navy/70 dark:text-ivory/75">{t.cardFindDesc}</p>
            </div>
          </button>
        </div>
      </section>

      {/* Daily Wisdom Preview Card */}
      {dailyVerse && (
        <section className="rounded-2xl border border-gold/40 bg-ivory-card p-5 dark:border-gold/30 dark:bg-navy-card">
          <p className="text-xs font-semibold tracking-wider text-saffron">
            {t.dailyLabel} • {dailyVerse.canonical_ref.toUpperCase()}
          </p>
          <p className="mt-2 whitespace-pre-line text-lg font-semibold text-navy dark:text-ivory">
            {dailyVerse.sanskrit_devanagari}
          </p>
          <p className="mt-1.5 text-sm text-navy/80 dark:text-ivory/80">
            {loc(dailyVerse.meanings, lang)}
          </p>
          <button
            type="button"
            onClick={() => onNavigate("daily")}
            className="mt-4 inline-flex min-h-[40px] w-full items-center justify-center rounded-xl border border-gold/50 px-4 py-2 text-sm font-medium text-navy transition hover:bg-gold/15 dark:text-ivory sm:w-auto"
          >
            {t.exploreTeaching}
          </button>
        </section>
      )}
    </div>
  );
};
