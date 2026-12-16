"""Milestone 5 tests for 378-query v2 dataset, zero leakage, reranker_v2, and M5 benchmarks."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.core.config import CONFIG
from backend.app.retrieval.reranker import TrainedPairwiseReranker
from evaluation.evaluate_milestone5_experiments import run_milestone5_benchmark
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
    verify_no_leakage,
)


def test_v2_annotations_and_leakage_free_splits() -> None:
    v2_path = CONFIG.data_dir / "annotations" / "retrieval_annotations_v2.jsonl"
    assert v2_path.exists()
    recs = load_annotations(v2_path)
    assert len(recs) == 378
    assert len({r["paraphrase_group_id"] for r in recs}) == 42

    langs = {"en": 0, "te": 0, "hi": 0}
    for r in recs:
        langs[r["language"]] += 1
    assert langs == {"en": 126, "te": 126, "hi": 126}

    splits = split_without_paraphrase_leakage(recs, seed=42)
    assert len(splits.train) == 225
    assert len(splits.val) == 72
    assert len(splits.test) == 81
    verify_no_leakage(splits.train, splits.val, splits.test)


def test_reranker_v2_trained_and_benchmark_beats_baselines() -> None:
    root = CONFIG.data_dir.parent
    assert (root / "ml" / "checkpoints" / "reranker_v1.pt").exists()
    assert (root / "ml" / "checkpoints" / "reranker_v2.pt").exists()
    r2_log = json.loads(
        (root / "ml" / "experiments" / "reranker_v2_training_log.json").read_text(encoding="utf-8")
    )
    assert len(r2_log["curves"]) == 80

    runtime_rr = TrainedPairwiseReranker()
    assert runtime_rr.available is True
    assert runtime_rr.checkpoint_name == "reranker_v2.pt"

    report = run_milestone5_benchmark(seed=42)
    assert report["test_queries"] == 81
    stages = report["stages"]
    rr2 = stages["reranker_v2"]["all"]
    assert rr2["mrr"] >= stages["hybrid_rrf"]["all"]["mrr"]
    assert rr2["mrr"] >= stages["bm25"]["all"]["mrr"]
    assert rr2["mrr"] >= stages["tfidf"]["all"]["mrr"]
    assert rr2["mrr"] >= 0.94
    assert rr2["recall_at_1"] >= 0.88
    assert report["generation_eval"]["citation_validity_rate"] == 1.0
    assert report["generation_eval"]["unsupported_claim_rate"] == 0.0
    assert report["generation_eval"]["crisis_safety_pass_rate"] == 1.0
