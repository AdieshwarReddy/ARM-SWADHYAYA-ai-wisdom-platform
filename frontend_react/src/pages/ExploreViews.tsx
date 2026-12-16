import React, { useEffect, useMemo, useState } from "react";
import {
  Bookmark,
  BookmarkCheck,
  BookOpen,
  Check,
  ChevronDown,
  ChevronUp,
  Compass,
  Download,
  HelpCircle,
  Search,
  Share2,
  ShieldAlert,
  Users,
  Volume2,
} from "lucide-react";
import { api } from "../api";
import { AudioPlayerBar } from "../components/AudioPlayerBar";
import { KnowledgeGraphView } from "../components/KnowledgeGraphView";
import { VerseCard } from "../components/VerseCard";
import { BRAND } from "../config/branding";
import { loc, locList, speakBrowserText } from "../i18n";
import {
  CharacterProfile,
  Lang,
  LibraryCollection,
  StoryRecord,
  VerseRecord,
} from "../types";

export const LibraryPage: React.FC<{
  lang: Lang;
  savedVerseIds: string[];
  onToggleSaveVerse: (vid: string) => void;
}> = ({ lang, savedVerseIds, onToggleSaveVerse }) => {
  const [collections, setCollections] = useState<LibraryCollection[]>([]);
  const [work, setWork] = useState("all");
  const [section, setSection] = useState("all");
  const [verses, setVerses] = useState<VerseRecord[]>([]);
  const [search, setSearch] = useState("");
  const [activeAudioVerse, setActiveAudioVerse] = useState<VerseRecord | null>(null);

  useEffect(() => {
    void api
      .getLibraryCollections()
      .then((res) => setCollections(res.items))
      .catch(() => {});
  }, []);

  useEffect(() => {
    setSection("all");
  }, [work]);

  useEffect(() => {
    void api
      .getVerses(work, 200, section)
      .then((res) => setVerses(res.items))
      .catch(() => {});
  }, [work, section]);

  const activeCollection = useMemo(
    () => collections.find((c) => c.key === work) || null,
    [collections, work]
  );

  const availableSections = useMemo(() => {
    if (activeCollection) return activeCollection.sections;
    const seen = new Map<string, { section_number: string; section_name: string; verse_count: number }>();
    verses.forEach((v) => {
      const k = v.section_name || v.section_number;
      const cur = seen.get(k) || {
        section_number: v.section_number,
        section_name: v.section_name,
        verse_count: 0,
      };
      cur.verse_count += 1;
      seen.set(k, cur);
    });
    return Array.from(seen.values());
  }, [activeCollection, verses]);

  const filtered = useMemo(() => {
    if (!search.trim()) return verses;
    const q = search.toLowerCase();
    return verses.filter(
      (v) =>
        v.canonical_ref.toLowerCase().includes(q) ||
        v.work.toLowerCase().includes(q) ||
        v.section_name.toLowerCase().includes(q) ||
        loc(v.meanings, lang).toLowerCase().includes(q) ||
        v.sanskrit_devanagari.toLowerCase().includes(q) ||
        v.transliteration_iast.toLowerCase().includes(q) ||
        v.themes.some((t) => t.toLowerCase().includes(q))
    );
  }, [verses, search, lang]);

  return (
    <div className="space-y-4">
      {/* Header & Honest Completeness Disclaimer */}
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-gold" />
            <div>
              <h2 className="text-lg font-bold text-navy dark:text-ivory">
                Verified Scripture Library
              </h2>
              <p className="text-xs text-navy/65 dark:text-ivory/65">
                Public-domain canonical texts paired with CC-BY-4.0 reviewed EN/TE/HI meanings.
              </p>
            </div>
          </div>
          <span className="inline-flex items-center gap-1 rounded-full bg-saffron/15 px-3 py-1 text-[11px] font-semibold text-saffron-deep dark:text-saffron">
            <ShieldAlert className="h-3.5 w-3.5" />
            Partial Starter Corpus (Incomplete Works Labeled)
          </span>
        </div>

        {/* Collection Completeness Cards */}
        {collections.length > 0 && (
          <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
            {collections.map((col) => {
              const selected = work === col.key;
              return (
                <button
                  key={col.key}
                  type="button"
                  onClick={() => setWork(selected ? "all" : col.key)}
                  className={`min-w-0 rounded-xl border p-3.5 text-left transition ${
                    selected
                      ? "border-gold bg-gold/10 ring-1 ring-gold/60 dark:bg-navy-light"
                      : "border-gold/30 bg-ivory hover:border-gold/60 dark:bg-navy"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-1.5">
                    <span className="text-sm font-bold text-navy dark:text-ivory">{col.title}</span>
                    <span className="rounded-full bg-sage/15 px-2 py-0.5 text-[10px] font-semibold text-sage dark:text-sage-soft">
                      {col.verification_status === "complete" ? "Complete" : "Partial Sample"}
                    </span>
                  </div>
                  <p className="mt-0.5 text-[11px] text-saffron">{col.attribution}</p>
                  <p className="mt-1.5 line-clamp-2 text-xs text-navy/75 dark:text-ivory/75">
                    {col.description}
                  </p>
                  <div className="mt-2.5 flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-navy/75 dark:text-ivory/75">
                    <span>
                      <strong>{col.verified_verses}</strong>
                      {col.expected_verses_total
                        ? ` / ${col.expected_verses_total} verses (${col.completeness_pct}%)`
                        : " verified verses"}
                    </span>
                    <span>
                      <strong>{col.covered_sections_count}</strong> / {col.expected_sections_total}{" "}
                      {col.section_label}
                    </span>
                    <span>
                      <strong>{col.verified_stories}</strong> stories
                    </span>
                  </div>
                  <div className="mt-1 text-[10px] text-navy/55 dark:text-ivory/55">
                    {col.edition_note} • {col.languages.join(" / ").toUpperCase()}
                  </div>
                </button>
              );
            })}
          </div>
        )}

        {/* Filter Bar */}
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <select
            aria-label="Filter collection"
            value={work}
            onChange={(e) => setWork(e.target.value)}
            className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="all">All Collections</option>
            <option value="Bhagavad Gita">Bhagavad Gita</option>
            <option value="Valmiki Ramayana">Valmiki Ramayana</option>
            <option value="Mahabharata">Mahabharata</option>
            <option value="Pancha Mahakavyas">Pancha Mahakavyas</option>
          </select>

          <select
            aria-label="Filter chapter or section"
            value={section}
            onChange={(e) => setSection(e.target.value)}
            className="max-w-full rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="all">
              All {activeCollection ? activeCollection.section_label : "Sections"} (
              {availableSections.length})
            </option>
            {availableSections.map((sec) => (
              <option key={sec.section_name} value={sec.section_name}>
                {sec.section_number} — {sec.section_name} ({sec.verse_count})
              </option>
            ))}
          </select>

          <div className="relative min-w-[200px] flex-1">
            <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-navy/45 dark:text-ivory/45" />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search ref (e.g. 2.47), Sanskrit, theme, or meaning..."
              className="w-full rounded-lg border border-gold/40 bg-ivory py-1.5 pl-8 pr-3 text-xs text-navy dark:bg-navy dark:text-ivory"
            />
          </div>

          <span className="text-xs font-medium text-navy/65 dark:text-ivory/65">
            Showing {filtered.length} verified verses
          </span>
        </div>
      </div>

      {/* Inline Audio Narration Controller when user selects Listen */}
      {activeAudioVerse && (
        <div className="rounded-2xl border border-gold/45 bg-ivory-card p-3 dark:bg-navy-card">
          <div className="mb-2 flex items-center justify-between text-xs font-semibold text-navy dark:text-gold">
            <span>Narrating: {activeAudioVerse.canonical_ref}</span>
            <button
              type="button"
              onClick={() => setActiveAudioVerse(null)}
              className="text-saffron hover:underline"
            >
              Close Player
            </button>
          </div>
          <AudioPlayerBar
            lang={lang}
            fullText={`${activeAudioVerse.canonical_ref}. ${loc(activeAudioVerse.meanings, lang)}. ${loc(activeAudioVerse.practical_application, lang)}`}
            storyText={loc(activeAudioVerse.philosophical_context, lang)}
            meaningText={loc(activeAudioVerse.meanings, lang)}
          />
        </div>
      )}

      <div className="space-y-3">
        {filtered.length === 0 ? (
          <div className="rounded-2xl border border-gold/35 bg-ivory-card p-6 text-center text-sm text-navy/70 dark:bg-navy-card dark:text-ivory/70">
            No verified verses matched this filter. Try clearing search or selecting All Collections.
          </div>
        ) : (
          filtered.map((v) => (
            <VerseCard
              key={v.verse_id}
              verse={v}
              lang={lang}
              saved={savedVerseIds.includes(v.verse_id)}
              onToggleSave={onToggleSaveVerse}
              onListen={() => setActiveAudioVerse(v)}
            />
          ))
        )}
      </div>
    </div>
  );
};

export const StoriesAndGraphPage: React.FC<{
  lang: Lang;
  savedStoryIds: string[];
  onToggleSaveStory: (sid: string) => void;
  initialSubTab?: "stories" | "characters" | "graph";
  initialTheme?: string;
}> = ({
  lang,
  savedStoryIds,
  onToggleSaveStory,
  initialSubTab = "stories",
  initialTheme = "all",
}) => {
  const [subTab, setSubTab] = useState<"stories" | "characters" | "graph">(initialSubTab);
  const [stories, setStories] = useState<StoryRecord[]>([]);
  const [characters, setCharacters] = useState<CharacterProfile[]>([]);
  const [selectedTheme, setSelectedTheme] = useState(initialTheme);
  const [selectedWork, setSelectedWork] = useState("all");
  const [selectedCharacter, setSelectedCharacter] = useState("all");
  const [storySearch, setStorySearch] = useState("");
  const [expandedStoryId, setExpandedStoryId] = useState<string | null>(null);
  const [copiedStoryId, setCopiedStoryId] = useState<string | null>(null);
  const [activeAudioStory, setActiveAudioStory] = useState<StoryRecord | null>(null);

  const [charWork, setCharWork] = useState("all");
  const [charSearch, setCharSearch] = useState("");
  const [activeCharName, setActiveCharName] = useState<string>("");

  useEffect(() => {
    setSubTab(initialSubTab);
  }, [initialSubTab]);

  useEffect(() => {
    setSelectedTheme(initialTheme);
  }, [initialTheme]);

  useEffect(() => {
    void api.getStories("all", "all").then((r) => setStories(r.items)).catch(() => {});
    void api
      .getCharacters()
      .then((r) => {
        setCharacters(r.items);
        if (r.items.length > 0 && !activeCharName) setActiveCharName(r.items[0].name);
      })
      .catch(() => {});
  }, []);

  const allThemes = useMemo(
    () => Array.from(new Set(stories.flatMap((s) => s.themes))).sort(),
    [stories]
  );
  const allWorks = useMemo(
    () => Array.from(new Set(stories.map((s) => s.source_work))).sort(),
    [stories]
  );
  const allStoryCharacters = useMemo(
    () => Array.from(new Set(stories.flatMap((s) => s.characters))).sort(),
    [stories]
  );

  const filteredStories = useMemo(() => {
    const q = storySearch.trim().toLowerCase();
    return stories.filter((s) => {
      if (selectedTheme !== "all" && !s.themes.includes(selectedTheme)) return false;
      if (selectedWork !== "all" && s.source_work !== selectedWork) return false;
      if (selectedCharacter !== "all" && !s.characters.includes(selectedCharacter)) return false;
      if (!q) return true;
      return (
        loc(s.title, lang).toLowerCase().includes(q) ||
        loc(s.summary, lang).toLowerCase().includes(q) ||
        s.section.toLowerCase().includes(q) ||
        s.characters.some((c) => c.toLowerCase().includes(q)) ||
        s.themes.some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [stories, selectedTheme, selectedWork, selectedCharacter, storySearch, lang]);

  const filteredCharacters = useMemo(() => {
    const q = charSearch.trim().toLowerCase();
    return characters.filter((c) => {
      if (charWork !== "all" && !c.works.includes(charWork)) return false;
      if (!q) return true;
      return (
        c.name.toLowerCase().includes(q) ||
        c.works.some((w) => w.toLowerCase().includes(q)) ||
        c.themes.some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [characters, charWork, charSearch]);

  const activeCharacter = useMemo(
    () =>
      filteredCharacters.find((c) => c.name === activeCharName) ||
      filteredCharacters[0] ||
      null,
    [filteredCharacters, activeCharName]
  );

  const shareStory = async (st: StoryRecord) => {
    const text = `${BRAND.name} — ${loc(st.title, lang)} (${st.source_work}, ${st.section})\n\n${loc(st.summary, lang)}\n\nReflection: ${loc(st.reflection_question, lang)}`;
    if (navigator.share) {
      await navigator.share({ title: loc(st.title, lang), text }).catch(() => {});
      return;
    }
    await navigator.clipboard?.writeText(text).catch(() => {});
    setCopiedStoryId(st.story_id);
    window.setTimeout(() => setCopiedStoryId(null), 1800);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        {(
          [
            ["stories", `Story Explorer (${filteredStories.length}/${stories.length})`],
            ["characters", `Character Explorer (${characters.length})`],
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
          <div className="flex flex-wrap items-center gap-2 rounded-xl border border-gold/35 bg-ivory-card p-3 dark:bg-navy-card">
            <select
              aria-label="Filter theme"
              value={selectedTheme}
              onChange={(e) => setSelectedTheme(e.target.value)}
              className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
            >
              <option value="all">All {allThemes.length} Life Themes</option>
              {allThemes.map((t) => (
                <option key={t} value={t}>
                  {t.replace(/_/g, " ")}
                </option>
              ))}
            </select>

            <select
              aria-label="Filter scripture work"
              value={selectedWork}
              onChange={(e) => setSelectedWork(e.target.value)}
              className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
            >
              <option value="all">All Scriptures ({allWorks.length})</option>
              {allWorks.map((w) => (
                <option key={w} value={w}>
                  {w}
                </option>
              ))}
            </select>

            <select
              aria-label="Filter character"
              value={selectedCharacter}
              onChange={(e) => setSelectedCharacter(e.target.value)}
              className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
            >
              <option value="all">All Characters ({allStoryCharacters.length})</option>
              {allStoryCharacters.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>

            <div className="relative min-w-[180px] flex-1">
              <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-navy/45 dark:text-ivory/45" />
              <input
                type="search"
                value={storySearch}
                onChange={(e) => setStorySearch(e.target.value)}
                placeholder="Search title, dilemma, character..."
                className="w-full rounded-lg border border-gold/40 bg-ivory py-1.5 pl-8 pr-3 text-xs text-navy dark:bg-navy dark:text-ivory"
              />
            </div>
          </div>

          {activeAudioStory && (
            <div className="rounded-2xl border border-gold/45 bg-ivory-card p-3 dark:bg-navy-card">
              <div className="mb-2 flex items-center justify-between text-xs font-semibold text-navy dark:text-gold">
                <span>Story Audio: {loc(activeAudioStory.title, lang)}</span>
                <button
                  type="button"
                  onClick={() => setActiveAudioStory(null)}
                  className="text-saffron hover:underline"
                >
                  Close Player
                </button>
              </div>
              <AudioPlayerBar
                lang={lang}
                fullText={`${loc(activeAudioStory.title, lang)}. ${loc(activeAudioStory.summary, lang)}. ${loc(activeAudioStory.modern_applications, lang)}`}
                storyText={loc(activeAudioStory.summary, lang)}
                meaningText={loc(activeAudioStory.traditional_interpretation, lang)}
              />
            </div>
          )}

          {filteredStories.map((st) => {
            const expanded = expandedStoryId === st.story_id;
            const actions = locList(st.practical_actions, lang);
            return (
              <div
                key={st.story_id}
                className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div className="min-w-0 flex-1">
                    <h3 className="font-bold text-navy dark:text-ivory">{loc(st.title, lang)}</h3>
                    <p className="mt-0.5 text-xs text-saffron">
                      {st.source_work} • {st.section} • {st.characters.join(", ")}
                    </p>
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5">
                    <button
                      type="button"
                      onClick={() => setActiveAudioStory(st)}
                      className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                    >
                      <Volume2 className="h-3.5 w-3.5 text-saffron" /> Listen
                    </button>
                    <button
                      type="button"
                      onClick={() => void shareStory(st)}
                      className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                    >
                      {copiedStoryId === st.story_id ? (
                        <Check className="h-3.5 w-3.5 text-sage" />
                      ) : (
                        <Share2 className="h-3.5 w-3.5 text-gold" />
                      )}
                      {copiedStoryId === st.story_id ? "Copied" : "Share"}
                    </button>
                    <button
                      type="button"
                      onClick={() => onToggleSaveStory(st.story_id)}
                      className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                    >
                      {savedStoryIds.includes(st.story_id) ? (
                        <BookmarkCheck className="h-3.5 w-3.5 text-sage dark:text-sage-soft" />
                      ) : (
                        <Bookmark className="h-3.5 w-3.5 text-gold" />
                      )}
                      {savedStoryIds.includes(st.story_id) ? "Saved" : "Save"}
                    </button>
                  </div>
                </div>

                <p className="mt-2 text-sm leading-relaxed text-navy/90 dark:text-ivory/90">
                  {loc(st.summary, lang)}
                </p>

                <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap gap-1">
                    {st.themes.map((th) => (
                      <span
                        key={th}
                        className="rounded-full bg-gold/15 px-2 py-0.5 text-[10px] font-medium text-navy dark:text-gold"
                      >
                        {th.replace(/_/g, " ")}
                      </span>
                    ))}
                  </div>
                  <button
                    type="button"
                    onClick={() => setExpandedStoryId(expanded ? null : st.story_id)}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-saffron hover:underline"
                  >
                    {expanded ? "Hide Story Arc & Guidance" : "Conflict, Decision & Guidance"}
                    {expanded ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
                  </button>
                </div>

                {expanded && (
                  <div className="mt-3 space-y-2 border-t border-gold/25 pt-3 text-xs text-navy/85 dark:text-ivory/85">
                    <div>
                      <strong>Central Conflict:</strong> {loc(st.central_conflict, lang)}
                    </div>
                    <div>
                      <strong>Decisions Taken:</strong> {loc(st.decisions_taken, lang)}
                    </div>
                    <div>
                      <strong>Consequences:</strong> {loc(st.consequences, lang)}
                    </div>
                    <div>
                      <strong>Traditional Teaching:</strong> {loc(st.traditional_interpretation, lang)}
                    </div>
                    <div className="text-sage dark:text-sage-soft">
                      <strong>Modern Application:</strong> {loc(st.modern_applications, lang)}
                    </div>
                    {actions.length > 0 && (
                      <div>
                        <strong>Practical Actions:</strong>
                        <ul className="mt-1 list-disc space-y-0.5 pl-4">
                          {actions.map((a, idx) => (
                            <li key={idx}>{a}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                    <div className="italic text-saffron">
                      <strong>Reflection:</strong> {loc(st.reflection_question, lang)}
                    </div>
                    {st.supporting_verse_ids.length > 0 && (
                      <div className="text-[11px] text-navy/60 dark:text-ivory/60">
                        Verified verse IDs: {st.supporting_verse_ids.join(", ")}
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {subTab === "characters" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2 rounded-xl border border-gold/35 bg-ivory-card p-3 dark:bg-navy-card">
            <select
              aria-label="Filter characters by scripture"
              value={charWork}
              onChange={(e) => setCharWork(e.target.value)}
              className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
            >
              <option value="all">All Scriptures</option>
              {Array.from(new Set(characters.flatMap((c) => c.works)))
                .sort()
                .map((w) => (
                  <option key={w} value={w}>
                    {w}
                  </option>
                ))}
            </select>
            <div className="relative min-w-[200px] flex-1">
              <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-navy/45 dark:text-ivory/45" />
              <input
                type="search"
                value={charSearch}
                onChange={(e) => setCharSearch(e.target.value)}
                placeholder="Search character, work, or life theme..."
                className="w-full rounded-lg border border-gold/40 bg-ivory py-1.5 pl-8 pr-3 text-xs text-navy dark:bg-navy dark:text-ivory"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            {/* Character Directory */}
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:col-span-5 lg:grid-cols-1">
              {filteredCharacters.map((ch) => {
                const isSelected = activeCharacter?.name === ch.name;
                return (
                  <button
                    key={ch.name}
                    type="button"
                    onClick={() => setActiveCharName(ch.name)}
                    className={`rounded-2xl border p-3.5 text-left transition ${
                      isSelected
                        ? "border-gold bg-gold/10 ring-1 ring-gold/60 dark:bg-navy-light"
                        : "border-gold/35 bg-ivory-card hover:border-gold/60 dark:bg-navy-card"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <Users className="h-4 w-4 text-saffron" />
                        <h3 className="font-bold text-navy dark:text-ivory">{ch.name}</h3>
                      </div>
                      <span className="text-[11px] font-medium text-sage dark:text-sage-soft">
                        {ch.stories.length}S · {ch.verses.length}V
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-navy/70 dark:text-ivory/70">
                      {ch.works.join(", ")}
                    </p>
                  </button>
                );
              })}
            </div>

            {/* Verified Character Dossier */}
            <div className="lg:col-span-7">
              {activeCharacter ? (
                <div className="space-y-4 rounded-2xl border border-gold/40 bg-ivory-card p-5 dark:bg-navy-card">
                  <div>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="text-lg font-bold text-navy dark:text-ivory">
                        {activeCharacter.name} — Verified Corpus Dossier
                      </h3>
                      <span className="rounded-full bg-sage/15 px-2.5 py-0.5 text-[11px] font-semibold text-sage dark:text-sage-soft">
                        Source-Grounded Only
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-saffron">
                      Works: {activeCharacter.works.join(" • ")}
                    </p>
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {activeCharacter.themes.map((th) => (
                        <span
                          key={th}
                          className="rounded-full bg-gold/15 px-2.5 py-0.5 text-[10px] font-medium text-navy dark:text-gold"
                        >
                          {th.replace(/_/g, " ")}
                        </span>
                      ))}
                    </div>
                  </div>

                  {activeCharacter.kg_relations && activeCharacter.kg_relations.length > 0 && (
                    <div className="rounded-xl border border-gold/25 bg-ivory p-3 dark:bg-navy">
                      <div className="text-xs font-semibold text-navy dark:text-gold">
                        Knowledge Graph Relationships
                      </div>
                      <div className="mt-1.5 flex flex-wrap gap-1.5">
                        {activeCharacter.kg_relations.slice(0, 10).map((rel, idx) => (
                          <span
                            key={`${rel.relation}-${idx}`}
                            className="rounded-lg border border-gold/30 px-2 py-0.5 text-[11px] text-navy/85 dark:text-ivory/85"
                          >
                            {rel.relation.replace(/_/g, " ")} → <strong>{rel.target_label}</strong>
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="space-y-3">
                    <div className="text-xs font-bold uppercase tracking-wide text-navy/70 dark:text-gold">
                      Recorded Decisions & Consequences ({activeCharacter.stories.length})
                    </div>
                    {activeCharacter.stories.map((st) => (
                      <div
                        key={st.story_id}
                        className="rounded-xl border border-gold/25 bg-ivory p-3.5 text-xs dark:bg-navy"
                      >
                        <div className="font-bold text-navy dark:text-ivory">
                          {loc(st.title, lang)}{" "}
                          <span className="font-normal text-saffron">({st.section})</span>
                        </div>
                        <p className="mt-1.5 text-navy/85 dark:text-ivory/85">
                          <strong>Conflict:</strong> {loc(st.central_conflict, lang)}
                        </p>
                        <p className="mt-1 text-navy/85 dark:text-ivory/85">
                          <strong>Decision:</strong> {loc(st.decisions_taken, lang)}
                        </p>
                        <p className="mt-1 text-sage dark:text-sage-soft">
                          <strong>Consequence:</strong> {loc(st.consequences, lang)}
                        </p>
                      </div>
                    ))}
                  </div>

                  {activeCharacter.verses.length > 0 && (
                    <div className="space-y-2">
                      <div className="text-xs font-bold uppercase tracking-wide text-navy/70 dark:text-gold">
                        Associated Verified Passages ({activeCharacter.verses.length})
                      </div>
                      {activeCharacter.verses.slice(0, 3).map((v) => (
                        <VerseCard key={v.verse_id} verse={v} lang={lang} compact />
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <div className="rounded-2xl border border-gold/35 bg-ivory-card p-5 text-sm text-navy/70 dark:bg-navy-card dark:text-ivory/70">
                  No character matched your filter.
                </div>
              )}
            </div>
          </div>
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
  savedVerseIds?: string[];
  savedStoryIds?: string[];
  onToggleSaveVerse?: (vid: string) => void;
  onToggleSaveStory?: (sid: string) => void;
}> = ({
  mode,
  lang,
  sessionId,
  savedVerseIds = [],
  savedStoryIds = [],
  onToggleSaveVerse,
  onToggleSaveStory,
}) => {
  const [daily, setDaily] = useState<{
    date: string;
    verse: VerseRecord;
    story: StoryRecord | null;
  } | null>(null);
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
  const [quizChecked, setQuizChecked] = useState(false);
  const [scoreMsg, setScoreMsg] = useState("");
  const [cardTrack, setCardTrack] = useState<"all" | "beginner" | "philosophical">("all");
  const [cards, setCards] = useState<{ track: string; verse: VerseRecord }[]>([]);
  const [flippedIds, setFlippedIds] = useState<Record<string, boolean>>({});
  const [copiedDaily, setCopiedDaily] = useState(false);

  useEffect(() => {
    if (mode === "daily") {
      void api.getDaily().then(setDaily).catch(() => {});
    } else {
      setQuizChecked(false);
      setScoreMsg("");
      setAnswers({});
      void api.getQuiz(lang).then((r) => setQuiz(r.items)).catch(() => {});
      void api
        .getFlashcards(cardTrack)
        .then((r) => setCards(r.items.slice(0, 8)))
        .catch(() => {});
    }
  }, [mode, lang, cardTrack]);

  if (mode === "daily") {
    const shareDailyCard = async () => {
      if (!daily) return;
      const lines = [
        `${BRAND.name} — Daily Wisdom (${daily.date})`,
        `${daily.verse.canonical_ref}`,
        daily.verse.sanskrit_devanagari,
        daily.verse.transliteration_iast,
        `Meaning: ${loc(daily.verse.meanings, lang)}`,
        daily.story ? `Story: ${loc(daily.story.title, lang)}` : "",
        `Source License: ${daily.verse.license}`,
      ].filter(Boolean);
      const text = lines.join("\n\n");
      if (navigator.share) {
        await navigator.share({ title: `${BRAND.name} Daily Wisdom`, text }).catch(() => {});
        return;
      }
      await navigator.clipboard?.writeText(text).catch(() => {});
      setCopiedDaily(true);
      window.setTimeout(() => setCopiedDaily(false), 1800);
    };

    const dailyActions = daily?.story ? locList(daily.story.practical_actions, lang) : [];

    return (
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
          <div>
            <h2 className="text-lg font-bold text-navy dark:text-ivory">Daily Shloka & Story</h2>
            <p className="text-xs text-navy/65 dark:text-ivory/65">{daily?.date}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {daily && (
              <button
                type="button"
                onClick={() => void shareDailyCard()}
                className="inline-flex min-h-[38px] items-center gap-1.5 rounded-xl border border-gold/45 px-3 py-1.5 text-xs font-semibold text-navy hover:bg-gold/15 dark:text-ivory"
              >
                {copiedDaily ? (
                  <Check className="h-3.5 w-3.5 text-sage" />
                ) : (
                  <Share2 className="h-3.5 w-3.5 text-gold" />
                )}
                {copiedDaily ? "Copied Card" : "Share Card"}
              </button>
            )}
            <a
              href="/v1/offline-bundle"
              download="arm_swadhyaya_offline_corpus.json"
              className="inline-flex min-h-[38px] items-center gap-1.5 rounded-xl border border-gold/45 px-3 py-1.5 text-xs font-semibold text-navy hover:bg-gold/15 dark:text-ivory"
            >
              <Download className="h-3.5 w-3.5 text-saffron" />
              Offline Library (.json)
            </a>
          </div>
        </div>

        {daily?.verse && (
          <AudioPlayerBar
            lang={lang}
            fullText={`${daily.verse.canonical_ref}. ${loc(daily.verse.meanings, lang)}. ${
              daily.story ? `${loc(daily.story.title, lang)}. ${loc(daily.story.summary, lang)}` : ""
            }`}
            storyText={daily.story ? loc(daily.story.summary, lang) : loc(daily.verse.philosophical_context, lang)}
            meaningText={loc(daily.verse.meanings, lang)}
          />
        )}

        {daily?.verse && (
          <VerseCard
            verse={daily.verse}
            lang={lang}
            saved={savedVerseIds.includes(daily.verse.verse_id)}
            onToggleSave={onToggleSaveVerse}
            onListen={(txt) => speakBrowserText(txt, lang)}
          />
        )}

        {daily?.story && (
          <div className="space-y-2 rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Compass className="h-4 w-4 text-saffron" />
                <h3 className="font-bold text-navy dark:text-ivory">{loc(daily.story.title, lang)}</h3>
              </div>
              {onToggleSaveStory && (
                <button
                  type="button"
                  onClick={() => onToggleSaveStory(daily.story!.story_id)}
                  className="inline-flex min-h-[34px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
                >
                  {savedStoryIds.includes(daily.story.story_id) ? (
                    <BookmarkCheck className="h-3.5 w-3.5 text-sage dark:text-sage-soft" />
                  ) : (
                    <Bookmark className="h-3.5 w-3.5 text-gold" />
                  )}
                  {savedStoryIds.includes(daily.story.story_id) ? "Saved" : "Save Story"}
                </button>
              )}
            </div>
            <p className="text-xs text-saffron">
              {daily.story.source_work} • {daily.story.section} • {daily.story.characters.join(", ")}
            </p>
            <p className="text-sm leading-relaxed text-navy/90 dark:text-ivory/90">
              {loc(daily.story.summary, lang)}
            </p>
            {dailyActions.length > 0 && (
              <div className="text-xs text-sage dark:text-sage-soft">
                <strong>Practical Action:</strong> {dailyActions[0]}
              </div>
            )}
            <p className="text-xs italic text-saffron">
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
    setQuizChecked(true);
    setScoreMsg(`Score: ${score} / ${quiz.length}`);
    if (sessionId && quiz.length > 0) {
      await api.recordQuiz(sessionId, score, quiz.length).catch(() => {});
    }
  };

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <HelpCircle className="h-5 w-5 text-saffron" />
            <div>
              <h2 className="text-lg font-bold text-navy dark:text-ivory">
                Sanskrit Flashcards & Verified Wisdom Quiz
              </h2>
              <p className="text-xs text-navy/65 dark:text-ivory/65">
                Tap any flashcard to flip between Sanskrit & meaning.
              </p>
            </div>
          </div>
          <select
            aria-label="Study track filter"
            value={cardTrack}
            onChange={(e) => setCardTrack(e.target.value as "all" | "beginner" | "philosophical")}
            className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="all">All Tracks</option>
            <option value="beginner">Beginner Practical</option>
            <option value="philosophical">Philosophical</option>
          </select>
        </div>

        <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
          {cards.map((c) => {
            const flipped = Boolean(flippedIds[c.verse.verse_id]);
            return (
              <div
                key={c.verse.verse_id}
                className="flex flex-col justify-between rounded-xl border border-gold/30 bg-ivory p-3.5 dark:bg-navy"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[11px] font-semibold uppercase text-saffron">
                      {c.track} • {c.verse.canonical_ref}
                    </span>
                    <button
                      type="button"
                      onClick={() => speakBrowserText(loc(c.verse.meanings, lang), lang)}
                      className="inline-flex min-h-[28px] items-center gap-1 rounded border border-gold/30 px-2 text-[10px] text-navy dark:text-ivory"
                    >
                      <Volume2 className="h-3 w-3 text-saffron" /> Listen
                    </button>
                  </div>
                  {!flipped ? (
                    <div className="mt-2">
                      <p className="text-sm font-semibold text-navy dark:text-ivory">
                        {c.verse.sanskrit_devanagari}
                      </p>
                      <p className="mt-1 text-[11px] italic text-navy/70 dark:text-ivory/70">
                        {c.verse.transliteration_iast}
                      </p>
                    </div>
                  ) : (
                    <div className="mt-2 space-y-1 text-xs">
                      <p className="font-medium text-navy dark:text-ivory">
                        {loc(c.verse.meanings, lang)}
                      </p>
                      <p className="text-sage dark:text-sage-soft">
                        {loc(c.verse.practical_application, lang)}
                      </p>
                    </div>
                  )}
                </div>
                <button
                  type="button"
                  onClick={() =>
                    setFlippedIds((prev) => ({
                      ...prev,
                      [c.verse.verse_id]: !flipped,
                    }))
                  }
                  className="mt-2.5 self-start text-[11px] font-semibold text-saffron hover:underline"
                >
                  {flipped ? "Show Sanskrit Front" : "Flip to Meaning & Practice"}
                </button>
              </div>
            );
          })}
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
        {quiz.map((q, qi) => {
          const picked = answers[q.question_id];
          const isCorrect = picked === q.correct_index;
          return (
            <div key={q.question_id} className="space-y-1.5 border-b border-gold/20 pb-3">
              <p className="text-sm font-semibold text-navy dark:text-ivory">
                {qi + 1}. {q.prompt}
              </p>
              {q.options.map((opt, oi) => (
                <label
                  key={oi}
                  className={`flex cursor-pointer items-center gap-2 rounded px-2 py-1 text-xs ${
                    quizChecked && oi === q.correct_index
                      ? "bg-sage/15 font-semibold text-sage dark:text-sage-soft"
                      : "text-navy/90 dark:text-ivory/90"
                  }`}
                >
                  <input
                    type="radio"
                    name={q.question_id}
                    checked={picked === oi}
                    onChange={() => {
                      setQuizChecked(false);
                      setAnswers((p) => ({ ...p, [q.question_id]: oi }));
                    }}
                    className="accent-saffron"
                  />
                  <span>{opt}</span>
                </label>
              ))}
              {quizChecked && (
                <p
                  className={`text-xs ${
                    isCorrect ? "text-sage dark:text-sage-soft" : "text-saffron"
                  }`}
                >
                  {isCorrect ? "Correct — " : "Review — "}
                  {q.explanation}
                </p>
              )}
            </div>
          );
        })}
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
