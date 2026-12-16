import React from "react";
import { FileWarning, RotateCw, Trash2, X } from "lucide-react";

export interface ImageScanState {
  filename: string;
  rawBase64: string;
  rawPreviewDataUrl: string;
  preprocessedPngBase64: string | null;
  otsuThreshold: number | null;
  rotateDegrees: 0 | 90 | 180 | 270;
  status: string;
  backendUsed: string;
  message: string;
  warnings: string[];
}

interface MultimodalReviewPanelProps {
  imageScan: ImageScanState | null;
  onRotateImage: () => void;
  onClearImage: () => void;
  notice: string;
  noticeIsError: boolean;
  onDismissNotice: () => void;
  recordingSeconds: number | null;
  onStopRecording: () => void;
  audioPreviewUrl: string | null;
  onDiscardAudio: () => void;
}

export const MultimodalReviewPanel: React.FC<MultimodalReviewPanelProps> = ({
  imageScan,
  onRotateImage,
  onClearImage,
  notice,
  noticeIsError,
  onDismissNotice,
  recordingSeconds,
  onStopRecording,
  audioPreviewUrl,
  onDiscardAudio,
}) => {
  if (!imageScan && !notice && recordingSeconds === null && !audioPreviewUrl) {
    return null;
  }

  return (
    <div className="mt-2.5 space-y-2">
      {recordingSeconds !== null && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-saffron bg-saffron/10 px-3 py-2 text-xs text-navy dark:text-ivory">
          <span className="font-semibold">
            Recording audio: 00:{String(recordingSeconds).padStart(2, "0")} / 01:00 (browser mic)
          </span>
          <button
            type="button"
            onClick={onStopRecording}
            className="rounded-lg bg-saffron px-3 py-1 font-semibold text-white hover:bg-saffron-deep"
          >
            Stop Recording
          </button>
        </div>
      )}

      {audioPreviewUrl && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-gold/35 bg-ivory/80 px-3 py-2 text-xs dark:bg-navy/70">
          <audio controls src={audioPreviewUrl} className="h-8 max-w-full" />
          <button
            type="button"
            onClick={onDiscardAudio}
            className="inline-flex items-center gap-1 rounded-lg border border-saffron/40 px-2.5 py-1 text-saffron hover:bg-saffron/10"
          >
            <Trash2 className="h-3.5 w-3.5" /> Discard Audio
          </button>
        </div>
      )}

      {notice && (
        <div
          className={`rounded-xl border px-3 py-2 text-xs ${
            noticeIsError
              ? "border-saffron/50 bg-saffron/10 text-navy dark:text-ivory"
              : "border-gold/35 bg-ivory-soft/80 text-navy dark:bg-navy-light dark:text-ivory"
          }`}
        >
          <div className="flex items-start justify-between gap-2">
            <span className="flex items-start gap-1.5 leading-relaxed">
              {noticeIsError && <FileWarning className="mt-0.5 h-3.5 w-3.5 shrink-0 text-saffron" />}
              <span>{notice}</span>
            </span>
            <button
              type="button"
              aria-label="Dismiss notice"
              onClick={onDismissNotice}
              className="shrink-0 text-navy/60 hover:text-navy dark:text-ivory/60 dark:hover:text-ivory"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      )}

      {imageScan && (
        <div className="rounded-xl border border-gold/40 bg-ivory/80 p-3 text-xs dark:bg-navy/70">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="font-semibold text-navy dark:text-gold">
              Photo Scan Review ({imageScan.filename} · {imageScan.rotateDegrees}°)
            </span>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={onRotateImage}
                className="inline-flex items-center gap-1 rounded-lg border border-gold/40 px-2.5 py-1 font-medium text-navy hover:bg-gold/15 dark:text-ivory"
              >
                <RotateCw className="h-3.5 w-3.5 text-saffron" /> Rotate 90°
              </button>
              <button
                type="button"
                onClick={onClearImage}
                className="inline-flex items-center gap-1 rounded-lg border border-saffron/40 px-2.5 py-1 text-saffron hover:bg-saffron/10"
              >
                <Trash2 className="h-3.5 w-3.5" /> Remove Image
              </button>
            </div>
          </div>

          <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
            <div>
              <div className="mb-1 text-[10px] uppercase text-navy/60 dark:text-ivory/60">
                Original Upload (In-Memory Only)
              </div>
              <img
                src={imageScan.rawPreviewDataUrl}
                alt="Uploaded handwritten page preview"
                className="max-h-36 rounded-lg border border-gold/30 object-contain"
              />
            </div>
            {imageScan.preprocessedPngBase64 && (
              <div>
                <div className="mb-1 text-[10px] uppercase text-navy/60 dark:text-ivory/60">
                  Otsu Binarized Scan (T={imageScan.otsuThreshold ?? "-"})
                </div>
                <img
                  src={`data:image/png;base64,${imageScan.preprocessedPngBase64}`}
                  alt="Otsu preprocessed scan preview"
                  className="max-h-36 rounded-lg border border-gold/30 object-contain"
                />
              </div>
            )}
          </div>

          {imageScan.warnings.length > 0 && (
            <p className="mt-2 text-[11px] text-saffron">{imageScan.warnings[0]}</p>
          )}
        </div>
      )}
    </div>
  );
};
