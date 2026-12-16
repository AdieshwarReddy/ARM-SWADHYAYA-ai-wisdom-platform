import React, { useEffect, useState } from "react";
import {
  Activity,
  Bookmark,
  BookOpen,
  Compass,
  Flame,
  FlaskConical,
  GraduationCap,
  Home,
  Info,
  Menu,
  MessageSquareHeart,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
  Settings,
  ShieldCheck,
  Sun,
  Trash2,
  User,
  Users,
  X,
} from "lucide-react";
import { api } from "./api";
import { BRAND } from "./config/branding";
import { UI_COPY } from "./i18n";
import { AskPage } from "./pages/AskPage";
import { DailyAndLearningPage, LibraryPage, StoriesAndGraphPage } from "./pages/ExploreViews";
import { HomePage } from "./pages/HomePage";
import { AdminTelemetryPage, JournalAndPrivacyPage } from "./pages/JournalAdminViews";
import { AboutAndSourcesPage, SavedWisdomPage, SettingsPage } from "./pages/SettingsAndAboutViews";
import {
  AdminTelemetry,
  ComposerSubmitPayload,
  GuidanceResponse,
  Lang,
  NavTab,
  RecentConversationPreview,
  StoryRecord,
  UserSessionRecord,
  VerseRecord,
} from "./types";

export const App: React.FC = () => {
  const [tab, setTab] = useState<NavTab>("home");
  const [lang, setLang] = useState<Lang>("en");
  const [darkMode, setDarkMode] = useState(true);
  const [largeText, setLargeText] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [dailyVerse, setDailyVerse] = useState<VerseRecord | null>(null);
  const [dailyStory, setDailyStory] = useState<StoryRecord | null>(null);
  const [session, setSession] = useState<UserSessionRecord | null>(null);
  const [capabilities, setCapabilities] = useState<AdminTelemetry["capabilities"] | null>(null);

  const [storyThemeFilter, setStoryThemeFilter] = useState("all");
  const [pendingSubmission, setPendingSubmission] = useState<
    (ComposerSubmitPayload & { id: number }) | null
  >(null);
  const [chatResetTick, setChatResetTick] = useState(0);
  const [recentChats, setRecentChats] = useState<RecentConversationPreview[]>([]);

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

    void api
      .getAdminTelemetry()
      .then((tel) => setCapabilities(tel.capabilities))
      .catch(() => {});

    const storedSid = localStorage.getItem(BRAND.storageKeyPrefix);
    if (storedSid) {
      void api
        .getSession(storedSid)
        .then(setSession)
        .catch(async () => {
          const fresh = await api.createSession("en").catch(() => null);
          if (fresh) {
            localStorage.setItem(BRAND.storageKeyPrefix, fresh.session_id);
            setSession(fresh);
          }
        });
    } else {
      void api
        .createSession("en")
        .then((fresh) => {
          localStorage.setItem(BRAND.storageKeyPrefix, fresh.session_id);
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

  const handleNewChat = () => {
    setChatResetTick((n) => n + 1);
    setPendingSubmission(null);
    setTab("ask");
    setMobileMenuOpen(false);
  };

  const handleSubmitFromHome = (payload: ComposerSubmitPayload) => {
    setPendingSubmission({ ...payload, id: Date.now() });
    setTab("ask");
  };

  const handleConversationEvent = (title: string, resp: GuidanceResponse) => {
    const clean = title.trim().slice(0, 44);
    if (!clean) return;
    setRecentChats((prev) => [
      {
        id: `${Date.now()}`,
        title: clean,
        lang,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        response: resp,
      },
      ...prev.filter((item) => item.title !== clean).slice(0, 3),
    ]);
  };

  const navItems: { id: NavTab; label: string; icon: React.ReactNode }[] = [
    { id: "home", label: t.navHome, icon: <Home className="h-4 w-4 shrink-0" /> },
    { id: "ask", label: t.navAsk, icon: <MessageSquareHeart className="h-4 w-4 shrink-0" /> },
    { id: "library", label: t.navLibrary, icon: <BookOpen className="h-4 w-4 shrink-0" /> },
    { id: "stories", label: t.navStories, icon: <Compass className="h-4 w-4 shrink-0" /> },
    { id: "characters", label: t.navCharacters, icon: <Users className="h-4 w-4 shrink-0" /> },
    { id: "daily", label: t.navDaily, icon: <Flame className="h-4 w-4 shrink-0" /> },
    { id: "learning", label: t.navLearning, icon: <GraduationCap className="h-4 w-4 shrink-0" /> },
    { id: "journal", label: t.navJournal, icon: <User className="h-4 w-4 shrink-0" /> },
    { id: "saved", label: t.navSaved, icon: <Bookmark className="h-4 w-4 shrink-0" /> },
    { id: "research", label: t.navResearch, icon: <FlaskConical className="h-4 w-4 shrink-0" /> },
    { id: "settings", label: t.navSettings, icon: <Settings className="h-4 w-4 shrink-0" /> },
    { id: "about", label: t.navAbout, icon: <Info className="h-4 w-4 shrink-0" /> },
    { id: "admin", label: t.navAdmin, icon: <Activity className="h-4 w-4 shrink-0" /> },
  ];

  const renderSidebarBody = (compactDesktop: boolean, isDrawer = false) => (
    <div className="flex h-full flex-col gap-2">
      <button
        type="button"
        onClick={handleNewChat}
        className="flex min-h-[40px] items-center justify-center gap-2 rounded-xl border border-gold/45 bg-ivory-card px-3 py-2 text-xs font-semibold text-navy shadow-sm transition hover:border-gold hover:bg-gold/15 dark:bg-navy-light dark:text-ivory"
      >
        <Plus className="h-4 w-4 text-gold" />
        {(!compactDesktop || isDrawer) && <span>{t.newChat}</span>}
      </button>

      <div className="flex-1 space-y-0.5 overflow-y-auto pr-0.5">
        {navItems.map((item) => (
          <button
            key={item.id}
            type="button"
            title={item.label}
            onClick={() => {
              if (item.id === "stories") setStoryThemeFilter("all");
              setTab(item.id);
              setMobileMenuOpen(false);
            }}
            className={`flex min-h-[38px] w-full items-center gap-2.5 rounded-xl px-3 text-left text-xs font-medium transition ${
              tab === item.id
                ? "bg-navy text-ivory ring-1 ring-gold/60 dark:bg-navy-light dark:text-gold"
                : "text-navy/80 hover:bg-gold/15 dark:text-ivory/80"
            }`}
          >
            {item.icon}
            {(!compactDesktop || isDrawer) && <span className="truncate">{item.label}</span>}
          </button>
        ))}
      </div>

      {(!compactDesktop || isDrawer) && (
        <div className="space-y-2 border-t border-gold/25 pt-2.5">
          <div className="rounded-xl border border-gold/25 bg-ivory-card/70 p-2.5 text-[11px] dark:bg-navy-card">
            <div className="flex items-center justify-between font-semibold text-navy dark:text-ivory">
              <span>{t.recentConversations}</span>
              {recentChats.length > 0 && (
                <button
                  type="button"
                  onClick={() => setRecentChats([])}
                  className="inline-flex items-center gap-0.5 text-[10px] text-saffron hover:underline"
                >
                  <Trash2 className="h-2.5 w-2.5" /> {t.clearHistory}
                </button>
              )}
            </div>
            {recentChats.length === 0 ? (
              <p className="mt-1 text-[10px] text-navy/60 dark:text-ivory/60">{t.noRecent}</p>
            ) : (
              <ul className="mt-1.5 space-y-1">
                {recentChats.map((rc) => (
                  <li key={rc.id}>
                    <button
                      type="button"
                      onClick={() => {
                        setPendingSubmission({
                          id: Date.now(),
                          query: rc.title,
                          workFilter: "all",
                          mode: "detailed",
                          childrenSimple: false,
                          dharmaDecision: false,
                        });
                        setTab("ask");
                        setMobileMenuOpen(false);
                      }}
                      className="block w-full truncate rounded px-1.5 py-1 text-left text-[11px] text-navy/80 hover:bg-gold/15 dark:text-ivory/80"
                    >
                      • {rc.title}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <button
            type="button"
            onClick={() => {
              setTab("settings");
              setMobileMenuOpen(false);
            }}
            className="w-full rounded-xl border border-sage/35 bg-sage-soft p-2.5 text-left text-[11px] text-sage transition hover:border-sage dark:bg-sage/15 dark:text-sage-soft"
          >
            <div className="flex items-center gap-1.5 font-semibold">
              <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
              <span>{t.privateBadge}</span>
            </div>
            <p className="mt-0.5 text-[10px] opacity-90">
              {session?.storage_mode === "consented_local_sqlite"
                ? t.consentedLabel
                : t.ephemeralLabel}
            </p>
          </button>
        </div>
      )}
    </div>
  );

  return (
    <div className="min-h-screen w-full overflow-x-hidden bg-ivory text-navy transition-colors dark:bg-navy dark:text-ivory">
      {/* Compact Header */}
      <header className="sticky top-0 z-20 border-b border-gold/30 bg-ivory/95 px-2.5 py-2.5 backdrop-blur dark:bg-navy/95 sm:px-5">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-1.5 sm:gap-2">
          <div className="flex min-w-0 items-center gap-1.5 sm:gap-2">
            <button
              type="button"
              aria-label="Open menu"
              onClick={() => setMobileMenuOpen(true)}
              className="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-gold/35 text-navy hover:bg-gold/15 dark:text-ivory sm:h-9 sm:w-9 md:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>
            <button
              type="button"
              aria-label="Toggle sidebar"
              onClick={() => setSidebarCollapsed((c) => !c)}
              className="hidden h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-gold/35 text-navy hover:bg-gold/15 dark:text-ivory md:inline-flex"
            >
              {sidebarCollapsed ? (
                <PanelLeftOpen className="h-4 w-4" />
              ) : (
                <PanelLeftClose className="h-4 w-4" />
              )}
            </button>

            <button
              type="button"
              onClick={() => setTab("home")}
              className="flex min-w-0 items-center gap-1.5 text-left sm:gap-2"
            >
              <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-xl bg-navy text-xs font-bold text-gold ring-1 ring-gold/60 sm:h-8 sm:w-8 sm:text-sm">
                ॐ
              </div>
              <div className="min-w-0">
                <h1 className="truncate text-xs font-bold tracking-wide text-navy dark:text-gold sm:text-base">
                  {t.brandTitle}
                </h1>
                <p className="hidden text-[10px] text-navy/65 dark:text-ivory/65 sm:block">
                  {BRAND.sanskritName} · {t.tagline}
                </p>
              </div>
            </button>
          </div>

          <div className="flex shrink-0 items-center gap-1 sm:gap-2">
            <button
              type="button"
              onClick={() => setTab("settings")}
              title={t.privateBadge}
              className="hidden items-center gap-1 rounded-full border border-sage/40 bg-sage-soft/70 px-2.5 py-1 text-[11px] font-medium text-sage dark:bg-sage/20 dark:text-sage-soft lg:inline-flex"
            >
              <ShieldCheck className="h-3 w-3" />
              <span>{t.privateBadge}</span>
            </button>

            <select
              aria-label="Language"
              value={lang}
              onChange={(e) => setLang(e.target.value as Lang)}
              className="min-h-[34px] rounded-lg border border-gold/40 bg-ivory-card px-2 text-xs font-medium text-navy dark:bg-navy-card dark:text-ivory"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు</option>
              <option value="hi">हिन्दी</option>
            </select>

            <button
              type="button"
              aria-label="Settings"
              onClick={() => setTab("settings")}
              className="hidden h-9 w-9 items-center justify-center rounded-lg border border-gold/40 text-navy hover:bg-gold/15 dark:text-ivory sm:inline-flex"
            >
              <Settings className="h-4 w-4" />
            </button>

            <button
              type="button"
              aria-label="Toggle theme"
              onClick={() => setDarkMode((d) => !d)}
              className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-gold/40 text-navy hover:bg-gold/15 dark:text-gold"
            >
              {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </div>
      </header>

      {/* Mobile Navigation Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-40 flex md:hidden">
          <div
            className="fixed inset-0 bg-navy/70 backdrop-blur-sm"
            onClick={() => setMobileMenuOpen(false)}
          />
          <div className="relative z-50 flex w-72 max-w-[82vw] flex-col border-r border-gold/30 bg-ivory p-4 shadow-xl dark:bg-navy">
            <div className="mb-3 flex items-center justify-between">
              <span className="text-sm font-bold text-navy dark:text-gold">{BRAND.name}</span>
              <button
                type="button"
                aria-label="Close menu"
                onClick={() => setMobileMenuOpen(false)}
                className="rounded-lg p-1.5 text-navy dark:text-ivory"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            {renderSidebarBody(false, true)}
          </div>
        </div>
      )}

      {/* Main Layout */}
      <div className="mx-auto flex max-w-7xl gap-5 px-3 pb-24 pt-4 sm:px-5 md:pb-8">
        <aside
          className={`hidden shrink-0 transition-all md:block ${
            sidebarCollapsed ? "w-14" : "w-56"
          }`}
        >
          <div className="sticky top-16 h-[calc(100vh-5.5rem)]">
            {renderSidebarBody(sidebarCollapsed)}
          </div>
        </aside>

        <main className="min-w-0 flex-1">
          {tab === "home" && (
            <HomePage
              lang={lang}
              onLangChange={setLang}
              dailyVerse={dailyVerse}
              dailyStory={dailyStory}
              savedVerseIds={session?.saved_verse_ids || []}
              onToggleSaveVerse={(vid) => void handleToggleBookmark("verse", vid)}
              onNavigateTab={(nextTab, themeFilter) => {
                if (nextTab === "stories" && themeFilter) setStoryThemeFilter(themeFilter);
                setTab(nextTab);
              }}
              onSubmitQuestion={handleSubmitFromHome}
              capabilities={capabilities}
            />
          )}
          {(tab === "ask" || tab === "research") && (
            <AskPage
              lang={lang}
              sessionId={session?.session_id}
              savedStoryIds={session?.saved_story_ids || []}
              savedVerseIds={session?.saved_verse_ids || []}
              initialMode={tab === "research" ? "research" : "detailed"}
              pendingSubmission={pendingSubmission}
              resetTrigger={chatResetTick}
              capabilities={capabilities}
              onBookmark={handleToggleBookmark}
              onConversationEvent={handleConversationEvent}
            />
          )}
          {tab === "library" && (
            <LibraryPage
              lang={lang}
              savedVerseIds={session?.saved_verse_ids || []}
              onToggleSaveVerse={(vid) => void handleToggleBookmark("verse", vid)}
            />
          )}
          {(tab === "stories" || tab === "characters") && (
            <StoriesAndGraphPage
              lang={lang}
              savedStoryIds={session?.saved_story_ids || []}
              onToggleSaveStory={(sid) => void handleToggleBookmark("story", sid)}
              initialSubTab={tab === "characters" ? "characters" : "stories"}
              initialTheme={tab === "stories" ? storyThemeFilter : "all"}
            />
          )}
          {tab === "daily" && (
            <DailyAndLearningPage
              mode="daily"
              lang={lang}
              savedVerseIds={session?.saved_verse_ids || []}
              savedStoryIds={session?.saved_story_ids || []}
              onToggleSaveVerse={(vid) => void handleToggleBookmark("verse", vid)}
              onToggleSaveStory={(sid) => void handleToggleBookmark("story", sid)}
            />
          )}
          {tab === "learning" && (
            <DailyAndLearningPage mode="learning" lang={lang} sessionId={session?.session_id} />
          )}
          {tab === "journal" && (
            <JournalAndPrivacyPage session={session} onSessionUpdate={setSession} />
          )}
          {tab === "saved" && (
            <SavedWisdomPage
              lang={lang}
              session={session}
              onSessionUpdate={(updated) => setSession(updated)}
              onGoAsk={() => setTab("ask")}
            />
          )}
          {tab === "settings" && (
            <SettingsPage
              lang={lang}
              onLangChange={setLang}
              darkMode={darkMode}
              onDarkModeChange={setDarkMode}
              largeText={largeText}
              onLargeTextChange={setLargeText}
              session={session}
              onSessionUpdate={setSession}
              capabilities={capabilities}
            />
          )}
          {tab === "about" && <AboutAndSourcesPage />}
          {tab === "admin" && <AdminTelemetryPage />}
        </main>
      </div>

      {/* Footer */}
      <footer className="hidden border-t border-gold/20 py-4 text-center text-xs text-navy/60 dark:text-ivory/60 md:block">
        {t.footerValues} • {BRAND.name} ({BRAND.sanskritName}) — {BRAND.secondaryTagline}
      </footer>

      {/* Responsive Mobile Bottom Bar */}
      <nav className="fixed bottom-0 left-0 right-0 z-30 grid grid-cols-4 border-t border-gold/35 bg-ivory/95 py-1.5 backdrop-blur dark:bg-navy/95 md:hidden">
        {(
          [
            ["home", t.navHome, <Home key="h" className="h-4 w-4" />],
            ["ask", t.navAsk, <MessageSquareHeart key="a" className="h-4 w-4" />],
            ["library", t.navLibrary.split(" ")[1] || t.navLibrary, <BookOpen key="l" className="h-4 w-4" />],
            ["journal", t.navProfile, <User key="p" className="h-4 w-4" />],
          ] as const
        ).map(([id, label, icon]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`flex min-w-0 min-h-[44px] flex-col items-center justify-center gap-0.5 px-1 text-[10px] font-medium ${
              tab === id ? "text-gold" : "text-navy/70 dark:text-ivory/70"
            }`}
          >
            {icon}
            <span className="max-w-full truncate">{label}</span>
          </button>
        ))}
      </nav>
    </div>
  );
};
