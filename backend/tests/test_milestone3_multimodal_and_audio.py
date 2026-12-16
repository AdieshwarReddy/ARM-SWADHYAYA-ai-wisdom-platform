"""Milestone 3 tests for pypdf extraction, WEBP/rotation OCR scan, ASR validation, and React audio controls."""

from __future__ import annotations

import base64
import io
import zlib
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from backend.app.api.main import create_app
from backend.app.ocr.document_processor import extract_from_uploaded_bytes
from backend.app.ocr.handwriting_ocr import scan_handwritten_image
from backend.app.ocr.ocr_metrics import compute_cer, compute_wer

REPO_ROOT = Path(__file__).resolve().parents[2]


def _make_flate_compressed_pdf(text_line: str) -> bytes:
    """Build a minimal valid PDF using FlateDecode compressed stream (requires pypdf to extract)."""
    stream_raw = f"BT /F1 12 Tf 72 720 Td ({text_line}) Tj ET".encode("latin-1")
    compressed = zlib.compress(stream_raw)
    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"5 0 obj\n<< /Length "
        + str(len(compressed)).encode("ascii")
        + b" /Filter /FlateDecode >>\nstream\n"
        + compressed
        + b"\nendstream\nendobj\n",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for obj in objs:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )
    return bytes(out)


def test_compressed_pdf_extraction_via_pypdf() -> None:
    pdf_bytes = _make_flate_compressed_pdf("I feel afraid of failing interviews despite hard work.")
    res = extract_from_uploaded_bytes("question.pdf", pdf_bytes)
    assert res.ok is True
    assert res.file_type == ".pdf"
    assert "afraid of failing interviews" in res.extracted_text
    assert res.warnings == []


def test_webp_and_rotation_ocr_preprocessing_in_memory() -> None:
    img = Image.new("RGB", (400, 140), color=(250, 245, 233))
    draw = ImageDraw.Draw(img)
    draw.text((20, 50), "Patience leads to wisdom", fill=(16, 26, 41))
    webp_buf = io.BytesIO()
    img.save(webp_buf, format="WEBP")
    webp_bytes = webp_buf.getvalue()

    doc_check = extract_from_uploaded_bytes("handwritten.webp", webp_bytes)
    assert doc_check.ok is True
    assert doc_check.requires_ocr is True

    bad_webp = extract_from_uploaded_bytes("bad.webp", b"NOT_WEBP_HEADER")
    assert bad_webp.ok is False and bad_webp.error_code == "invalid_magic_bytes"

    scan90 = scan_handwritten_image(webp_bytes, language="te", rotate_degrees=90)
    assert scan90.preprocessed is not None
    assert scan90.preprocessed.width == 140 and scan90.preprocessed.height == 400
    assert any("Telugu and Hindi handwriting OCR" in w for w in scan90.warnings)

    # API round-trip with rotate_degrees=90
    app = create_app()
    with TestClient(app) as client:
        resp = client.post(
            "/v1/multimodal/ocr",
            json={
                "image_base64": base64.b64encode(webp_bytes).decode("ascii"),
                "language": "en",
                "rotate_degrees": 90,
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["preprocessed_png_base64"]
        assert body["requires_user_confirmation"] is True


def test_cer_wer_evaluation_metrics_across_scripts() -> None:
    assert compute_cer("Fear of failure", "Fear of failure") == 0.0
    assert compute_wer("క్రోధం తగ్గించుకోవాలి", "క్రోధం తగ్గించుకోవాలి") == 0.0
    assert 0.0 < compute_cer("अभ्यासेन तु कौन्तेय", "अभ्यासन तु कौन्तेय") < 0.25


def test_react_bundle_contains_milestone3_audio_and_scan_controls() -> None:
    assets_dir = REPO_ROOT / "frontend_react" / "dist" / "assets"
    bundle_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in assets_dir.glob("*.js"))
    for marker in (
        "Audio Narration",
        "Full Answer",
        "Story Only",
        "Shloka Meaning",
        "Pause",
        "Replay",
        "Rotate 90",
        "Remove Image",
        "Stop Recording",
    ):
        assert marker in bundle_text
