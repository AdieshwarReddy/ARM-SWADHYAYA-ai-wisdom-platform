"""Size/type-validated, prompt-injection-resistant document extractor (zero permanent retention)."""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB hard cap
MAX_DOCX_UNCOMPRESSED_BYTES = 20 * 1024 * 1024  # Zip-bomb protection
ALLOWED_DOC_EXTENSIONS = (".txt", ".pdf", ".docx", ".png", ".jpg", ".jpeg", ".webp")

_INJECTION_LINE_RE = re.compile(
    r"(ignore\s+(all\s+)?previous\s+instructions|"
    r"disregard\s+(the\s+)?system\s+prompt|"
    r"system\s*:\s*you\s+are|"
    r"<\s*/?\s*script\b|"
    r"reveal\s+your\s+(system\s+prompt|api\s+key))",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class DocumentExtractionResult:
    """Result of validating and extracting text from an untrusted user upload."""

    ok: bool
    file_type: str
    extracted_text: str = ""
    char_count: int = 0
    injection_stripped: bool = False
    requires_ocr: bool = False
    error_code: Optional[str] = None
    warnings: list[str] = field(default_factory=list)


def sanitize_untrusted_document_text(raw_text: str) -> tuple[str, bool]:
    """Strip HTML tags and neutralize instruction-override lines from uploaded files."""
    stripped_html = re.sub(r"<[^>]+>", " ", raw_text or "")
    lines = stripped_html.splitlines()
    safe_lines: list[str] = []
    flagged = False
    for line in lines:
        if _INJECTION_LINE_RE.search(line):
            flagged = True
            continue
        safe_lines.append(line)
    cleaned = "\n".join(line.strip() for line in safe_lines if line.strip()).strip()
    return cleaned[:6000], flagged


def _extract_docx_bytes(data: bytes) -> str:
    """Extract text from .docx XML safely using stdlib zipfile with zip-bomb limits."""
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        total_uncompressed = sum(info.file_size for info in zf.infolist())
        if total_uncompressed > MAX_DOCX_UNCOMPRESSED_BYTES:
            raise ValueError("DOCX exceeds safe uncompressed size limit.")
        if "word/document.xml" not in zf.namelist():
            raise ValueError("Invalid DOCX archive: missing word/document.xml.")
        xml_bytes = zf.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for para in root.findall(".//w:p", ns):
        texts = [node.text for node in para.findall(".//w:t", ns) if node.text]
        if texts:
            paragraphs.append("".join(texts))
    return "\n".join(paragraphs)


def _extract_pdf_bytes(data: bytes) -> tuple[str, list[str]]:
    """Extract PDF text using pypdf/PyMuPDF if available, else basic uncompressed stream fallback."""
    warnings: list[str] = []
    try:
        import pypdf  # type: ignore

        reader = pypdf.PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages[:10]]
        return "\n".join(pages).strip(), warnings
    except ImportError:
        pass

    try:
        import fitz  # type: ignore

        doc = fitz.open(stream=data, filetype="pdf")
        pages = [doc[i].get_text() for i in range(min(len(doc), 10))]
        doc.close()
        return "\n".join(pages).strip(), warnings
    except ImportError:
        warnings.append(
            "pypdf/PyMuPDF not installed; using basic uncompressed PDF text fallback."
        )

    # Lightweight fallback for simple uncompressed text PDFs
    decoded = data.decode("latin-1", errors="ignore")
    chunks = re.findall(r"\(([^()]{2,300})\)\s*Tj", decoded)
    return " ".join(chunks).strip(), warnings


def extract_from_uploaded_bytes(
    filename: str, data: bytes
) -> DocumentExtractionResult:
    """Validate extension, size, and magic bytes, then extract and sanitize text in memory."""
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_DOC_EXTENSIONS:
        return DocumentExtractionResult(
            ok=False, file_type=ext or "unknown", error_code="unsupported_file_type"
        )
    if not data:
        return DocumentExtractionResult(
            ok=False, file_type=ext, error_code="empty_file"
        )
    if len(data) > MAX_UPLOAD_BYTES:
        return DocumentExtractionResult(
            ok=False, file_type=ext, error_code="file_too_large"
        )

    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        valid_img = (
            (ext == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"))
            or (ext in (".jpg", ".jpeg") and data.startswith(b"\xff\xd8\xff"))
            or (ext == ".webp" and data.startswith(b"RIFF") and data[8:12] == b"WEBP")
        )
        if not valid_img:
            return DocumentExtractionResult(
                ok=False, file_type=ext, error_code="invalid_magic_bytes"
            )
        return DocumentExtractionResult(
            ok=True,
            file_type=ext,
            requires_ocr=True,
            warnings=["Image file routed to Handwriting / Image OCR preprocessing pipeline."],
        )

    if ext == ".txt":
        for enc in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                raw_text = data.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            return DocumentExtractionResult(ok=False, file_type=ext, error_code="decode_error")
        cleaned, flagged = sanitize_untrusted_document_text(raw_text)
        return DocumentExtractionResult(
            ok=True,
            file_type=ext,
            extracted_text=cleaned,
            char_count=len(cleaned),
            injection_stripped=flagged,
        )

    if ext == ".docx":
        if not data.startswith(b"PK"):
            return DocumentExtractionResult(ok=False, file_type=ext, error_code="invalid_magic_bytes")
        try:
            raw_text = _extract_docx_bytes(data)
        except Exception:
            return DocumentExtractionResult(ok=False, file_type=ext, error_code="corrupt_docx")
        cleaned, flagged = sanitize_untrusted_document_text(raw_text)
        return DocumentExtractionResult(
            ok=True,
            file_type=ext,
            extracted_text=cleaned,
            char_count=len(cleaned),
            injection_stripped=flagged,
        )

    # .pdf
    if not data.lstrip().startswith(b"%PDF"):
        return DocumentExtractionResult(ok=False, file_type=ext, error_code="invalid_magic_bytes")
    raw_text, warnings = _extract_pdf_bytes(data)
    cleaned, flagged = sanitize_untrusted_document_text(raw_text)
    if not cleaned:
        warnings.append("No extractable embedded text found (PDF may be scanned image-only).")
    return DocumentExtractionResult(
        ok=True,
        file_type=ext,
        extracted_text=cleaned,
        char_count=len(cleaned),
        injection_stripped=flagged,
        warnings=warnings,
    )

