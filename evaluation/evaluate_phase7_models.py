"""Independent held-out test evaluation comparing Phase 1-7 retrieval & reranking stages."""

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

from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.retrieval.phase1_retriever import _story_to_search_text
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.retrieval.reranker import (
    TrainedContrastiveScorer,
    TrainedPairwiseReranker,
    build_reranker_feature_row,
)
from backend.app.validation.corpus_validator import load_and_validate_corpus
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
)


def _ndcg_at_3(ranked_ids: list[str], gold_id: str) -> float:
    for idx, sid in enumerate(ranked_ids[:3], start=1):
        if sid == gold_id:
            return 1.0 / math.log2(idx + 1)
    return 0.0


def evaluate_held_out_test(seed: int = 42) -> dict[str, Any]:
    corpus = load_and_validate_corpus()
    retriever = HybridRetriever(corpus, prefer_transformer=False)
    story_ids = [s.story_id for s in corpus.stories]
    story_texts = [_story_to_search_text(s) for s in corpus.stories]

    contrastive = TrainedContrastiveScorer(story_texts)
    reranker = TrainedPairwiseReranker()

    recs = load_annotations(
        PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v1.jsonl"
    )
    splits = split_without_paraphrase_leakage(recs, seed=seed)
    test_recs = splits.test

    stages = ["tfidf", "bm25", "hybrid_rrf", "contrastive_trained", "hybrid_rrf_reranked"]
    buckets: dict[str, dict[str, list[dict[str, float]]]] = {
        st: {"all": [], "en": [], "te": [], "hi": []} for st in stages
    }

    for rec in test_recs:
        q = rec["user_query"]
        lang = rec["language"]
        gold = rec["positive_story_id"]
        analysis = analyze_query(q)

        # Stages 1-3 via HybridRetriever
        for st in ("tfidf", "bm25", "hybrid_rrf"):
            t0 = time.perf_counter()
            sigs = retriever.retrieve_stories_with_signals(
                analysis, strategy=st, top_k=len(story_ids)  # type: ignore[arg-type]
            )
            ms = (time.perf_counter() - t0) * 1000.0
            ranked = [s.retrieved.story.story_id for s in sigs]
            pos = ranked.index(gold) + 1
            row = {
                "r1": 1.0 if pos == 1 else 0.0,
                "r3": 1.0 if pos <= 3 else 0.0,
                "mrr": 1.0 / pos,
                "ndcg3": _ndcg_at_3(ranked, gold),
                "ms": ms,
            }
            buckets[st]["all"].append(row)
            buckets[st][lang].append(row)

        # Stage 4: Trained Contrastive Projection
        t0 = time.perf_counter()
        c_scores = contrastive.score_all(q) if contrastive.available else [0.0] * len(story_ids)
        ms_c = (time.perf_counter() - t0) * 1000.0
        c_ranked = [sid for sid, _ in sorted(zip(story_ids, c_scores), key=lambda x: x[1], reverse=True)]
        pos_c = c_ranked.index(gold) + 1
        row_c = {
            "r1": 1.0 if pos_c == 1 else 0.0,
            "r3": 1.0 if pos_c <= 3 else 0.0,
            "mrr": 1.0 / pos_c,
            "ndcg3": _ndcg_at_3(c_ranked, gold),
            "ms": ms_c,
        }
        buckets["contrastive_trained"]["all"].append(row_c)
        buckets["contrastive_trained"][lang].append(row_c)

        # Stage 5: Hybrid RRF + Trained PyTorch Pairwise Reranker
        t0 = time.perf_counter()
        sigs = retriever.retrieve_stories_with_signals(
            analysis, strategy="hybrid_rrf", top_k=len(story_ids)
        )
        n = max(len(sigs), 1)
        feat_rows = [
            build_reranker_feature_row(
                bm25_rank=sig.bm25_rank,
                tfidf_rank=sig.tfidf_rank,
                semantic_rank=sig.semantic_rank,
                theme_overlap_count=sig.theme_overlap_count,
                character_matched=sig.character_matched,
                rrf_score=sig.retrieved.score,
                total_docs=n,
            )
            for sig in sigs
        ]
        rr_scores = reranker.score_features(feat_rows) if reranker.available else [s.retrieved.score for s in sigs]
        ms_r = (time.perf_counter() - t0) * 1000.0
        r_ranked = [
            sig.retrieved.story.story_id
            for sig, _ in sorted(zip(sigs, rr_scores), key=lambda x: x[1], reverse=True)
        ]
        pos_r = r_ranked.index(gold) + 1
        row_r = {
            "r1": 1.0 if pos_r == 1 else 0.0,
            "r3": 1.0 if pos_r <= 3 else 0.0,
            "mrr": 1.0 / pos_r,
            "ndcg3": _ndcg_at_3(r_ranked, gold),
            "ms": ms_r,
        }
        buckets["hybrid_rrf_reranked"]["all"].append(row_r)
        buckets["hybrid_rrf_reranked"][lang].append(row_r)

    summary: dict[str, Any] = {
        "test_queries": len(test_recs),
        "test_groups": sorted({r["paraphrase_group_id"] for r in test_recs}),
        "contrastive_ckpt_loaded": contrastive.available,
        "reranker_ckpt_loaded": reranker.available,
        "stages": {},
    }
    for st in stages:
        summary["stages"][st] = {}
        for split_name, rows in buckets[st].items():
            cnt = len(rows)
            summary["stages"][st][split_name] = {
                "count": cnt,
                "recall_at_1": round(sum(r["r1"] for r in rows) / cnt, 4),
                "recall_at_3": round(sum(r["r3"] for r in rows) / cnt, 4),
                "mrr": round(sum(r["mrr"] for r in rows) / cnt, 4),
                "ndcg_at_3": round(sum(r["ndcg3"] for r in rows) / cnt, 4),
                "latency_ms": round(sum(r["ms"] for r in rows) / cnt, 2),
            }

    out_path = PROJECT_ROOT / "ml" / "experiments" / "phase7_test_evaluation.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(evaluate_held_out_test(), indent=2))

