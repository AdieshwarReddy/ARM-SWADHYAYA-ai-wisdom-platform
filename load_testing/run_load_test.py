"""Controlled local synthetic load-testing runner for ADHI TATTVA FastAPI server.

Tests strictly against a local Uvicorn instance on 127.0.0.1 at incremental
concurrency tiers (10, 100, 500 concurrent users) using synthetic payloads.
"""

from __future__ import annotations

import asyncio
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

import httpx

_SYNTHETIC_QUERIES = [
    {"query": "I am afraid of failing my placement interview.", "language": "en", "mode": "concise"},
    {"query": "కుటుంబ చర్చల్లో కోపం వస్తోంది.", "language": "te", "mode": "concise"},
    {"query": "पढ़ाई करते समय मन भटकता रहता है।", "language": "hi", "mode": "concise"},
    {"query": "How did Yudhishthira respond to multiplying worries?", "language": "en", "mode": "concise"},
]


def _percentile(ordered: list[float], pct: float) -> float:
    if not ordered:
        return 0.0
    idx = min(len(ordered) - 1, max(0, int(round(pct * (len(ordered) - 1)))))
    return round(ordered[idx], 2)


async def _run_tier(
    client: httpx.AsyncClient,
    base_url: str,
    concurrency: int,
    endpoint_kind: str,
) -> dict[str, Any]:
    latencies: list[float] = []
    status_counts: dict[str, int] = {}
    errors = 0

    async def worker(uid: int) -> None:
        nonlocal errors
        t0 = time.perf_counter()
        try:
            if endpoint_kind == "public_verses":
                resp = await client.get(f"{base_url}/v1/verses?work=all&limit=10")
            else:
                payload = _SYNTHETIC_QUERIES[uid % len(_SYNTHETIC_QUERIES)]
                resp = await client.post(
                    f"{base_url}/v1/guidance",
                    json=payload,
                    headers={"X-Session-Token": f"synthetic_user_{uid:04d}"},
                )
            latencies.append((time.perf_counter() - t0) * 1000.0)
            code = str(resp.status_code)
            status_counts[code] = status_counts.get(code, 0) + 1
            if resp.status_code >= 500:
                errors += 1
        except Exception:
            latencies.append((time.perf_counter() - t0) * 1000.0)
            errors += 1
            status_counts["exception"] = status_counts.get("exception", 0) + 1

    wall_start = time.perf_counter()
    await asyncio.gather(*(worker(i) for i in range(concurrency)))
    wall_sec = max(time.perf_counter() - wall_start, 1e-6)

    ordered = sorted(latencies)
    return {
        "concurrency": concurrency,
        "endpoint": endpoint_kind,
        "wall_seconds": round(wall_sec, 3),
        "throughput_rps": round(concurrency / wall_sec, 2),
        "avg_ms": round(statistics.mean(ordered), 2),
        "p50_ms": round(statistics.median(ordered), 2),
        "p95_ms": _percentile(ordered, 0.95),
        "p99_ms": _percentile(ordered, 0.99),
        "status_counts": status_counts,
        "error_rate_pct": round((errors / concurrency) * 100.0, 2),
    }


async def run_local_load_suite(port: int = 8019) -> dict[str, Any]:
    base_url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [sys.executable, str(PROJECT_ROOT / "run_api.py"), "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(PROJECT_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    cold_start_ms = 0.0
    results: list[dict[str, Any]] = []
    recovery_ok = False
    metrics_snap: dict[str, Any] = {}

    try:
        t_boot = time.perf_counter()
        limits = httpx.Limits(max_connections=600, max_keepalive_connections=200)
        async with httpx.AsyncClient(timeout=20.0, limits=limits) as client:
            for _ in range(60):
                try:
                    r = await client.get(f"{base_url}/ready")
                    if r.status_code == 200:
                        cold_start_ms = round((time.perf_counter() - t_boot) * 1000.0, 2)
                        break
                except Exception:
                    pass
                await asyncio.sleep(0.25)
            else:
                raise RuntimeError("Local FastAPI server did not become ready in time.")

            for tier in (10, 100, 500):
                results.append(await _run_tier(client, base_url, tier, "public_verses"))
                results.append(await _run_tier(client, base_url, tier, "guidance_post"))

            # Verify clean recovery after 500-concurrency burst
            await asyncio.sleep(0.3)
            rec_resp = await client.get(f"{base_url}/health")
            recovery_ok = rec_resp.status_code == 200
            m_resp = await client.get(f"{base_url}/metrics/summary")
            if m_resp.status_code == 200:
                metrics_snap = m_resp.json()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()

    summary = {
        "target_host": base_url,
        "workers": 1,
        "cold_start_ms": cold_start_ms,
        "tiers": results,
        "post_burst_recovery_ok": recovery_ok,
        "server_metrics": metrics_snap,
    }
    out = PROJECT_ROOT / "load_testing" / "local_load_test_results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    report = asyncio.run(run_local_load_suite())
    print(json.dumps(report, indent=2))

