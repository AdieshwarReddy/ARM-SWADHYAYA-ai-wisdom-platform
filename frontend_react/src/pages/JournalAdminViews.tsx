import React, { useEffect, useState } from "react";
import { Activity, Download, Shield, Trash2 } from "lucide-react";
import { api } from "../api";
import { AdminTelemetry, UserSessionRecord } from "../types";

export const JournalAndPrivacyPage: React.FC<{
  session: UserSessionRecord | null;
  onSessionUpdate: (s: UserSessionRecord | null) => void;
}> = ({ session, onSessionUpdate }) => {
  const [category, setCategory] = useState("emotional_reflection");
  const [note, setNote] = useState("");
  const [statusMsg, setStatusMsg] = useState("");

  if (!session) {
    return <p className="text-sm text-navy/70 dark:text-ivory/70">Initializing private session...</p>;
  }

  const toggleConsent = async (granted: boolean) => {
    const updated = await api.setConsent(session.session_id, granted);
    onSessionUpdate(updated);
    setStatusMsg(granted ? "Opt-in SQLite storage enabled (7-day retention)." : "Reverted to ephemeral RAM-only mode.");
  };

  const handleSaveReflection = async () => {
    if (!note.trim()) return;
    const updated = await api.addReflection(session.session_id, {
      note: note.trim(),
      category,
      themes: [],
    });
    onSessionUpdate(updated);
    setNote("");
    setStatusMsg("Reflection recorded cleanly.");
  };

  const handleDelete = async () => {
    await api.deleteSession(session.session_id);
    localStorage.removeItem("adhi_tattva_sid");
    const fresh = await api.createSession(session.preferred_language);
    localStorage.setItem("adhi_tattva_sid", fresh.session_id);
    onSessionUpdate(fresh);
    setStatusMsg("Previous session permanently deleted.");
  };

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Shield className="h-5 w-5 text-sage" />
            <h2 className="text-lg font-bold text-navy dark:text-ivory">
              Journal, Saved Wisdom & Privacy Controls
            </h2>
          </div>
          <span className="rounded-full bg-sage/15 px-3 py-1 text-xs font-semibold text-sage dark:text-sage-soft">
            {session.storage_mode === "ephemeral" ? "Anonymous RAM Only" : "Consented Local SQLite"}
          </span>
        </div>

        <label className="mt-3 flex cursor-pointer items-center gap-2 text-xs text-navy dark:text-ivory">
          <input
            type="checkbox"
            checked={session.consent_granted}
            onChange={(e) => void toggleConsent(e.target.checked)}
            className="accent-saffron"
          />
          Enable optional persistent storage for bookmarks & reflections (never shared or used for training)
        </label>

        <div className="mt-3 flex flex-wrap gap-2">
          <a
            href={`/v1/session/${session.session_id}/export`}
            download="adhi_tattva_session_export.json"
            className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/40 px-3 py-1.5 text-xs font-medium text-navy dark:text-ivory"
          >
            <Download className="h-3.5 w-3.5 text-saffron" /> Export My Session JSON
          </a>
          <button
            type="button"
            onClick={() => void handleDelete()}
            className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-saffron/50 px-3 py-1.5 text-xs font-medium text-saffron hover:bg-saffron/10"
          >
            <Trash2 className="h-3.5 w-3.5" /> Delete Session Permanently
          </button>
        </div>

        {statusMsg && <p className="mt-2 text-xs font-medium text-sage dark:text-sage-soft">{statusMsg}</p>}
      </div>

      {/* Saved Items */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
          <h3 className="text-sm font-bold text-navy dark:text-ivory">
            Saved Stories ({session.saved_story_ids.length})
          </h3>
          <ul className="mt-2 space-y-1.5 text-xs">
            {session.saved_story_ids.map((id) => (
              <li key={id} className="flex items-center justify-between rounded bg-ivory p-2 dark:bg-navy">
                <span>{id}</span>
                <button
                  type="button"
                  onClick={async () =>
                    onSessionUpdate(await api.bookmark(session.session_id, "story", id, "remove"))
                  }
                  className="text-saffron hover:underline"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
          <h3 className="text-sm font-bold text-navy dark:text-ivory">
            Saved Verses ({session.saved_verse_ids.length})
          </h3>
          <ul className="mt-2 space-y-1.5 text-xs">
            {session.saved_verse_ids.map((id) => (
              <li key={id} className="flex items-center justify-between rounded bg-ivory p-2 dark:bg-navy">
                <span>{id}</span>
                <button
                  type="button"
                  onClick={async () =>
                    onSessionUpdate(await api.bookmark(session.session_id, "verse", id, "remove"))
                  }
                  className="text-saffron hover:underline"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Add Reflection */}
      <div className="rounded-2xl border border-gold/35 bg-ivory-card p-4 dark:bg-navy-card">
        <h3 className="text-sm font-bold text-navy dark:text-ivory">Personal Spiritual Journal</h3>
        <div className="mt-2 flex flex-wrap gap-2">
          <select
            aria-label="Reflection category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs text-navy dark:bg-navy dark:text-ivory"
          >
            <option value="emotional_reflection">Emotional Reflection</option>
            <option value="gratitude">Gratitude</option>
            <option value="daily_responsibilities">Daily Responsibilities</option>
            <option value="nishkama_karma">Nishkama Karma</option>
            <option value="attachments">Attachments</option>
            <option value="next_intentions">Next Intentions</option>
          </select>
        </div>
        <textarea
          rows={3}
          maxLength={2000}
          value={note}
          onChange={(e) => setNote(e.target.value)}
          placeholder="Write a personal reflection, lesson learned, or next intention..."
          className="mt-2 w-full rounded-xl border border-gold/35 bg-ivory p-3 text-xs text-navy dark:bg-navy dark:text-ivory"
        />
        <button
          type="button"
          onClick={() => void handleSaveReflection()}
          className="mt-2 min-h-[38px] rounded-xl bg-saffron px-4 py-1.5 text-xs font-semibold text-white hover:bg-saffron-deep"
        >
          Save Reflection
        </button>
        <div className="mt-4 space-y-2">
          {[...session.reflections].reverse().map((r) => (
            <div key={r.reflection_id} className="rounded-lg border border-gold/25 bg-ivory p-3 text-xs dark:bg-navy">
              <div className="font-semibold text-saffron">{r.category} • {r.created_at.slice(0, 10)}</div>
              <p className="mt-1 text-navy dark:text-ivory">{r.note}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const AdminTelemetryPage: React.FC = () => {
  const [telemetry, setTelemetry] = useState<AdminTelemetry | null>(null);

  useEffect(() => {
    void api.getAdminTelemetry().then(setTelemetry).catch(() => {});
  }, []);

  if (!telemetry) {
    return <p className="text-sm text-navy/70 dark:text-ivory/70">Loading live telemetry...</p>;
  }

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-gold/40 bg-ivory-card p-4 dark:bg-navy-card">
        <div className="flex items-center gap-2">
          <Activity className="h-5 w-5 text-gold" />
          <h2 className="text-lg font-bold text-navy dark:text-ivory">
            Privacy-Safe System Administration & Health
          </h2>
        </div>
        <p className="mt-1 text-xs text-sage dark:text-sage-soft">{telemetry.privacy_notice}</p>

        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-xl border border-gold/30 bg-ivory p-3 dark:bg-navy">
            <div className="text-xs text-navy/65 dark:text-ivory/65">Verified Corpus</div>
            <div className="text-lg font-bold text-navy dark:text-ivory">
              {telemetry.corpus.verses}V / {telemetry.corpus.stories}S
            </div>
          </div>
          <div className="rounded-xl border border-gold/30 bg-ivory p-3 dark:bg-navy">
            <div className="text-xs text-navy/65 dark:text-ivory/65">Knowledge Graph</div>
            <div className="text-lg font-bold text-navy dark:text-ivory">
              {telemetry.corpus.kg_nodes}N / {telemetry.corpus.kg_edges}E
            </div>
          </div>
          <div className="rounded-xl border border-gold/30 bg-ivory p-3 dark:bg-navy">
            <div className="text-xs text-navy/65 dark:text-ivory/65">Guidance Requests</div>
            <div className="text-lg font-bold text-navy dark:text-ivory">
              {telemetry.runtime.total_guidance_requests}
            </div>
          </div>
          <div className="rounded-xl border border-gold/30 bg-ivory p-3 dark:bg-navy">
            <div className="text-xs text-navy/65 dark:text-ivory/65">Actual Spend</div>
            <div className="text-lg font-bold text-sage dark:text-sage-soft">₹{telemetry.cost_inr}</div>
          </div>
        </div>

        <div className="mt-4 space-y-1 text-xs text-navy/80 dark:text-ivory/80">
          <div>Retrieval Strategy: <strong>{telemetry.runtime.retrieval_strategy}</strong></div>
          <div>Semantic Backend: <strong>{telemetry.runtime.semantic_backend}</strong></div>
          <div>Circuit Breaker: <strong>{telemetry.runtime.circuit_breaker_state}</strong></div>
          <div>
            Public Cache Hits / Misses: <strong>{telemetry.runtime.public_cache_hits}</strong> /{" "}
            <strong>{telemetry.runtime.public_cache_misses}</strong>
          </div>
          <div>
            Feedback (Helpful / Corrections): <strong>{telemetry.runtime.feedback_helpful}</strong> /{" "}
            <strong>{telemetry.runtime.feedback_corrections}</strong>
          </div>
          <div>
            Optional Native OCR / Whisper Installed: OpenCV={String(telemetry.capabilities.opencv)}, Tesseract={String(telemetry.capabilities.tesseract)}, Whisper={String(telemetry.capabilities.faster_whisper)}
          </div>
        </div>
      </div>
    </div>
  );
};
