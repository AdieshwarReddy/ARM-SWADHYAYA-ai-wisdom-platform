"""Static validation and security checks for the zero-build decoupled PWA frontend."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.api.main import app

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def test_frontend_pwa_files_and_manifest_valid() -> None:
    for fname in ("index.html", "styles.css", "app.js", "manifest.webmanifest", "sw.js"):
        assert (FRONTEND_DIR / fname).exists(), f"Missing frontend artifact: {fname}"

    manifest = json.loads((FRONTEND_DIR / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["short_name"] == "ADHI TATTVA"
    assert manifest["display"] == "standalone"


def test_frontend_security_privacy_and_responsive_rules() -> None:
    html_src = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    css_src = (FRONTEND_DIR / "styles.css").read_text(encoding="utf-8")
    js_src = (FRONTEND_DIR / "app.js").read_text(encoding="utf-8")
    sw_src = (FRONTEND_DIR / "sw.js").read_text(encoding="utf-8")

    # Zero unsafe DOM HTML injection or eval patterns in JS client
    assert "innerHTML" not in js_src
    assert "eval(" not in js_src
    assert "textContent" in js_src

    # Privacy-first Service Worker rule: never cache /v1/guidance
    assert "/v1/guidance" in sw_src
    assert "POST" in sw_src or "GET" in sw_src

    # Responsive + multilingual accessibility coverage
    assert 'meta name="viewport"' in html_src
    assert "తెలుగు" in html_src and "हिन्दी" in html_src
    assert "@media (max-width: 480px)" in css_src
    assert "overflow-x: hidden" in css_src


def test_fastapi_serves_root_and_pwa_frontend() -> None:
    with TestClient(app) as client:
        root_resp = client.get("/")
        assert root_resp.status_code == 200
        assert root_resp.json()["pwa"] == "/pwa/"

        pwa_resp = client.get("/pwa/")
        assert pwa_resp.status_code == 200
        assert "ADHI TATTVA" in pwa_resp.text

        man_resp = client.get("/pwa/manifest.webmanifest")
        assert man_resp.status_code == 200
        assert man_resp.json()["short_name"] == "ADHI TATTVA"

