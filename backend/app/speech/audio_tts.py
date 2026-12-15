"""Client-side Web Speech API audio narration component and local OS voice inspection."""

from __future__ import annotations

import html
import json
from typing import Any

LANG_LOCALE_MAP = {
    "en": "en-IN",
    "te": "te-IN",
    "hi": "hi-IN",
}


def inspect_local_pyttsx3_voices() -> list[dict[str, Any]]:
    """Inspect OS voices available via pyttsx3 without synthesizing files."""
    try:
        import pyttsx3

        engine = pyttsx3.init()
        voices = engine.getProperty("voices") or []
        result = [
            {
                "id": getattr(v, "id", ""),
                "name": getattr(v, "name", ""),
                "languages": [str(x) for x in (getattr(v, "languages", []) or [])],
            }
            for v in voices
        ]
        engine.stop()
        return result
    except Exception:
        return []


def build_web_speech_player_html(
    story_text: str,
    meaning_text: str,
    language: str = "en",
    dark_mode: bool = False,
) -> str:
    """Build accessible client-side Web Speech API player (zero server cost/latency)."""
    locale = LANG_LOCALE_MAP.get(language, "en-IN")
    lang_prefix = language if language in ("en", "te", "hi") else "en"

    bg = "#12233F" if dark_mode else "#F3ECDD"
    fg = "#F5F1E6" if dark_mode else "#10203B"
    border = "#D9AE52" if dark_mode else "#B5862A"
    btn_bg = "#1E3A66" if dark_mode else "#0F1E36"

    story_json = json.dumps(story_text or "")
    meaning_json = json.dumps(meaning_text or "")
    locale_json = json.dumps(locale)
    prefix_json = json.dumps(lang_prefix)

    return f"""
    <div style="background:{bg};color:{fg};border:1px solid {border};border-radius:12px;padding:12px 14px;font-family:system-ui,sans-serif;">
      <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px;">
        <strong style="margin-right:6px;">Audio Listen ({html.escape(locale)}):</strong>
        <select id="segmentSelect" aria-label="Narration segment" style="min-height:38px;border-radius:8px;padding:4px 8px;">
          <option value="story">Story Narration</option>
          <option value="meaning">Shloka Meaning</option>
        </select>
        <select id="rateSelect" aria-label="Playback speed" style="min-height:38px;border-radius:8px;padding:4px 8px;">
          <option value="0.8">0.8x</option>
          <option value="1.0" selected>1.0x</option>
          <option value="1.2">1.2x</option>
          <option value="1.4">1.4x</option>
        </select>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <button onclick="adhiPlay()" style="min-height:42px;padding:6px 14px;border-radius:8px;border:none;background:{btn_bg};color:#FAF6EE;cursor:pointer;">Play</button>
        <button onclick="adhiPause()" style="min-height:42px;padding:6px 14px;border-radius:8px;border:1px solid {border};background:transparent;color:{fg};cursor:pointer;">Pause / Resume</button>
        <button onclick="adhiStop()" style="min-height:42px;padding:6px 14px;border-radius:8px;border:1px solid {border};background:transparent;color:{fg};cursor:pointer;">Stop</button>
        <button onclick="adhiReplay()" style="min-height:42px;padding:6px 14px;border-radius:8px;border:1px solid {border};background:transparent;color:{fg};cursor:pointer;">Replay</button>
      </div>
      <div id="voiceStatus" style="margin-top:8px;font-size:13px;opacity:0.88;">Checking device voices...</div>
    </div>
    <script>
      const STORY_TEXT = {story_json};
      const MEANING_TEXT = {meaning_json};
      const TARGET_LOCALE = {locale_json};
      const LANG_PREFIX = {prefix_json};

      function updateVoiceStatus() {{
        const statusEl = document.getElementById("voiceStatus");
        if (!("speechSynthesis" in window)) {{
          statusEl.textContent = "Web Speech API is not supported in this browser.";
          return null;
        }}
        const voices = window.speechSynthesis.getVoices() || [];
        const match = voices.find(v => (v.lang || "").toLowerCase().startsWith(LANG_PREFIX));
        if (voices.length === 0) {{
          statusEl.textContent = "Browser speech voices initializing or unavailable on this device.";
        }} else if (match) {{
          statusEl.textContent = "Device voice detected: " + match.name + " (" + match.lang + ").";
        }} else {{
          statusEl.textContent = "No native '" + LANG_PREFIX + "' voice installed on this device; browser default voice will be used if supported.";
        }}
        return match || null;
      }}

      if ("speechSynthesis" in window) {{
        window.speechSynthesis.onvoiceschanged = updateVoiceStatus;
        setTimeout(updateVoiceStatus, 150);
      }} else {{
        updateVoiceStatus();
      }}

      function adhiPlay() {{
        if (!("speechSynthesis" in window)) return;
        window.speechSynthesis.cancel();
        const seg = document.getElementById("segmentSelect").value;
        const rate = parseFloat(document.getElementById("rateSelect").value || "1.0");
        const txt = seg === "meaning" ? MEANING_TEXT : STORY_TEXT;
        const utter = new SpeechSynthesisUtterance(txt);
        utter.lang = TARGET_LOCALE;
        utter.rate = rate;
        const voice = updateVoiceStatus();
        if (voice) utter.voice = voice;
        window.speechSynthesis.speak(utter);
      }}
      function adhiPause() {{
        if (!("speechSynthesis" in window)) return;
        if (window.speechSynthesis.paused) window.speechSynthesis.resume();
        else window.speechSynthesis.pause();
      }}
      function adhiStop() {{
        if ("speechSynthesis" in window) window.speechSynthesis.cancel();
      }}
      function adhiReplay() {{
        adhiStop();
        adhiPlay();
      }}
    </script>
    """

