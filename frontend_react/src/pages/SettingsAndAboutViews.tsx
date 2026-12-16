import React, { useEffect, useState } from "react";
import { BookmarkCheck, ExternalLink, Info, Settings, ShieldCheck, Trash2, Volume2 } from "lucide-react";
import { api } from "../api";
import { VerseCard } from "../components/VerseCard";
import { BRAND } from "../config/branding";
import { loc, speakBrowserText, UI_COPY } from "../i18n";
import { AdminTelemetry, Lang, SourceRecord, StoryRecord, UserSessionRecord, VerseRecord } from "../types";

export const SavedWisdomPage: React.FC<{
  lang: Lang;
  session: UserSessionRecord | null;
  onSessionUpdate: (s: UserSessionRecord) => void;
  onGoAsk: () => void;
}> = ({ lang, session, onSessionUpdate, onGoAsk }) => {
  const t = UI_COPY[lang];
  const [verseMap, setVerseMap] = useState<Record<string, VerseRecord>>({});
  const [storyMap, setStoryMap] = useState<Record<string, StoryRecord>>({});

  useEffect(() => {
    void api
      .getVerses("all", 200)
      .then((res) => {
        const next: Record<string, VerseRecord> = {};
        res.items.forEach((v) => {
          next[v.verse_id] = v;
        });
        setVerseMap(next);
      })
      .catch(() => {});
    void api
      .getStories("all", "all")
      .then((res) => {
        const next: Record<string, StoryRecord> = {};
        res.items.forEach((s) => {
          next[s.story_id] = s;
        });
        setStoryMap(next);
      })
      .catch(() => {});
  }, []);

  if (!session) {
    return <p className="text-sm text-navy/70 dark:text-ivory/70">Initializing session...</p>;
  }
  const hasItems = session.saved_story_ids.length > 0 || session.saved_verse_ids.length > 0;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <div className="flex items-center gap-2">
          <BookmarkCheck className="h-5 w-5 text-gold" />
          <h2 className="text-lg font-bold text-navy dark:text-ivory">{t.navSaved}</h2>
        </div>
        <span className="rounded-full bg-sage/15 px-3 py-1 text-xs font-medium text-sage dark:text-sage-soft">
          {session.storage_mode === "ephemeral" ? t.ephemeralLabel : t.consentedLabel}
        </span>
      </div>

      {!hasItems && (
        <div className="rounded-2xl border border-gold/35 bg-ivory-card p-5 text-sm text-navy/80 dark:bg-navy-card dark:text-ivory/80">
          No stories or shlokas saved yet. Use the <strong>Save</strong> button on any response,
          verse card, or Daily Wisdom card.
          <div className="mt-3">
            <button
              type="button"
              onClick={onGoAsk}
              className="rounded-xl bg-saffron px-4 py-2 text-xs font-semibold text-white hover:bg-saffron-deep"
            >
              {t.beginBtn}
            </button>
          </div>
        </div>
      )}

      {session.saved_story_ids.length > 0 && (
        <div className="space-y-3 rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
          <h3 className="text-sm font-bold text-navy dark:text-ivory">
            Saved Stories ({session.saved_story_ids.length})
          </h3>
          {session.saved_story_ids.map((id) => {
            const st = storyMap[id];
            return (
              <div
                key={id}
                className="rounded-xl border border-gold/25 bg-ivory p-3.5 text-xs dark:bg-navy"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="text-sm font-bold text-navy dark:text-ivory">
                      {st ? loc(st.title, lang) : id}
                    </div>
                    {st && (
                      <div className="text-[11px] text-saffron">
                        {st.source_work} • {st.section}
                      </div>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    {st && (
                      <button
                        type="button"
                        onClick={() =>
                          speakBrowserText(
                            `${loc(st.title, lang)}. ${loc(st.summary, lang)}`,
                            lang
                          )
                        }
                        className="inline-flex min-h-[30px] items-center gap-1 rounded-lg border border-gold/35 px-2 text-[11px] text-navy dark:text-ivory"
                      >
                        <Volume2 className="h-3 w-3 text-saffron" /> Listen
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={async () =>
                        onSessionUpdate(await api.bookmark(session.session_id, "story", id, "remove"))
                      }
                      className="text-saffron hover:underline"
                    >
                      Remove
                    </button>
                  </div>
                </div>
                {st && (
                  <p className="mt-2 text-xs leading-relaxed text-navy/85 dark:text-ivory/85">
                    {loc(st.summary, lang)}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}

      {session.saved_verse_ids.length > 0 && (
        <div className="space-y-3 rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
          <h3 className="text-sm font-bold text-navy dark:text-ivory">
            Saved Verses ({session.saved_verse_ids.length})
          </h3>
          {session.saved_verse_ids.map((id) => {
            const v = verseMap[id];
            if (v) {
              return (
                <VerseCard
                  key={id}
                  verse={v}
                  lang={lang}
                  saved
                  onToggleSave={async (vid) =>
                    onSessionUpdate(await api.bookmark(session.session_id, "verse", vid, "remove"))
                  }
                  onListen={(txt) => speakBrowserText(txt, lang)}
                />
              );
            }
            return (
              <div
                key={id}
                className="flex items-center justify-between rounded bg-ivory p-2 text-xs dark:bg-navy"
              >
                <span className="font-mono">{id}</span>
                <button
                  type="button"
                  onClick={async () =>
                    onSessionUpdate(await api.bookmark(session.session_id, "verse", id, "remove"))
                  }
                  className="text-saffron hover:underline"
                >
                  Remove
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export const SettingsPage: React.FC<{
  lang: Lang;
  onLangChange: (lang: Lang) => void;
  darkMode: boolean;
  onDarkModeChange: (dark: boolean) => void;
  largeText: boolean;
  onLargeTextChange: (large: boolean) => void;
  session: UserSessionRecord | null;
  onSessionUpdate: (s: UserSessionRecord | null) => void;
  capabilities: AdminTelemetry["capabilities"] | null;
}> = ({
  lang,
  onLangChange,
  darkMode,
  onDarkModeChange,
  largeText,
  onLargeTextChange,
  session,
  onSessionUpdate,
  capabilities,
}) => {
  const t = UI_COPY[lang];
  const [msg, setMsg] = useState("");

  const handleDeleteSession = async () => {
    if (!session) return;
    await api.deleteSession(session.session_id);
    localStorage.removeItem(BRAND.storageKeyPrefix);
    const fresh = await api.createSession(lang).catch(() => null);
    if (fresh) {
      localStorage.setItem(BRAND.storageKeyPrefix, fresh.session_id);
      onSessionUpdate(fresh);
    }
    setMsg("Session permanently cleared.");
  };

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-5 dark:bg-navy-card">
        <div className="flex items-center gap-2">
          <Settings className="h-5 w-5 text-gold" />
          <h2 className="text-lg font-bold text-navy dark:text-ivory">{t.navSettings}</h2>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="rounded-xl border border-gold/25 bg-ivory p-3.5 dark:bg-navy">
            <div className="text-xs font-semibold text-navy dark:text-ivory">Language Preference</div>
            <div className="mt-2 flex gap-2">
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
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium ${
                    lang === code
                      ? "bg-gold text-navy"
                      : "border border-gold/30 text-navy dark:text-ivory"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-gold/25 bg-ivory p-3.5 dark:bg-navy">
            <div className="text-xs font-semibold text-navy dark:text-ivory">Theme & Readability</div>
            <div className="mt-2 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => onDarkModeChange(!darkMode)}
                className="rounded-lg border border-gold/40 px-3 py-1.5 text-xs font-medium text-navy dark:text-ivory"
              >
                {darkMode ? "Switch to Warm Ivory Light" : "Switch to Deep Navy Dark"}
              </button>
              <button
                type="button"
                onClick={() => onLargeTextChange(!largeText)}
                className={`rounded-lg border px-3 py-1.5 text-xs font-medium ${
                  largeText
                    ? "border-saffron bg-saffron/15 text-saffron"
                    : "border-gold/40 text-navy dark:text-ivory"
                }`}
              >
                A+ {t.elderlyMode}
              </button>
            </div>
          </div>
        </div>

        {/* Multimodal Capability Honesty Panel */}
        <div className="mt-4 rounded-xl border border-gold/25 bg-ivory p-3.5 text-xs dark:bg-navy">
          <div className="font-semibold text-navy dark:text-ivory">
            Multimodal Processing Status (Transparent Disclosure)
          </div>
          <ul className="mt-1.5 space-y-1 text-navy/80 dark:text-ivory/80">
            <li>
              • Documents (<code>.txt</code> / <code>.docx</code> / <code>.pdf</code>): <strong>Active</strong> (<code>pypdf</code> + prompt-injection sanitization)
            </li>
            <li>
              • Photo Otsu Preprocessing: <strong>Active</strong> (Pillow/NumPy binarization)
            </li>
            <li>
              • Native Handwriting OCR (Tesseract / TrOCR):{" "}
              <strong>{capabilities?.tesseract || capabilities?.trocr_cached ? "Active" : "Not installed on host (manual edit fallback active)"}</strong>
            </li>
            <li>
              • Offline Speech Recognition (Whisper):{" "}
              <strong>{capabilities?.faster_whisper || capabilities?.openai_whisper ? "Active" : "Not installed on host (browser SpeechRecognition fallback where supported)"}</strong>
            </li>
          </ul>
        </div>

        {/* Optional History & Consent */}
        {session && (
          <div className="mt-4 rounded-xl border border-sage/35 bg-sage-soft/50 p-3.5 text-xs dark:bg-sage/10">
            <div className="flex items-center gap-1.5 font-semibold text-sage dark:text-sage-soft">
              <ShieldCheck className="h-4 w-4" />
              Privacy & History Controls ({session.storage_mode === "ephemeral" ? t.ephemeralLabel : t.consentedLabel})
            </div>
            <label className="mt-2 flex cursor-pointer items-center gap-2 text-navy dark:text-ivory">
              <input
                type="checkbox"
                checked={session.consent_granted}
                onChange={async (e) => {
                  const updated = await api.setConsent(session.session_id, e.target.checked);
                  onSessionUpdate(updated);
                }}
                className="accent-saffron"
              />
              Opt in to local SQLite session persistence (7-day retention; never used for model training)
            </label>
            <div className="mt-2.5 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => void handleDeleteSession()}
                className="inline-flex items-center gap-1 rounded-lg border border-saffron/50 px-3 py-1.5 font-medium text-saffron hover:bg-saffron/10"
              >
                <Trash2 className="h-3.5 w-3.5" /> Reset & Delete Current Session
              </button>
              {msg && <span className="self-center text-sage dark:text-sage-soft">{msg}</span>}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export const AboutAndSourcesPage: React.FC = () => {
  const [sources, setSources] = useState<SourceRecord[]>([]);

  useEffect(() => {
    void api
      .getSources()
      .then((res) => setSources(res.sources || []))
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-5 dark:bg-navy-card">
        <div className="flex items-center gap-2">
          <Info className="h-5 w-5 text-gold" />
          <h2 className="text-lg font-bold text-navy dark:text-ivory">
            About {BRAND.name} ({BRAND.sanskritName} · {BRAND.teluguName})
          </h2>
        </div>
        <p className="mt-2 text-sm text-navy/85 dark:text-ivory/85">
          <strong>{BRAND.primaryTagline}</strong> {BRAND.affiliationNotice}
        </p>
        <p className="mt-2 text-xs text-saffron">{BRAND.coreValues.join(" · ")}</p>
      </div>

      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-5 dark:bg-navy-card">
        <h3 className="text-base font-bold text-navy dark:text-ivory">
          Verified Scriptural Sources & Licenses
        </h3>
        <div className="mt-3 space-y-2.5">
          {sources.map((src) => (
            <div
              key={src.source_id}
              className="rounded-xl border border-gold/25 bg-ivory p-3 text-xs dark:bg-navy"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="font-bold text-navy dark:text-ivory">{src.title}</span>
                <span className="rounded-full bg-sage/15 px-2 py-0.5 font-medium text-sage dark:text-sage-soft">
                  {src.license} • {src.status}
                </span>
              </div>
              {src.url && (
                <a
                  href={src.url}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-1 inline-flex items-center gap-1 text-saffron hover:underline"
                >
                  {src.url} <ExternalLink className="h-3 w-3" />
                </a>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
