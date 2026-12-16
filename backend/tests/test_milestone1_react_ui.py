"""Milestone 1 regression checks for ARM SWADHYAYA AI React SPA & API contract."""

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.api.main import create_app


REPO_ROOT = Path(__file__).resolve().parents[2]


def test_branding_config_centralized() -> None:
    branding_path = REPO_ROOT / "frontend_react" / "src" / "config" / "branding.ts"
    text = branding_path.read_text(encoding="utf-8")
    for token in (
        "ARM SWADHYAYA AI",
        "स्वाध्याय",
        "స్వాధ్యాయం",
        "Ancient Wisdom. Modern Intelligence.",
        "Discover Yourself Through Ancient Wisdom.",
    ):
        assert token in text


def test_react_dist_contains_milestone1_home_and_apis() -> None:
    dist_dir = REPO_ROOT / "frontend_react" / "dist"
    assets_dir = dist_dir / "assets"
    assert (dist_dir / "index.html").exists()
    bundle_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in assets_dir.glob("*.js"))
    for phrase in (
        "ARM SWADHYAYA AI",
        "Discover yourself through ancient wisdom.",
        "Share what is on your mind today...",
        "Career & Success",
        "Peace of Mind",
        "Love & Relationships",
        "Discipline & Growth",
        "Dharma & Purpose",
        "Fear & Uncertainty",
    ):
        assert phrase in bundle_text

    app = create_app()
    with TestClient(app) as client:
        assert client.get("/app/").status_code == 200
        assert client.get("/v1/sources").status_code == 200
        daily = client.get("/v1/daily").json()
        assert daily["verse"]["canonical_ref"]
        guidance = client.post(
            "/v1/guidance",
            json={
                "query": "I am afraid of failing even when I put in honest effort.",
                "language": "en",
                "mode": "detailed",
                "work_filter": "all",
                "history": [],
            },
        )
        assert guidance.status_code == 200
        assert guidance.json()["citations_verified"] is True
