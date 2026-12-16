"""Milestone 5 comprehensive 8-experiment comparison on held-out unseen EN/TE/HI test queries."""

from __future__ import annotations

import json
import math
import shutil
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

from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.retrieval.reranker import (
    TrainedPairwiseReranker,
    build_reranker_feature_row,
)
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.validation.corpus_validator import load_and_validate_corpus
from evaluation.evaluate_phase4_generation import run_phase4_eval
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
)


def _ndcg_at_3(ranked_ids: list[str], gold_id: str) -> float:
    for idx, sid in enumerate(ranked_ids[:3], start=1):
        if sid == gold_id:
            return 1.0 / math.log2(idx + 1)
    return 0.0


def _agg_metrics(rows: list[dict[str, float]]) -> dict[str, Any]:
    n = max(len(rows), 1)
    return {
        "count": len(rows),
        "recall_at_1": round(sum(r["r1"] for r in rows) / n, 4),
        "recall_at_3": round(sum(r["r3"] for r in rows) / n, 4),
        "recall_at_5": round(sum(r["r5"] for r in rows) / n, 4),
        "mrr": round(sum(r["mrr"] for r in rows) / n, 4),
        "ndcg_at_3": round(sum(r["ndcg3"] for r in rows) / n, 4),
        "latency_ms": round(sum(r["ms"] for r in rows) / n, 2),
    }


def run_milestone5_benchmark(seed: int = 42) -> dict[str, Any]:
    tracemalloc.start()
    corpus = load_and_validate_corpus()
    retriever_v1 = HybridRetriever(
        corpus,
        prefer_transformer=False,
        reranker_ckpt_path=PROJECT_ROOT / "ml" / "checkpoints" / "reranker_v1.pt",
    )
    e5_probe = HybridRetriever(corpus, prefer_transformer=True)
    reranker_v2 = TrainedPairwiseReranker(
        ckpt_path=PROJECT_ROOT / "ml" / "checkpoints" / "reranker_v2.pt"
    )

    recs = load_annotations(
        PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v2.jsonl"
    )
    splits = split_without_paraphrase_leakage(recs, seed=seed)
    test_recs = splits.test
    story_count = len(corpus.stories)

    stages = [
        "bm25",
        "tfidf",
        "dense_svd_lsa",
        "hybrid_rrf",
        "reranker_v1",
        "reranker_v2",
    ]
    buckets: dict[str, dict[str, list[dict[str, float]]]] = {
        st: {"all": [], "en": [], "te": [], "hi": []} for st in stages
    }

    for rec in test_recs:
        q = rec["user_query"]
        lang = rec["language"]
        gold = rec["positive_story_id"]
        analysis = analyze_query(q)

        # Baselines & Hybrid RRF
        for st_label, strat in (
            ("bm25", "bm25"),
            ("tfidf", "tfidf"),
            ("dense_svd_lsa", "dense"),
            ("hybrid_rrf", "hybrid_rrf"),
            ("reranker_v1", "hybrid_rrf_reranked"),
        ):
            t0 = time.perf_counter()
            sigs = retriever_v1.retrieve_stories_with_signals(
                analysis, strategy=strat, top_k=story_count  # type: ignore[arg-type]
            )
            ms = (time.perf_counter() - t0) * 1000.0
            ranked = [s.retrieved.story.story_id for s in sigs]
            pos = ranked.index(gold) + 1
            row = {
                "r1": 1.0 if pos == 1 else 0.0,
                "r3": 1.0 if pos <= 3 else 0.0,
                "r5": 1.0 if pos <= 5 else 0.0,
                "mrr": 1.0 / pos,
                "ndcg3": _ndcg_at_3(ranked, gold),
                "ms": ms,
            }
            buckets[st_label]["all"].append(row)
            buckets[st_label][lang].append(row)

        # PairwiseRerankerMLP-v2 with hard-negative traps + theme calibration
        t0 = time.perf_counter()
        sigs = retriever_v1.retrieve_stories_with_signals(
            analysis, strategy="hybrid_rrf", top_k=story_count
        )
        feat_rows = [
            build_reranker_feature_row(
                bm25_rank=s.bm25_rank,
                tfidf_rank=s.tfidf_rank,
                semantic_rank=s.semantic_rank,
                theme_overlap_count=s.theme_overlap_count,
                character_matched=s.character_matched,
                rrf_score=s.retrieved.score,
                total_docs=story_count,
            )
            for s in sigs
        ]
        rr2_scores = reranker_v2.score_features(feat_rows) if reranker_v2.available else [0.0] * len(sigs)
        theme_set = set(analysis.detected_themes)
        n_th = max(len(theme_set), 1)
        ranked_v2 = [
            sig.retrieved.story.story_id
            for sig, _ in sorted(
                zip(sigs, rr2_scores),
                key=lambda item: (
                    item[0].retrieved.score
                    + 0.09 * (1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, item[1])))))
                    + (
                        0.0005 * (item[0].theme_overlap_count / n_th)
                        + (0.0005 if item[0].character_matched else 0.0)
                        if (theme_set or analysis.mentioned_characters)
                        else 0.0
                    )
                ),
                reverse=True,
            )
        ]
        ms_v2 = (time.perf_counter() - t0) * 1000.0
        pos_v2 = ranked_v2.index(gold) + 1
        row_v2 = {
            "r1": 1.0 if pos_v2 == 1 else 0.0,
            "r3": 1.0 if pos_v2 <= 3 else 0.0,
            "r5": 1.0 if pos_v2 <= 5 else 0.0,
            "mrr": 1.0 / pos_v2,
            "ndcg3": _ndcg_at_3(ranked_v2, gold),
            "ms": ms_v2,
        }
        buckets["reranker_v2"]["all"].append(row_v2)
        buckets["reranker_v2"][lang].append(row_v2)

    cur_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    gen_eval = run_phase4_eval()
    report = {
        "dataset": "retrieval_annotations_v2.jsonl",
        "corpus_verses": len(corpus.verses),
        "corpus_stories": story_count,
        "test_queries": len(test_recs),
        "test_groups": sorted({r["paraphrase_group_id"] for r in test_recs}),
        "reranker_v2_available": reranker_v2.available,
        "pretrained_e5_small_status": e5_probe.semantic_backend_name,
        "local_ollama_binary": shutil.which("ollama") is not None,
        "peak_memory_mb": round(peak_mem / (1024 * 1024), 2),
        "current_memory_mb": round(cur_mem / (1024 * 1024), 2),
        "generation_eval": gen_eval,
        "stages": {
            st: {lang: _agg_metrics(rows) for lang, rows in lang_map.items()}
            for st, lang_map in buckets.items()
        },
    }
    out_path = PROJECT_ROOT / "ml" / "experiments" / "milestone5_benchmark_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(run_milestone5_benchmark(), indent=2))
