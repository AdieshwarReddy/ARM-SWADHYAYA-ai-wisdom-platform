# ADHI TATTVA — Phase 6 Technical Learning & Interview Guide

## 1. What We Built in Phase 6

1. **Client-Side Audio Narration (`backend/app/speech/audio_tts.py`):** Renders an accessible Web Speech API player inside Streamlit (`en-IN`, `te-IN`, `hi-IN`) with Play, Pause/Resume, Stop, Replay, adjustable speed (`0.8x`–`1.4x`), segment switching (Story vs Shloka Meaning), and browser device-voice detection.
2. **Voice Input Validation (`backend/app/speech/voice_input.py`):** Captures microphone audio via `st.audio_input`, validates WAV header duration (`<= 60s`) and size (`<= 10 MB`), integrates `faster-whisper` when installed, and deletes temporary files immediately.
3. **In-Memory Image Preprocessing & OCR Scanner (`backend/app/ocr/image_preprocessor.py`, `handwriting_ocr.py`, `ocr_metrics.py`):**
   - Applies EXIF orientation correction, aspect-safe resizing, grayscale contrast, median denoising, and Otsu binarization (`opencv` if installed, `pillow_numpy` fallback).
   - Inspects Tesseract / cached TrOCR availability honestly—never fabricating OCR text and always requiring user review/confirmation before submitting to `Ask Tattva`.
   - Provides exact Levenshtein CER & WER calculators (`compute_cer`, `compute_wer`) for English, Telugu, and Hindi.
4. **Untrusted Document Extractor (`backend/app/ocr/document_processor.py`):** Validates extensions, 5 MB file limit, magic bytes (`%PDF`, `PK`), DOCX zip-bomb limits (`<= 20 MB` uncompressed), and strips embedded HTML/script/prompt-injection directives.

## 2. Interview Talking Points

- **Why prefer client-side Web Speech API for initial audio narration?** Zero server compute, zero audio bandwidth cost, instant start, and graceful device-voice detection—fitting our ₹0 target while reserving server TTS for future verified Sanskrit recordings.
- **How do you handle untrusted DOCX/PDF uploads securely?** Enforce extension allowlists, byte caps, magic-byte validation, uncompressed-size bounds against zip bombs, in-memory processing with zero disk retention, and prompt-injection stripping before RAG context construction.

