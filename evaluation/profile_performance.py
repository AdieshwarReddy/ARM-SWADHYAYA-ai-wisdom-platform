"""Phase 8 Cold-Start, Warm-Start, and Memory Profiling Script."""

from __future__ import annotations

import io
import json
import statistics
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

from PIL import Image, ImageDraw

from backend.app.ocr.image_preprocessor import preprocess_handwriting_bytes
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus


def _stats(samples_ms: list[float]) -> dict[str, float]:
    ordered = sorted(samples_ms)
    p95_idx = min(len(ordered) - 1, max(0, int(round(0.95 * (len(ordered) - 1)))))
    return {
        "runs": len(samples_ms),
        "mean_ms": round(statistics.mean(samples_ms), 2),
        "p50_ms": round(statistics.median(samples_ms), 2),
        "p95_ms": round(ordered[p95_idx], 2),
        "max_ms": round(max(samples_ms), 2),
    }


def run_profile() -> dict[str, Any]:
    tracemalloc.start()

    # 1. Cold start (corpus validation + retriever + engine initialization)
    t0 = time.perf_counter()
    corpus = load_and_validate_corpus()
    engine = StoryGuidanceEngine(corpus)
    cold_start_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    # 2. Warm public scripture lookup
    lookup_ms: list[float] = []
    for vid in ("bg_02_047", "vr_05_012_010", "mb_03_297_001", "km_kira_02_030") * 5:
        s = time.perf_counter()
        _ = corpus.get_verse(vid)
        lookup_ms.append((time.perf_counter() - s) * 1000.0)

    # 3. Warm hybrid retrieval
    queries = [
        "I am afraid I will fail my job interview.",
        "కుటుంబ చర్చల్లో నాకు త్వరగా కోపం వస్తోంది.",
        "पढ़ाई करते समय मेरा मन भटकता रहता है।",
        "How did Yudhishthira handle multiplying worries?",
        "Should I act rashly or pause and reflect?",
    ]
    retrieval_ms: list[float] = []
    for q in queries * 4:
        s = time.perf_counter()
        analysis = analyze_query(q)
        _ = engine.retriever.retrieve_stories_with_signals(analysis, top_k=3)
        retrieval_ms.append((time.perf_counter() - s) * 1000.0)

    # 4. Warm full grounded extractive answer
    answer_ms: list[float] = []
    for q in queries * 4:
        s = time.perf_counter()
        _ = engine.answer_problem(q, language="en", mode="detailed")
        answer_ms.append((time.perf_counter() - s) * 1000.0)

    # 5. Image preprocessing latency
    img = Image.new("RGB", (800, 600), color=(248, 244, 232))
    ImageDraw.Draw(img).text((40, 200), "Exam stress question", fill=(15, 25, 45))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    img_bytes = buf.getvalue()
    ocr_prep_ms: list[float] = []
    for _ in range(5):
        s = time.perf_counter()
        _ = preprocess_handwriting_bytes(img_bytes)
        ocr_prep_ms.append((time.perf_counter() - s) * 1000.0)

    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    report = {
        "cold_start_ms": cold_start_ms,
        "public_scripture_lookup": _stats(lookup_ms),
        "hybrid_retrieval": _stats(retrieval_ms),
        "full_extractive_answer": _stats(answer_ms),
        "image_preprocessing_800x600": _stats(ocr_prep_ms),
        "tracemalloc_current_mb": round(current_bytes / (1024 * 1024), 2),
        "tracemalloc_peak_mb": round(peak_bytes / (1024 * 1024), 2),
    }
    out = PROJECT_ROOT / "evaluation" / "phase8_performance_results.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(run_profile(), indent=2))

