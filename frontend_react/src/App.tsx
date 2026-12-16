import React, { useEffect, useState } from "react";
import {
  Activity,
  BookOpen,
  Compass,
  Flame,
  GraduationCap,
  Home,
  MessageSquareHeart,
  Moon,
  ShieldCheck,
  Sun,
  User,
} from "lucide-react";
import { api } from "./api";
import { UI_COPY } from "./i18n";
import { AskPage } from "./pages/AskPage";
import { DailyAndLearningPage, LibraryPage, StoriesAndGraphPage } from "./pages/ExploreViews";
import { HomePage } from "./pages/HomePage";
import { AdminTelemetryPage, JournalAndPrivacyPage } from "./pages/JournalAdminViews";
import { Lang, NavTab, StoryRecord, UserSessionRecord, VerseRecord } from "./types";

export const App: React.FC = () => {
  const [tab, setTab] = useState<NavTab>("home");
  const [lang, setLang] = useState<Lang>("en");
  const [darkMode, setDarkMode] = useState(false);
  const [largeText, setLargeText] = useState(false);
  const [dailyVerse, setDailyVerse] = useState<VerseRecord | null>(null);
  const [dailyStory, setDailyStory] = useState<StoryRecord | null>(null);
  const [session, setSession] = useState<UserSessionRecord | null>(null);
  const [askIntent, setAskIntent] = useState<"problem" | "voice" | "scan" | null>(null);

  const t = UI_COPY[lang];

  useEffect(() => {
    document.documentElement.classList.toggle("dark", darkMode);
  }, [darkMode]);

  useEffect(() => {
    document.documentElement.classList.toggle("large-text", largeText);
  }, [largeText]);

  useEffect(() => {
    void api
      .getDaily()
      .then((res) => {
        setDailyVerse(res.verse);
        setDailyStory(res.story);
      })
      .catch(() => {});

    const storedSid = localStorage.getItem("adhi_tattva_sid");
    if (storedSid) {
      void api
        .getSession(storedSid)
        .then(setSession)
        .catch(async () => {
          const fresh = await api.createSession("en").catch(() => null);
          if (fresh) {
            localStorage.setItem("adhi_tattva_sid", fresh.session_id);
            setSession(fresh);
          }
        });
    } else {
      void api
        .createSession("en")
        .then((fresh) => {
          localStorage.setItem("adhi_tattva_sid", fresh.session_id);
          setSession(fresh);
        })
        .catch(() => {});
    }
  }, []);

  const handleToggleBookmark = async (kind: "story" | "verse", itemId: string) => {
    if (!session) return;
    const exists =
      kind === "story"
        ? session.saved_story_ids.includes(itemId)
        : session.saved_verse_ids.includes(itemId);
    const updated = await api
      .bookmark(session.session_id, kind, itemId, exists ? "remove" : "add")
      .catch(() => null);
    if (updated) setSession(updated);
  };

  const navItems: { id: NavTab; label: string; icon: React.ReactNode }[] = [
    { id: "home", label: t.navHome, icon: <Home className="h-4 w-4" /> },
    { id: "ask", label: t.navAsk, icon: <MessageSquareHeart className="h-4 w-4" /> },
    { id: "library", label: t.navLibrary, icon: <BookOpen className="h-4 w-4" /> },
    { id: "stories", label: t.navStories, icon: <Compass className="h-4 w-4" /> },
    { id: "daily", label: t.navDaily, icon: <Flame className="h-4 w-4" /> },
    { id: "learning", label: t.navLearning, icon: <GraduationCap className="h-4 w-4" /> },
    { id: "journal", label: t.navJournal, icon: <User className="h-4 w-4" /> },
    { id: "admin", label: t.navAdmin, icon: <Activity className="h-4 w-4" /> },
  ];

  return (
    <div className="min-h-screen bg-ivory text-navy transition-colors dark:bg-navy dark:text-ivory">
      {/* Top Bar */}
      <header className="sticky top-0 z-20 border-b border-gold/30 bg-ivory/95 px-4 py-3 backdrop-blur dark:bg-navy/95">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-navy text-base font-bold text-gold ring-1 ring-gold/60">
              ॐ
            </div>
            <div>
              <h1 className="text-base font-bold tracking-wide text-navy dark:text-ivory">
                {t.brandTitle}
              </h1>
              <p className="text-[11px] text-navy/70 dark:text-ivory/70">{t.tagline}</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Language"
              value={lang}
              onChange={(e) => setLang(e.target.value as Lang)}
              className="min-h-[36px] rounded-lg border border-gold/45 bg-ivory-card px-2.5 text-xs font-medium text-navy dark:bg-navy-card dark:text-ivory"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు</option>
              <option value="hi">हिन्दी</option>
            </select>

            <button
              type="button"
              onClick={() => setLargeText((v) => !v)}
              className={`min-h-[36px] rounded-lg border px-2.5 text-xs font-medium ${
                largeText
                  ? "border-saffron bg-saffron/15 text-saffron-deep dark:text-saffron"
                  : "border-gold/40 text-navy dark:text-ivory"
              }`}
            >
              A+ {t.elderlyMode}
            </button>

            <button
              type="button"
              aria-label="Toggle theme"
              onClick={() => setDarkMode((d) => !d)}
              className="inline-flex min-h-[36px] min-w-[36px] items-center justify-center rounded-lg border border-gold/40 text-navy hover:bg-gold/15 dark:text-gold"
            >
              {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </div>
      </header>

      {/* Main Layout: Left Sidebar (Desktop) + Content */}
      <div className="mx-auto flex max-w-6xl gap-6 px-4 pb-24 pt-5 md:pb-10">
        <aside className="hidden w-52 shrink-0 flex-col gap-1 md:flex">
          {navItems.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`flex min-h-[42px] items-center gap-2.5 rounded-xl px-3.5 text-left text-sm font-medium transition ${
                tab === item.id
                  ? "bg-navy text-ivory ring-1 ring-gold/60 dark:bg-navy-light"
                  : "text-navy/80 hover:bg-gold/15 dark:text-ivory/80"
              }`}
            >
              {item.icon}
              <span>{item.label}</span>
            </button>
          ))}
          <div className="mt-4 rounded-xl border border-sage/35 bg-sage-soft p-3 text-[11px] text-sage dark:bg-sage/20 dark:text-sage-soft">
            <div className="flex items-center gap-1 font-semibold">
              <ShieldCheck className="h-3.5 w-3.5" />
              {t.privateBadge}
            </div>
            <p className="mt-1 leading-relaxed">{t.boundaryNotice}</p>
          </div>
        </aside>

        <main className="min-w-0 flex-1">
          {tab === "home" && (
            <HomePage
              lang={lang}
              darkMode={darkMode}
              dailyVerse={dailyVerse}
              dailyStory={dailyStory}
              onNavigate={setTab}
              onQuickAction={(action) => {
                if (action === "library") {
                  setAskIntent(null);
                  setTab("library");
                } else {
                  setAskIntent(action);
                  setTab("ask");
                }
              }}
            />
          )}
          {tab === "ask" && (
            <AskPage
              lang={lang}
              sessionId={session?.session_id}
              savedStoryIds={session?.saved_story_ids || []}
              savedVerseIds={session?.saved_verse_ids || []}
              askIntent={askIntent}
              onClearIntent={() => setAskIntent(null)}
              onBookmark={handleToggleBookmark}
            />
          )}
          {tab === "library" && (
            <LibraryPage
              lang={lang}
              savedVerseIds={session?.saved_verse_ids || []}
              onToggleSaveVerse={(vid) => handleToggleBookmark("verse", vid)}
            />
          )}
          {tab === "stories" && (
            <StoriesAndGraphPage
              lang={lang}
              savedStoryIds={session?.saved_story_ids || []}
              onToggleSaveStory={(sid) => handleToggleBookmark("story", sid)}
            />
          )}
          {tab === "daily" && <DailyAndLearningPage mode="daily" lang={lang} />}
          {tab === "learning" && (
            <DailyAndLearningPage mode="learning" lang={lang} sessionId={session?.session_id} />
          )}
          {tab === "journal" && (
            <JournalAndPrivacyPage session={session} onSessionUpdate={setSession} />
          )}
          {tab === "admin" && <AdminTelemetryPage />}
        </main>
      </div>

      {/* Footer */}
      <footer className="hidden border-t border-gold/25 py-4 text-center text-xs text-navy/60 dark:text-ivory/60 md:block">
        {t.footerValues} • ADHI TATTVA — Discover Yourself Through Ancient Wisdom
      </footer>

      {/* Mobile Bottom Navigation Bar matching Design Concept Image 5 */}
      <nav className="fixed bottom-0 left-0 right-0 z-30 grid grid-cols-4 border-t border-gold/35 bg-ivory/95 py-1.5 backdrop-blur dark:bg-navy/95 md:hidden">
        {(
          [
            ["home", t.navHome, <Home key="h" className="h-4 w-4" />],
            ["ask", t.navAsk, <MessageSquareHeart key="a" className="h-4 w-4" />],
            ["library", t.navLibrary, <BookOpen key="l" className="h-4 w-4" />],
            ["journal", t.navProfile, <User key="p" className="h-4 w-4" />],
          ] as const
        ).map(([id, label, icon]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`flex min-h-[44px] flex-col items-center justify-center gap-0.5 text-[11px] font-medium ${
              tab === id ? "text-saffron" : "text-navy/70 dark:text-ivory/70"
            }`}
          >
            {icon}
            <span>{label}</span>
          </button>
        ))}
      </nav>
    </div>
  );
};
