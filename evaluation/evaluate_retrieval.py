"""Offline Phase 2 Retrieval Benchmark Runner (Recall@K, MRR, nDCG@3, Latency)."""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

from backend.app.retrieval.hybrid_retriever import HybridRetriever, RetrievalStrategy
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.validation.corpus_validator import load_and_validate_corpus


def _ndcg_at_k(ranked_ids: list[str], relevant_ids: set[str], k: int = 3) -> float:
    dcg = 0.0
    for idx, doc_id in enumerate(ranked_ids[:k], start=1):
        if doc_id in relevant_ids:
            dcg += 1.0 / math.log2(idx + 1)
    ideal_hits = min(len(relevant_ids), k)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def _evaluate_strategy(
    retriever: HybridRetriever,
    queries: list[dict[str, Any]],
    strategy: RetrievalStrategy,
) -> dict[str, Any]:
    buckets: dict[str, list[dict[str, float]]] = {"all": [], "en": [], "te": [], "hi": []}

    for item in queries:
        lang = item["language"]
        rel_stories = set(item["relevant_story_ids"])
        rel_verses = set(item["relevant_verse_ids"])

        t0 = time.perf_counter()
        analysis = analyze_query(item["query"])
        story_sigs = retriever.retrieve_stories_with_signals(
            analysis, strategy=strategy, top_k=5
        )
        verse_hits = retriever.retrieve_verses(
            analysis, strategy=strategy, top_k=5
        )
        latency_ms = (time.perf_counter() - t0) * 1000.0

        s_ids = [s.retrieved.story.story_id for s in story_sigs]
        v_ids = [v.verse.verse_id for v in verse_hits]

        s_rr = 0.0
        for rank_idx, sid in enumerate(s_ids, start=1):
            if sid in rel_stories:
                s_rr = 1.0 / rank_idx
                break

        v_rr = 0.0
        for rank_idx, vid in enumerate(v_ids, start=1):
            if vid in rel_verses:
                v_rr = 1.0 / rank_idx
                break

        row = {
            "story_recall_at_1": 1.0 if any(x in rel_stories for x in s_ids[:1]) else 0.0,
            "story_recall_at_3": 1.0 if any(x in rel_stories for x in s_ids[:3]) else 0.0,
            "story_mrr": s_rr,
            "story_ndcg_at_3": _ndcg_at_k(s_ids, rel_stories, k=3),
            "verse_recall_at_1": 1.0 if any(x in rel_verses for x in v_ids[:1]) else 0.0,
            "verse_recall_at_3": 1.0 if any(x in rel_verses for x in v_ids[:3]) else 0.0,
            "verse_recall_at_5": 1.0 if any(x in rel_verses for x in v_ids[:5]) else 0.0,
            "verse_mrr": v_rr,
            "latency_ms": latency_ms,
        }
        buckets["all"].append(row)
        buckets[lang].append(row)

    summary: dict[str, Any] = {}
    for split, rows in buckets.items():
        if not rows:
            continue
        n = len(rows)
        summary[split] = {
            "count": n,
            **{
                metric: round(sum(r[metric] for r in rows) / n, 4)
                for metric in rows[0]
            },
        }
    return summary


def run_benchmark(prefer_transformer: bool = False) -> dict[str, Any]:
    corpus = load_and_validate_corpus()
    retriever = HybridRetriever(corpus, prefer_transformer=prefer_transformer)

    eval_path = PROJECT_ROOT / "evaluation" / "phase2_eval_queries.jsonl"
    queries = [
        json.loads(line)
        for line in eval_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    strategies: tuple[RetrievalStrategy, ...] = ("tfidf", "bm25", "dense", "hybrid_rrf")
    results = {
        "corpus_verses": corpus.report.verse_count,
        "corpus_stories": corpus.report.story_count,
        "eval_queries": len(queries),
        "semantic_backend": retriever.semantic_backend_name,
        "strategies": {
            strat: _evaluate_strategy(retriever, queries, strat)
            for strat in strategies
        },
    }

    out_path = PROJECT_ROOT / "evaluation" / "phase2_benchmark_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    report = run_benchmark(prefer_transformer=False)
    print(json.dumps(report, indent=2))

