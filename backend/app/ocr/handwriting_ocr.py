"""Pluggable handwriting & printed OCR service with mandatory human review."""

from __future__ import annotations

from pathlib import Path
import shutil
from dataclasses import dataclass, field
from typing import Optional

from backend.app.ocr.document_processor import sanitize_untrusted_document_text
from backend.app.ocr.image_preprocessor import (
    PreprocessedImageResult,
    preprocess_handwriting_bytes,
)

TESSERACT_LANG_MAP = {
    "en": "eng",
    "te": "tel+eng",
    "hi": "hin+eng",
}


@dataclass(frozen=True)
class OCRCapabilities:
    """Actual runtime availability of local OCR engines."""

    opencv_available: bool
    tesseract_available: bool
    trocr_cached: bool


@dataclass(frozen=True)
class OCRScanResult:
    """Outcome of preprocessing + OCR scan; never auto-submits silently."""

    status: str  # "ok" | "engine_unavailable" | "error"
    extracted_text: str = ""
    backend_used: str = "none"
    preprocessing_backend: str = "pillow_numpy"
    requires_user_confirmation: bool = True
    message: str = ""
    preprocessed: Optional[PreprocessedImageResult] = None
    warnings: list[str] = field(default_factory=list)


def get_ocr_capabilities() -> OCRCapabilities:
    """Inspect installed OCR dependencies truthfully without network downloads."""
    try:
        import cv2  # type: ignore  # noqa: F401

        has_cv2 = True
    except ImportError:
        has_cv2 = False

    has_tess = False
    try:
        import pytesseract  # type: ignore

        tess_bin = shutil.which("tesseract")
        if not tess_bin:
            win_default = Path("C:/Program Files/Tesseract-OCR/tesseract.exe")
            if win_default.exists():
                tess_bin = str(win_default)
                pytesseract.pytesseract.tesseract_cmd = tess_bin
        has_tess = tess_bin is not None
    except ImportError:
        has_tess = False

    has_trocr = False
    try:
        from transformers import TrOCRProcessor  # type: ignore

        TrOCRProcessor.from_pretrained(
            "microsoft/trocr-base-handwritten", local_files_only=True
        )
        has_trocr = True
    except Exception:
        has_trocr = False

    return OCRCapabilities(
        opencv_available=has_cv2,
        tesseract_available=has_tess,
        trocr_cached=has_trocr,
    )


def scan_handwritten_image(
    image_bytes: bytes,
    language: str = "en",
    rotate_degrees: int = 0,
) -> OCRScanResult:
    """Preprocess an uploaded photo and run local OCR if installed; never fabricate text."""
    try:
        prep = preprocess_handwriting_bytes(image_bytes, rotate_degrees=rotate_degrees)
    except Exception as exc:
        return OCRScanResult(
            status="error",
            message=f"Could not decode or preprocess image: {type(exc).__name__}",
        )

    caps = get_ocr_capabilities()
    warnings: list[str] = []
    if language in ("te", "hi"):
        warnings.append(
            "Telugu and Hindi handwriting OCR require specialized Indic OCR models or Tesseract Indic language packs; please carefully review and edit extracted text before submitting."
        )

    if caps.tesseract_available:
        try:
            import pytesseract  # type: ignore

            tess_lang = TESSERACT_LANG_MAP.get(language, "eng")
            raw_text = pytesseract.image_to_string(prep.processed_image, lang=tess_lang)
            cleaned, _ = sanitize_untrusted_document_text(raw_text)
            return OCRScanResult(
                status="ok",
                extracted_text=cleaned,
                backend_used=f"tesseract:{tess_lang}",
                preprocessing_backend=prep.backend_used,
                requires_user_confirmation=True,
                preprocessed=prep,
                warnings=warnings,
            )
        except Exception as exc:
            warnings.append(f"Tesseract failed ({type(exc).__name__}).")

    if caps.trocr_cached and language == "en":
        try:
            import torch
            from transformers import TrOCRProcessor, VisionEncoderDecoderModel

            proc = TrOCRProcessor.from_pretrained(
                "microsoft/trocr-base-handwritten", local_files_only=True
            )
            model = VisionEncoderDecoderModel.from_pretrained(
                "microsoft/trocr-base-handwritten", local_files_only=True
            )
            pixel_values = proc(
                images=prep.processed_image.convert("RGB"), return_tensors="pt"
            ).pixel_values
            with torch.no_grad():
                ids = model.generate(pixel_values)
            raw_text = proc.batch_decode(ids, skip_special_tokens=True)[0]
            cleaned, _ = sanitize_untrusted_document_text(raw_text)
            return OCRScanResult(
                status="ok",
                extracted_text=cleaned,
                backend_used="trocr-base-handwritten",
                preprocessing_backend=prep.backend_used,
                requires_user_confirmation=True,
                preprocessed=prep,
                warnings=warnings,
            )
        except Exception as exc:
            warnings.append(f"TrOCR failed ({type(exc).__name__}).")

    return OCRScanResult(
        status="engine_unavailable",
        extracted_text="",
        backend_used="none",
        preprocessing_backend=prep.backend_used,
        requires_user_confirmation=True,
        preprocessed=prep,
        message=(
            "Image preprocessing succeeded, but no local OCR engine (Tesseract binary + pytesseract "
            "or cached TrOCR model) is installed in this environment. Type or paste your question below to review and submit."
        ),
        warnings=warnings,
    )

