import React, { useState } from "react";
import { Bookmark, BookmarkCheck, Check, Share2, Volume2, ExternalLink } from "lucide-react";
import { BRAND } from "../config/branding";
import { loc } from "../i18n";
import { Lang, VerseRecord } from "../types";

interface VerseCardProps {
  verse: VerseRecord;
  lang: Lang;
  saved?: boolean;
  onToggleSave?: (verseId: string) => void;
  onListen?: (text: string) => void;
  compact?: boolean;
}

export const VerseCard: React.FC<VerseCardProps> = ({
  verse,
  lang,
  saved = false,
  onToggleSave,
  onListen,
  compact = false,
}) => {
  const [copied, setCopied] = useState(false);
  const meaning = loc(verse.meanings, lang);
  const context = loc(verse.philosophical_context, lang);
  const application = loc(verse.practical_application, lang);

  const handleShareVerse = async () => {
    const shareText = `${BRAND.name} — ${verse.canonical_ref}\n\n${verse.sanskrit_devanagari}\n${verse.transliteration_iast}\n\nMeaning: ${meaning}\nLicense: ${verse.license}`;
    if (navigator.share) {
      await navigator.share({ title: `${BRAND.name} — ${verse.canonical_ref}`, text: shareText }).catch(() => {});
      return;
    }
    await navigator.clipboard?.writeText(shareText).catch(() => {});
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div className="rounded-xl border border-gold/40 bg-ivory-soft/60 p-4 transition-colors dark:border-gold/30 dark:bg-navy-light">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="rounded-full border border-gold/50 bg-ivory-card px-2.5 py-0.5 text-xs font-semibold text-navy dark:bg-navy dark:text-gold">
            {verse.canonical_ref}
          </span>
          <span className="rounded-full bg-sage/15 px-2.5 py-0.5 text-xs font-medium text-sage dark:text-sage-soft">
            {verse.work}
          </span>
          {verse.work_category === "classical_mahakavya" && (
            <span className="rounded-full bg-saffron/15 px-2.5 py-0.5 text-xs font-medium text-saffron-deep dark:text-saffron">
              Mahakavya
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {onListen && (
            <button
              type="button"
              onClick={() => onListen(meaning)}
              className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
            >
              <Volume2 className="h-3.5 w-3.5 text-saffron" />
              Listen
            </button>
          )}
          <button
            type="button"
            onClick={() => void handleShareVerse()}
            className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
          >
            {copied ? <Check className="h-3.5 w-3.5 text-sage" /> : <Share2 className="h-3.5 w-3.5 text-gold" />}
            {copied ? "Copied" : "Share"}
          </button>
          {onToggleSave && (
            <button
              type="button"
              onClick={() => onToggleSave(verse.verse_id)}
              className="inline-flex min-h-[36px] items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 text-xs font-medium text-navy hover:bg-gold/15 dark:text-ivory"
            >
              {saved ? (
                <BookmarkCheck className="h-3.5 w-3.5 text-sage dark:text-sage-soft" />
              ) : (
                <Bookmark className="h-3.5 w-3.5 text-gold" />
              )}
              {saved ? "Saved" : "Save"}
            </button>
          )}
        </div>
      </div>

      <p className="whitespace-pre-line break-words text-lg font-semibold leading-relaxed text-navy dark:text-ivory">
        {verse.sanskrit_devanagari}
      </p>
      <p className="mt-1 whitespace-pre-line break-words text-sm italic text-navy/70 dark:text-ivory/75">
        {verse.transliteration_iast}
      </p>

      <div className="mt-3 border-t border-gold/25 pt-2.5 text-sm leading-relaxed text-navy dark:text-ivory/90">
        <p>{meaning}</p>
        {!compact && (
          <>
            {verse.translations?.en_public_domain && (
              <p className="mt-1.5 text-xs text-navy/70 dark:text-ivory/70">
                <strong>Literal translation:</strong> {verse.translations.en_public_domain}
              </p>
            )}
            {context && (
              <p className="mt-1.5 text-xs text-navy/75 dark:text-ivory/75">
                <strong>Context:</strong> {context}
              </p>
            )}
            {application && (
              <p className="mt-1 text-xs text-sage dark:text-sage-soft">
                <strong>Practical wisdom:</strong> {application}
              </p>
            )}
          </>
        )}
      </div>

      {verse.source_url && (
        <div className="mt-2 flex items-center justify-between text-[11px] text-navy/60 dark:text-ivory/60">
          <span>{verse.license}</span>
          <a
            href={verse.source_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 hover:text-saffron"
          >
            Source <ExternalLink className="h-3 w-3" />
          </a>
        </div>
      )}
    </div>
  );
};
