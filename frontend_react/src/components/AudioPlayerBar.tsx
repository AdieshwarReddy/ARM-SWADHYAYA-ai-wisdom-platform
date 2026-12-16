import React, { useEffect, useState } from "react";
import { Pause, Play, RotateCcw, Square, Volume2 } from "lucide-react";
import { Lang } from "../types";

interface AudioPlayerBarProps {
  lang: Lang;
  fullText: string;
  storyText: string;
  meaningText: string;
}

const LOCALE_MAP: Record<Lang, string> = {
  en: "en-IN",
  te: "te-IN",
  hi: "hi-IN",
};

export const AudioPlayerBar: React.FC<AudioPlayerBarProps> = ({
  lang,
  fullText,
  storyText,
  meaningText,
}) => {
  const [segment, setSegment] = useState<"full" | "story" | "meaning">("full");
  const [rate, setRate] = useState<number>(1.0);
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [selectedVoiceUri, setSelectedVoiceUri] = useState<string>("");
  const [state, setState] = useState<"idle" | "playing" | "paused">("idle");

  const speechSupported = typeof window !== "undefined" && "speechSynthesis" in window;

  useEffect(() => {
    if (!speechSupported) return;
    const refreshVoices = () => {
      const all = window.speechSynthesis.getVoices() || [];
      setVoices(all);
      const matching = all.filter((v) => v.lang.toLowerCase().startsWith(lang));
      if (matching.length > 0) {
        setSelectedVoiceUri(matching[0].voiceURI);
      } else {
        setSelectedVoiceUri("");
      }
    };
    refreshVoices();
    window.speechSynthesis.onvoiceschanged = refreshVoices;
    return () => {
      if (window.speechSynthesis.onvoiceschanged === refreshVoices) {
        window.speechSynthesis.onvoiceschanged = null;
      }
    };
  }, [lang, speechSupported]);

  const langVoices = voices.filter((v) => v.lang.toLowerCase().startsWith(lang));
  const voiceList = langVoices.length > 0 ? langVoices : voices.slice(0, 8);

  const playSelected = () => {
    if (!speechSupported) return;
    window.speechSynthesis.cancel();
    const text =
      segment === "story" ? storyText : segment === "meaning" ? meaningText : fullText;
    if (!text.trim()) return;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = LOCALE_MAP[lang];
    utter.rate = rate;
    const chosen = voices.find((v) => v.voiceURI === selectedVoiceUri);
    if (chosen) utter.voice = chosen;
    utter.onend = () => setState("idle");
    utter.onerror = () => setState("idle");
    window.speechSynthesis.speak(utter);
    setState("playing");
  };

  const togglePauseResume = () => {
    if (!speechSupported) return;
    if (state === "playing") {
      window.speechSynthesis.pause();
      setState("paused");
    } else if (state === "paused") {
      window.speechSynthesis.resume();
      setState("playing");
    } else {
      playSelected();
    }
  };

  const stopAudio = () => {
    if (!speechSupported) return;
    window.speechSynthesis.cancel();
    setState("idle");
  };

  return (
    <div className="rounded-xl border border-gold/30 bg-ivory/80 p-3 text-xs dark:bg-navy/70">
      <div className="flex flex-wrap items-center gap-2">
        <span className="inline-flex items-center gap-1.5 font-semibold text-navy dark:text-gold">
          <Volume2 className="h-4 w-4 text-saffron" />
          Audio Narration
        </span>

        <select
          aria-label="Narration segment"
          value={segment}
          onChange={(e) => setSegment(e.target.value as "full" | "story" | "meaning")}
          className="rounded-lg border border-gold/35 bg-ivory-card px-2 py-1 text-navy dark:bg-navy-light dark:text-ivory"
        >
          <option value="full">Full Answer</option>
          <option value="story">Story Only</option>
          <option value="meaning">Shloka Meaning</option>
        </select>

        <select
          aria-label="Playback speed"
          value={String(rate)}
          onChange={(e) => setRate(parseFloat(e.target.value))}
          className="rounded-lg border border-gold/35 bg-ivory-card px-2 py-1 text-navy dark:bg-navy-light dark:text-ivory"
        >
          <option value="0.8">0.8x</option>
          <option value="1">1.0x</option>
          <option value="1.2">1.2x</option>
          <option value="1.4">1.4x</option>
        </select>

        {voiceList.length > 0 && (
          <select
            aria-label="Device voice"
            value={selectedVoiceUri}
            onChange={(e) => setSelectedVoiceUri(e.target.value)}
            className="max-w-[180px] truncate rounded-lg border border-gold/35 bg-ivory-card px-2 py-1 text-navy dark:bg-navy-light dark:text-ivory"
          >
            {voiceList.map((v) => (
              <option key={v.voiceURI} value={v.voiceURI}>
                {v.name} ({v.lang})
              </option>
            ))}
          </select>
        )}

        <div className="ml-auto flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            disabled={!speechSupported}
            onClick={playSelected}
            className="inline-flex items-center gap-1 rounded-lg bg-gold px-2.5 py-1 font-semibold text-navy hover:bg-saffron hover:text-white disabled:opacity-45"
          >
            <Play className="h-3 w-3" /> Play
          </button>
          <button
            type="button"
            disabled={!speechSupported || state === "idle"}
            onClick={togglePauseResume}
            className="inline-flex items-center gap-1 rounded-lg border border-gold/35 px-2.5 py-1 text-navy hover:bg-gold/15 disabled:opacity-45 dark:text-ivory"
          >
            <Pause className="h-3 w-3" /> {state === "paused" ? "Resume" : "Pause"}
          </button>
          <button
            type="button"
            disabled={!speechSupported || state === "idle"}
            onClick={stopAudio}
            className="inline-flex items-center gap-1 rounded-lg border border-gold/35 px-2.5 py-1 text-navy hover:bg-gold/15 disabled:opacity-45 dark:text-ivory"
          >
            <Square className="h-3 w-3" /> Stop
          </button>
          <button
            type="button"
            disabled={!speechSupported}
            onClick={playSelected}
            className="inline-flex items-center gap-1 rounded-lg border border-gold/35 px-2 py-1 text-navy hover:bg-gold/15 disabled:opacity-45 dark:text-ivory"
          >
            <RotateCcw className="h-3 w-3" /> Replay
          </button>
        </div>
      </div>

      <p className="mt-1.5 text-[11px] text-navy/65 dark:text-ivory/65">
        {!speechSupported
          ? "Web Speech synthesis unavailable in this browser — full text remains readable above."
          : langVoices.length > 0
            ? `Device ${lang.toUpperCase()} voice ready (client-side only; zero audio stored).`
            : `No native '${lang}' voice detected on device; using fallback voice (text always available above).`}
      </p>
    </div>
  );
};
