"""Milestone 8 tests verifying free-tier deployment manifests, Docker exclusions, and CORS env."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.api.main import create_app
from backend.app.core.config import CONFIG


def test_free_deployment_manifests_and_dockerignore_hygiene() -> None:
    root = CONFIG.data_dir.parent
    dep_dir = root / "deployment"

    hf_docker = (dep_dir / "Dockerfile.hf-spaces").read_text(encoding="utf-8")
    assert "USER adhiuser" in hf_docker
    assert "EXPOSE 7860" in hf_docker
    assert "https://download.pytorch.org/whl/cpu" in hf_docker
    assert "http://127.0.0.1:7860/ready" in hf_docker

    cloud_reqs = (dep_dir / "requirements-cloud.txt").read_text(encoding="utf-8")
    assert "--extra-index-url https://download.pytorch.org/whl/cpu" in cloud_reqs
    assert "../requirements.txt" in cloud_reqs

    dockerignore = (dep_dir / ".dockerignore").read_text(encoding="utf-8")
    assert ".session_fernet.key" in dockerignore
    assert "frontend_react/node_modules" in dockerignore
    # Active reranker checkpoints must remain available inside Docker builds
    assert "ml/checkpoints/*.pt" not in dockerignore
    assert "reranker_v2.pt" in (dep_dir / "FREE_DEPLOYMENT_GUIDE.md").read_text(encoding="utf-8")

    cost_txt = (root / "COST_REGISTER.md").read_text(encoding="utf-8")
    assert "₹0" in cost_txt


def test_split_hosting_cors_env_override(monkeypatch) -> None:
    monkeypatch.setenv("CORS_ALLOW_ORIGINS", "https://arm-swadhyaya.pages.dev")
    custom_app = create_app()
    with TestClient(custom_app) as client:
        resp = client.get(
            "/health",
            headers={"Origin": "https://arm-swadhyaya.pages.dev"},
        )
        assert resp.status_code == 200
        assert resp.headers.get("access-control-allow-origin") == "https://arm-swadhyaya.pages.dev"


def test_one_click_unified_launcher_exists() -> None:
    root = CONFIG.data_dir.parent
    assert (root / "START_ARM_SWADHYAYA.bat").exists()
    launcher = (root / "start_arm_swadhyaya.py").read_text(encoding="utf-8")
    assert "http://127.0.0.1:8000/app/" in launcher
    assert "run_api.py" in launcher

