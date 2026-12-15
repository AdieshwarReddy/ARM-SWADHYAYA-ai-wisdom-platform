"""Tests for Phase 7 annotation dataset, zero-leakage splitting, training logs, and reranker."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.core.config import CONFIG
from backend.app.retrieval.reranker import TrainedPairwiseReranker
from evaluation.evaluate_phase7_models import evaluate_held_out_test
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
    verify_no_leakage,
)


def test_annotations_dataset_and_leakage_free_splits() -> None:
    ann_path = CONFIG.data_dir / "annotations" / "retrieval_annotations_v1.jsonl"
    assert ann_path.exists()
    recs = load_annotations(ann_path)
    assert len(recs) == 234

    langs = {r["language"] for r in recs}
    assert langs == {"en", "te", "hi"}

    splits = split_without_paraphrase_leakage(recs, seed=42)
    assert len(splits.train) == 135
    assert len(splits.val) == 45
    assert len(splits.test) == 54
    verify_no_leakage(splits.train, splits.val, splits.test)


def test_phase7_training_artifacts_and_held_out_evaluation() -> None:
    root = CONFIG.data_dir.parent
    c_log = json.loads(
        (root / "ml" / "experiments" / "contrastive_training_log.json").read_text(encoding="utf-8")
    )
    r_log = json.loads(
        (root / "ml" / "experiments" / "reranker_training_log.json").read_text(encoding="utf-8")
    )
    assert len(c_log["curves"]) == 35
    assert len(r_log["curves"]) == 30

    reranker = TrainedPairwiseReranker()
    assert reranker.available is True

    eval_summary = evaluate_held_out_test(seed=42)
    assert eval_summary["test_queries"] == 54
    rrf_mrr = eval_summary["stages"]["hybrid_rrf"]["all"]["mrr"]
    reranked_mrr = eval_summary["stages"]["hybrid_rrf_reranked"]["all"]["mrr"]
    assert reranked_mrr >= rrf_mrr
    assert reranked_mrr >= 0.90

