import React, { useEffect, useRef, useState } from "react";
import {
  ArrowUp,
  Camera,
  Mic,
  Paperclip,
  SlidersHorizontal,
} from "lucide-react";
import { api, fileToBase64 } from "../api";
import { UI_COPY } from "../i18n";
import { AdminTelemetry, ComposerSubmitPayload, Lang, ResponseMode } from "../types";
import { ImageScanState, MultimodalReviewPanel } from "./MultimodalReviewPanel";

interface QuestionComposerProps {
  lang: Lang;
  value: string;
  onChange: (next: string) => void;
  workFilter: string;
  onWorkFilterChange: (next: string) => void;
  mode: ResponseMode;
  onModeChange: (next: ResponseMode) => void;
  childrenSimple: boolean;
  onChildrenSimpleChange: (next: boolean) => void;
  dharmaDecision: boolean;
  onDharmaDecisionChange: (next: boolean) => void;
  onSubmit: (payload: ComposerSubmitPayload) => void;
  onStop?: () => void;
  loading?: boolean;
  capabilities?: AdminTelemetry["capabilities"] | null;
  autoFocusTrigger?: number;
  compactHint?: boolean;
}

export const QuestionComposer: React.FC<QuestionComposerProps> = ({
  lang,
  value,
  onChange,
  workFilter,
  onWorkFilterChange,
  mode,
  onModeChange,
  childrenSimple,
  onChildrenSimpleChange,
  dharmaDecision,
  onDharmaDecisionChange,
  onSubmit,
  onStop,
  loading = false,
  capabilities = null,
  autoFocusTrigger = 0,
  compactHint = false,
}) => {
  const t = UI_COPY[lang];
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const attachInputRef = useRef<HTMLInputElement | null>(null);
  const cameraInputRef = useRef<HTMLInputElement | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const timerRef = useRef<number | null>(null);

  const [showAdvanced, setShowAdvanced] = useState(false);
  const [uploadNotice, setUploadNotice] = useState("");
  const [uploadIsError, setUploadIsError] = useState(false);
  const [imageScan, setImageScan] = useState<ImageScanState | null>(null);
  const [listeningMic, setListeningMic] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState<number | null>(null);
  const [audioPreviewUrl, setAudioPreviewUrl] = useState<string | null>(null);
  const [extractingFile, setExtractingFile] = useState(false);

  const serverOcrAvailable = Boolean(capabilities?.tesseract || capabilities?.trocr_cached);
  const serverWhisperAvailable = Boolean(capabilities?.faster_whisper || capabilities?.openai_whisper);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 180)}px`;
  }, [value]);

  useEffect(() => {
    if (autoFocusTrigger > 0) {
      textareaRef.current?.focus();
    }
  }, [autoFocusTrigger]);

  useEffect(() => {
    return () => {
      if (timerRef.current) window.clearInterval(timerRef.current);
      if (audioPreviewUrl) URL.revokeObjectURL(audioPreviewUrl);
    };
  }, [audioPreviewUrl]);

  const clearImageMemory = () => {
    setImageScan(null);
  };

  const handleSubmit = () => {
    const q = value.trim();
    if (!q || loading) return;
    clearImageMemory();
    setUploadNotice("");
    onSubmit({
      query: q,
      workFilter,
      mode,
      childrenSimple,
      dharmaDecision,
    });
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const runOcrScan = async (
    filename: string,
    rawBase64: string,
    rawPreviewDataUrl: string,
    rotateDegrees: 0 | 90 | 180 | 270
  ) => {
    const ocr = await api.scanImageOcr(rawBase64, lang, rotateDegrees);
    setImageScan({
      filename,
      rawBase64,
      rawPreviewDataUrl,
      preprocessedPngBase64: ocr.preprocessed_png_base64 || null,
      otsuThreshold: ocr.otsu_threshold ?? null,
      rotateDegrees,
      status: ocr.status,
      backendUsed: ocr.backend_used,
      message: ocr.message,
      warnings: ocr.warnings || [],
    });
    if (ocr.extracted_text) {
      onChange(ocr.extracted_text);
    }
    const okStatus = ocr.status === "ok";
    setUploadIsError(!okStatus);
    setUploadNotice(
      okStatus
        ? `Text extracted via ${ocr.backend_used} — review and edit above before confirming.`
        : `${ocr.message || "Native OCR engine unavailable on host."} Edit or type your question above before sending.`
    );
  };

  const processFile = async (file: File) => {
    setExtractingFile(true);
    setUploadNotice("");
    setUploadIsError(false);
    setImageScan(null);
    try {
      const b64 = await fileToBase64(file);
      const ext = file.name.toLowerCase();
      if (
        ext.endsWith(".png") ||
        ext.endsWith(".jpg") ||
        ext.endsWith(".jpeg") ||
        ext.endsWith(".webp")
      ) {
        const mime = file.type || "image/png";
        await runOcrScan(file.name, b64, `data:${mime};base64,${b64}`, 0);
      } else {
        const doc = await api.uploadDocument(file.name, b64);
        if (!doc.ok) {
          setUploadIsError(true);
          setUploadNotice(
            `File rejected (${doc.error_code || "unsupported_file"}). Valid .txt, .docx, .pdf, or PNG/JPG/WEBP images are supported (max 5 MB).`
          );
        } else {
          if (doc.extracted_text) onChange(doc.extracted_text);
          setUploadNotice(
            doc.injection_stripped
              ? `${file.name} extracted & unsafe lines stripped (${doc.char_count ?? doc.extracted_text.length} chars) — review before sending.`
              : doc.warnings[0] ||
                  `${file.name} extracted (${doc.extracted_text.length} chars) — review and edit before sending.`
          );
        }
      }
    } catch (err) {
      setUploadIsError(true);
      setUploadNotice(err instanceof Error ? err.message : "Upload processing failed.");
    } finally {
      setExtractingFile(false);
    }
  };

  const handleRotateScan = () => {
    if (!imageScan) return;
    const nextRot = ((imageScan.rotateDegrees + 90) % 360) as 0 | 90 | 180 | 270;
    void runOcrScan(
      imageScan.filename,
      imageScan.rawBase64,
      imageScan.rawPreviewDataUrl,
      nextRot
    );
  };

  const handleFileChange = (ev: React.ChangeEvent<HTMLInputElement>) => {
    const file = ev.target.files?.[0];
    if (file) {
      void processFile(file);
    }
    ev.target.value = "";
  };

  const stopRecording = () => {
    if (timerRef.current) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    setRecordingSeconds(null);
  };

  const handleVoiceInput = async () => {
    if (recordingSeconds !== null) {
      stopRecording();
      return;
    }

    // 1. Try Browser SpeechRecognition for live dictation if supported.
    const win = window as unknown as {
      SpeechRecognition?: new () => {
        lang: string;
        interimResults: boolean;
        onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        onend: () => void;
        start: () => void;
      };
      webkitSpeechRecognition?: new () => {
        lang: string;
        interimResults: boolean;
        onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        onend: () => void;
        start: () => void;
      };
    };
    const Rec = win.SpeechRecognition || win.webkitSpeechRecognition;
    if (Rec) {
      const recognition = new Rec();
      recognition.lang = lang === "te" ? "te-IN" : lang === "hi" ? "hi-IN" : "en-IN";
      recognition.interimResults = false;
      setListeningMic(true);
      setUploadIsError(false);
      setUploadNotice(
        `Browser voice dictation active (${recognition.lang}) — speak clearly, then confirm text above.`
      );
      recognition.onresult = (event) => {
        const transcript = event.results?.[0]?.[0]?.transcript || "";
        if (transcript) {
          onChange(value ? `${value.trim()} ${transcript}` : transcript);
        }
      };
      recognition.onerror = () => {
        setListeningMic(false);
        setUploadIsError(true);
        setUploadNotice("Microphone permission denied or speech capture unavailable.");
      };
      recognition.onend = () => setListeningMic(false);
      recognition.start();
      return;
    }

    // 2. Fallback to MediaRecorder capture + /v1/multimodal/voice validation
    if (typeof navigator !== "undefined" && navigator.mediaDevices?.getUserMedia && typeof MediaRecorder !== "undefined") {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const recorder = new MediaRecorder(stream);
        const chunks: BlobPart[] = [];
        mediaRecorderRef.current = recorder;

        recorder.ondataavailable = (e) => {
          if (e.data.size > 0) chunks.push(e.data);
        };
        recorder.onstop = async () => {
          stream.getTracks().forEach((track) => track.stop());
          const blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
          if (audioPreviewUrl) URL.revokeObjectURL(audioPreviewUrl);
          setAudioPreviewUrl(URL.createObjectURL(blob));
          try {
            const b64 = await fileToBase64(new File([blob], "recording.webm", { type: blob.type }));
            const res = await api.transcribeVoice(b64, lang);
            if (res.transcript) {
              onChange(value ? `${value.trim()} ${res.transcript}` : res.transcript);
            }
            setUploadIsError(res.status !== "ok");
            setUploadNotice(res.message || `Speech backend: ${res.backend_used}`);
          } catch (err) {
            setUploadIsError(true);
            setUploadNotice(err instanceof Error ? err.message : "Voice upload check failed.");
          }
        };

        recorder.start();
        setRecordingSeconds(0);
        setUploadIsError(false);
        setUploadNotice("Recording started (browser audio capture) — click Stop when finished.");
        timerRef.current = window.setInterval(() => {
          setRecordingSeconds((sec) => {
            if (sec === null) return null;
            if (sec >= 59) {
              stopRecording();
              return null;
            }
            return sec + 1;
          });
        }, 1000);
        return;
      } catch {
        setUploadIsError(true);
        setUploadNotice("Microphone permission denied or unavailable on this device.");
        return;
      }
    }

    setUploadIsError(true);
    setUploadNotice(
      `Browser dictation & mic recording are unavailable here${
        serverWhisperAvailable ? "." : " (server Whisper ASR also offline)."
      } Please type your question or attach a .txt/.docx/.pdf file.`
    );
  };

  return (
    <div className="rounded-2xl border border-gold/40 bg-ivory-card p-3.5 shadow-sm transition focus-within:border-gold dark:border-gold/30 dark:bg-navy-card sm:p-4">
      <textarea
        ref={textareaRef}
        rows={2}
        maxLength={2000}
        enterKeyHint="send"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={t.askPromptPlaceholder}
        aria-label={t.askPromptPlaceholder}
        className="max-h-44 min-h-[56px] w-full resize-none bg-transparent text-sm leading-relaxed text-navy placeholder:text-navy/55 focus:outline-none dark:text-ivory dark:placeholder:text-ivory/55 sm:text-base"
      />

      {showAdvanced && (
        <div className="mt-2.5 flex flex-wrap items-center gap-2 rounded-xl border border-gold/30 bg-ivory/80 p-2.5 text-xs dark:bg-navy/70">
          <select
            aria-label="Collection filter"
            value={workFilter}
            onChange={(e) => onWorkFilterChange(e.target.value)}
            className="rounded-lg border border-gold/40 bg-ivory-card px-2.5 py-1.5 font-medium text-navy dark:bg-navy-light dark:text-ivory"
          >
            <option value="all">All Verified Sources</option>
            <option value="Bhagavad Gita">Bhagavad Gita</option>
            <option value="Valmiki Ramayana">Valmiki Ramayana</option>
            <option value="Mahabharata">Mahabharata</option>
            <option value="Pancha Mahakavyas">Pancha Mahakavyas</option>
          </select>

          <select
            aria-label="Response mode"
            value={mode}
            onChange={(e) => onModeChange(e.target.value as ResponseMode)}
            className="rounded-lg border border-gold/40 bg-ivory-card px-2.5 py-1.5 font-medium text-navy dark:bg-navy-light dark:text-ivory"
          >
            <option value="detailed">Detailed Guidance</option>
            <option value="concise">Concise</option>
            <option value="story_only">Simple / Story Only</option>
            <option value="research">Research & Citations</option>
          </select>

          <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-gold/35 px-2.5 py-1.5 font-medium text-navy dark:text-ivory">
            <input
              type="checkbox"
              checked={childrenSimple}
              onChange={(e) => onChildrenSimpleChange(e.target.checked)}
              className="accent-saffron"
            />
            Children&apos;s View
          </label>

          <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-gold/35 px-2.5 py-1.5 font-medium text-navy dark:text-ivory">
            <input
              type="checkbox"
              checked={dharmaDecision}
              onChange={(e) => onDharmaDecisionChange(e.target.checked)}
              className="accent-sage"
            />
            Dharma Decision
          </label>
        </div>
      )}

      <MultimodalReviewPanel
        imageScan={imageScan}
        onRotateImage={handleRotateScan}
        onClearImage={clearImageMemory}
        notice={uploadNotice}
        noticeIsError={uploadIsError}
        onDismissNotice={() => setUploadNotice("")}
        recordingSeconds={recordingSeconds}
        onStopRecording={stopRecording}
        audioPreviewUrl={audioPreviewUrl}
        onDiscardAudio={() => {
          if (audioPreviewUrl) URL.revokeObjectURL(audioPreviewUrl);
          setAudioPreviewUrl(null);
        }}
      />

      {/* Hidden inputs for documents and camera */}
      <input
        ref={attachInputRef}
        type="file"
        accept=".txt,.docx,.pdf,.png,.jpg,.jpeg,.webp"
        onChange={handleFileChange}
        className="hidden"
      />
      <input
        ref={cameraInputRef}
        type="file"
        accept="image/png,image/jpeg,image/webp"
        capture="environment"
        onChange={handleFileChange}
        className="hidden"
      />

      {/* Bottom Controls Row */}
      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-gold/20 pt-2.5">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            disabled={extractingFile}
            onClick={() => attachInputRef.current?.click()}
            title={t.attachFile}
            aria-label={t.attachFile}
            className="inline-flex h-9 w-9 items-center justify-center rounded-xl text-navy/75 transition hover:bg-gold/15 hover:text-navy disabled:opacity-50 dark:text-ivory/80 dark:hover:text-ivory"
          >
            <Paperclip className="h-4 w-4" />
          </button>

          <button
            type="button"
            disabled={extractingFile}
            onClick={() => cameraInputRef.current?.click()}
            title={
              serverOcrAvailable
                ? t.capturePhoto
                : `${t.capturePhoto} (Preprocess & Rotate ready · native OCR engine offline on host)`
            }
            aria-label={t.capturePhoto}
            className="inline-flex h-9 items-center gap-1 rounded-xl px-2 text-navy/75 transition hover:bg-gold/15 hover:text-navy disabled:opacity-50 dark:text-ivory/80 dark:hover:text-ivory"
          >
            <Camera className="h-4 w-4" />
            {!serverOcrAvailable && (
              <span className="hidden rounded bg-gold/20 px-1.5 py-0.5 text-[10px] font-medium text-navy/80 dark:text-gold sm:inline">
                OCR offline
              </span>
            )}
          </button>

          <button
            type="button"
            onClick={() => setShowAdvanced((s) => !s)}
            title={t.advancedSettings}
            aria-label={t.advancedSettings}
            aria-expanded={showAdvanced}
            className={`inline-flex h-9 items-center gap-1.5 rounded-xl px-2.5 text-xs font-medium transition ${
              showAdvanced
                ? "bg-gold/25 text-navy dark:text-gold"
                : "text-navy/75 hover:bg-gold/15 hover:text-navy dark:text-ivory/80 dark:hover:text-ivory"
            }`}
          >
            <SlidersHorizontal className="h-4 w-4" />
            <span className="hidden sm:inline">{t.advancedSettings}</span>
          </button>

          {!compactHint && (
            <span className="hidden text-[11px] text-navy/50 dark:text-ivory/50 lg:inline">
              {t.submitHint}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => void handleVoiceInput()}
            title={t.voiceInputBtn}
            aria-label={t.voiceInputBtn}
            className={`inline-flex h-9 items-center gap-1 rounded-xl px-2.5 text-xs font-medium transition ${
              listeningMic || recordingSeconds !== null
                ? "bg-saffron text-white"
                : "text-navy/75 hover:bg-gold/15 hover:text-navy dark:text-ivory/80 dark:hover:text-ivory"
            }`}
          >
            <Mic className="h-4 w-4" />
            {(listeningMic || recordingSeconds !== null) && <span>Active</span>}
          </button>

          <button
            type="button"
            disabled={!loading && !value.trim()}
            onClick={() => (loading ? onStop?.() : handleSubmit())}
            title={loading ? "Stop generation" : "Send question"}
            aria-label={loading ? "Stop generation" : "Send question"}
            className={`inline-flex h-9 w-9 items-center justify-center rounded-full shadow-sm transition disabled:cursor-not-allowed disabled:opacity-45 ${
              loading
                ? "bg-saffron text-white hover:bg-saffron-deep"
                : "bg-gold text-navy hover:bg-saffron hover:text-white"
            }`}
          >
            {loading ? (
              <span className="h-3 w-3 rounded-[2px] bg-white" />
            ) : (
              <ArrowUp className="h-4 w-4 stroke-[2.5]" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
};
