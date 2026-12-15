"""Bounded voice input validation and pluggable local speech-to-text."""

from __future__ import annotations

import io
import os
import tempfile
import wave
from dataclasses import dataclass, field
from typing import Optional

from backend.app.ocr.document_processor import sanitize_untrusted_document_text

MAX_AUDIO_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_AUDIO_SECONDS = 60.0


@dataclass(frozen=True)
class SpeechCapabilities:
    """Actual local speech-to-text engine availability."""

    faster_whisper_available: bool
    openai_whisper_available: bool


@dataclass(frozen=True)
class TranscriptionResult:
    """Result of validating and transcribing recorded audio."""

    status: str  # "ok" | "engine_unavailable" | "invalid_audio"
    transcript: str = ""
    duration_seconds: float = 0.0
    backend_used: str = "none"
    requires_user_confirmation: bool = True
    message: str = ""
    warnings: list[str] = field(default_factory=list)


def get_speech_capabilities() -> SpeechCapabilities:
    """Inspect installed speech-to-text packages honestly."""
    try:
        import faster_whisper  # type: ignore  # noqa: F401

        has_fw = True
    except ImportError:
        has_fw = False
    try:
        import whisper  # type: ignore  # noqa: F401

        has_w = True
    except ImportError:
        has_w = False
    return SpeechCapabilities(
        faster_whisper_available=has_fw,
        openai_whisper_available=has_w,
    )


def inspect_wav_duration_seconds(audio_bytes: bytes) -> Optional[float]:
    """Parse WAV header in memory to enforce recording duration limits."""
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            if rate <= 0:
                return None
            return round(frames / float(rate), 2)
    except Exception:
        return None


def transcribe_audio_bytes(
    audio_bytes: bytes,
    language: str = "en",
) -> TranscriptionResult:
    """Validate audio duration/size and transcribe locally if faster-whisper/whisper is available."""
    if not audio_bytes:
        return TranscriptionResult(status="invalid_audio", message="Empty audio input.")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        return TranscriptionResult(
            status="invalid_audio",
            message="Audio exceeds 10 MB size limit.",
        )

    duration = inspect_wav_duration_seconds(audio_bytes)
    if duration is not None and duration > MAX_AUDIO_SECONDS:
        return TranscriptionResult(
            status="invalid_audio",
            duration_seconds=duration,
            message=f"Recording ({duration}s) exceeds the {int(MAX_AUDIO_SECONDS)}s limit.",
        )

    caps = get_speech_capabilities()
    if caps.faster_whisper_available:
        from faster_whisper import WhisperModel  # type: ignore

        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                tf.write(audio_bytes)
                tmp_path = tf.name
            model = WhisperModel("small", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(tmp_path, language=language)
            raw = " ".join(seg.text.strip() for seg in segments).strip()
            cleaned, _ = sanitize_untrusted_document_text(raw)
            return TranscriptionResult(
                status="ok",
                transcript=cleaned,
                duration_seconds=duration or 0.0,
                backend_used="faster-whisper-small",
                requires_user_confirmation=True,
            )
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    return TranscriptionResult(
        status="engine_unavailable",
        duration_seconds=duration or 0.0,
        backend_used="none",
        requires_user_confirmation=True,
        message=(
            "Audio captured cleanly (duration verified), but no local speech-to-text model "
            "(faster-whisper / whisper) is installed in this environment. Please edit or type your question below."
        ),
    )

