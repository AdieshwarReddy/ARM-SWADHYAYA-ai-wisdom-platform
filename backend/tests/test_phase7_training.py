"""Tests for Phase 7 annotation dataset, zero-leakage splitting, training logs, and reranker."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.core.config import CONFIG
from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.retrieval.reranker import TrainedPairwiseReranker
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus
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
    assert len(recs) == 306

    langs = {r["language"] for r in recs}
    assert langs == {"en", "te", "hi"}

    splits = split_without_paraphrase_leakage(recs, seed=42)
    assert len(splits.train) == 189
    assert len(splits.val) == 54
    assert len(splits.test) == 63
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
    assert eval_summary["test_queries"] == 63
    rrf_mrr = eval_summary["stages"]["hybrid_rrf"]["all"]["mrr"]
    reranked_mrr = eval_summary["stages"]["hybrid_rrf_reranked"]["all"]["mrr"]
    assert reranked_mrr >= rrf_mrr
    assert reranked_mrr >= 0.90


def test_runtime_story_engine_uses_trained_reranker_and_graceful_fallback() -> None:
    corpus = load_and_validate_corpus()
    engine = StoryGuidanceEngine(corpus)
    resp = engine.answer_problem(
        "I am preparing for interviews and afraid I will fail",
        language="en",
        mode="concise",
    )
    assert resp.status == "ok"
    assert resp.explanation is not None
    assert resp.explanation.retrieval_strategy == "hybrid_rrf_reranked"

    fallback_engine = StoryGuidanceEngine(corpus, use_reranker=False)
    fb_resp = fallback_engine.answer_problem(
        "I am preparing for interviews and afraid I will fail",
        language="en",
        mode="concise",
    )
    assert fb_resp.explanation is not None
    assert fb_resp.explanation.retrieval_strategy == "hybrid_rrf"

    missing_ckpt_retriever = HybridRetriever(
        corpus, reranker_ckpt_path=Path("nonexistent_reranker.pt")
    )
    assert missing_ckpt_retriever.reranker_available is False
    hits = missing_ckpt_retriever.retrieve_stories_with_signals(
        analyze_query("fear of failure"),
        strategy="hybrid_rrf_reranked",
        top_k=3,
    )
    assert len(hits) == 3

