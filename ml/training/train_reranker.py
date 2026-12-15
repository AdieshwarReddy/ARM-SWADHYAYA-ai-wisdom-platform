"""Train a PyTorch pairwise MLP reranker with MarginRankingLoss on hard negatives."""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

import numpy as np
import torch
import torch.nn as nn

from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.retrieval.reranker import (
    PairwiseRerankerMLP,
    build_reranker_feature_row,
)
from backend.app.validation.corpus_validator import load_and_validate_corpus
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
)


def _extract_pair_features(
    retriever: HybridRetriever,
    query: str,
) -> dict[str, list[float]]:
    """Compute normalized 6-D feature vector per story_id for a query."""
    analysis = analyze_query(query)
    sigs = retriever.retrieve_stories_with_signals(
        analysis, strategy="hybrid_rrf", top_k=len(retriever.corpus.stories)
    )
    n = max(len(sigs), 1)
    feats: dict[str, list[float]] = {}
    for sig in sigs:
        sid = sig.retrieved.story.story_id
        feats[sid] = build_reranker_feature_row(
            bm25_rank=sig.bm25_rank,
            tfidf_rank=sig.tfidf_rank,
            semantic_rank=sig.semantic_rank,
            theme_overlap_count=sig.theme_overlap_count,
            character_matched=sig.character_matched,
            rrf_score=sig.retrieved.score,
            total_docs=n,
        )
    return feats


def train_pairwise_reranker(
    seed: int = 42,
    epochs: int = 30,
    lr: float = 5e-3,
    margin: float = 0.25,
) -> dict[str, Any]:
    started = time.perf_counter()
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    corpus = load_and_validate_corpus()
    retriever = HybridRetriever(corpus, prefer_transformer=False)
    annotations = load_annotations(
        PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v1.jsonl"
    )
    splits = split_without_paraphrase_leakage(annotations, seed=seed)

    # Precompute pairwise (positive, hard_negative) vectors for train & val splits.
    train_pos, train_neg = [], []
    for rec in splits.train:
        f_map = _extract_pair_features(retriever, rec["user_query"])
        pos_vec = f_map[rec["positive_story_id"]]
        for nid in rec["hard_negative_story_ids"]:
            if nid in f_map:
                train_pos.append(pos_vec)
                train_neg.append(f_map[nid])

    val_cache = [
        (rec["positive_story_id"], _extract_pair_features(retriever, rec["user_query"]))
        for rec in splits.val
    ]

    x_pos = torch.tensor(train_pos, dtype=torch.float32)
    x_neg = torch.tensor(train_neg, dtype=torch.float32)
    y_ones = torch.ones(len(train_pos), dtype=torch.float32)

    model = PairwiseRerankerMLP(num_features=6)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    loss_fn = nn.MarginRankingLoss(margin=margin)

    ckpt_dir = PROJECT_ROOT / "ml" / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = ckpt_dir / "reranker_v1.pt"

    history: list[dict[str, float]] = []
    best_val_mrr = -1.0
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        model.train()
        optimizer.zero_grad()
        s_pos = model(x_pos)
        s_neg = model(x_neg)
        loss = loss_fn(s_pos, s_neg, y_ones)
        loss.backward()
        optimizer.step()

        model.eval()
        val_r1, val_mrr = 0, 0.0
        with torch.no_grad():
            for gold_sid, f_map in val_cache:
                sids = list(f_map.keys())
                fx = torch.tensor([f_map[s] for s in sids], dtype=torch.float32)
                preds = model(fx).tolist()
                ranked = [s for s, _ in sorted(zip(sids, preds), key=lambda x: x[1], reverse=True)]
                pos = ranked.index(gold_sid) + 1
                if pos == 1:
                    val_r1 += 1
                val_mrr += 1.0 / pos
        n_val = max(len(val_cache), 1)
        row = {
            "epoch": epoch,
            "train_margin_loss": round(float(loss.item()), 4),
            "val_recall_at_1": round(val_r1 / n_val, 4),
            "val_mrr": round(val_mrr / n_val, 4),
        }
        history.append(row)
        if row["val_mrr"] >= best_val_mrr:
            best_val_mrr = row["val_mrr"]
            best_epoch = epoch
            torch.save(
                {"model_state": model.state_dict(), "num_features": 6, "seed": seed},
                ckpt_path,
            )

    duration_sec = round(time.perf_counter() - started, 2)
    report = {
        "model_name": "PairwiseRerankerMLP-v1",
        "seed": seed,
        "hyperparameters": {"epochs": epochs, "lr": lr, "margin": margin, "train_pairs": len(train_pos)},
        "hardware": "CPU (torch 2.14.1+cpu)",
        "duration_sec": duration_sec,
        "best_epoch": best_epoch,
        "best_val_mrr": best_val_mrr,
        "checkpoint_path": str(ckpt_path.relative_to(PROJECT_ROOT)),
        "curves": history,
    }
    exp_dir = PROJECT_ROOT / "ml" / "experiments"
    exp_dir.mkdir(parents=True, exist_ok=True)
    (exp_dir / "reranker_training_log.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    res = train_pairwise_reranker()
    print(
        f"Reranker training finished in {res['duration_sec']}s | "
        f"Best Epoch={res['best_epoch']} | Best Val MRR={res['best_val_mrr']}"
    )

