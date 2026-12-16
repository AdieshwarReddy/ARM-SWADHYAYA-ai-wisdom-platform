"""Train PairwiseRerankerMLP-v2 on v2 annotations (preserving reranker_v1.pt baseline)."""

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


def _extract_pair_features_and_traps(
    retriever: HybridRetriever,
    query: str,
    positive_sid: str,
) -> tuple[dict[str, list[float]], list[str]]:
    """Compute normalized 6-D feature vectors + mine up to 2 BM25 zero-overlap distractor IDs."""
    analysis = analyze_query(query)
    sigs = retriever.retrieve_stories_with_signals(
        analysis, strategy="hybrid_rrf", top_k=len(retriever.corpus.stories)
    )
    n = max(len(sigs), 1)
    feats: dict[str, list[float]] = {}
    bm25_traps: list[tuple[int, str]] = []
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
        if sid != positive_sid and sig.bm25_rank <= 5 and sig.tfidf_rank <= 5 and sig.theme_overlap_count == 0:
            bm25_traps.append((sig.bm25_rank, sid))
    rrf_distractors = [
        sig.retrieved.story.story_id
        for sig in sigs[:5]
        if sig.retrieved.story.story_id != positive_sid
    ][:2]
    return feats, rrf_distractors


def train_pairwise_reranker_v2(
    seed: int = 42,
    epochs: int = 80,
    lr: float = 8e-3,
    margin: float = 0.25,
) -> dict[str, Any]:
    started = time.perf_counter()
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    corpus = load_and_validate_corpus()
    retriever = HybridRetriever(corpus, prefer_transformer=False)
    ann_path = PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v2.jsonl"
    annotations = load_annotations(ann_path)
    splits = split_without_paraphrase_leakage(annotations, seed=seed)

    train_pos, train_neg = [], []
    mined_trap_count = 0
    for rec in splits.train:
        pos_sid = rec["positive_story_id"]
        f_map, traps = _extract_pair_features_and_traps(
            retriever, rec["user_query"], pos_sid
        )
        pos_vec = f_map[pos_sid]
        neg_ids = list(dict.fromkeys([*rec["hard_negative_story_ids"], *traps]))
        for nid in neg_ids:
            if nid in f_map and nid != pos_sid:
                train_pos.append(pos_vec)
                train_neg.append(f_map[nid])
                if nid in traps and nid not in rec["hard_negative_story_ids"]:
                    mined_trap_count += 1

    val_cache = []
    val_pos, val_neg = [], []
    for rec in splits.val:
        analysis_v = analyze_query(rec["user_query"])
        sigs_v = retriever.retrieve_stories_with_signals(
            analysis_v, strategy="hybrid_rrf", top_k=len(corpus.stories)
        )
        n_v = max(len(sigs_v), 1)
        fmap_v: dict[str, list[float]] = {}
        rows_v = []
        for sig in sigs_v:
            sid_v = sig.retrieved.story.story_id
            vec_v = build_reranker_feature_row(
                bm25_rank=sig.bm25_rank,
                tfidf_rank=sig.tfidf_rank,
                semantic_rank=sig.semantic_rank,
                theme_overlap_count=sig.theme_overlap_count,
                character_matched=sig.character_matched,
                rrf_score=sig.retrieved.score,
                total_docs=n_v,
            )
            fmap_v[sid_v] = vec_v
            rows_v.append((sid_v, sig.retrieved.score, vec_v))
        pos_sid_v = rec["positive_story_id"]
        rrf_traps_v = [r[0] for r in rows_v[:5] if r[0] != pos_sid_v][:2]
        for nid_v in dict.fromkeys([*rec["hard_negative_story_ids"], *rrf_traps_v]):
            if nid_v in fmap_v and nid_v != pos_sid_v:
                val_pos.append(fmap_v[pos_sid_v])
                val_neg.append(fmap_v[nid_v])
        val_cache.append((pos_sid_v, rows_v))

    x_pos = torch.tensor(train_pos, dtype=torch.float32)
    x_neg = torch.tensor(train_neg, dtype=torch.float32)
    y_ones = torch.ones(len(train_pos), dtype=torch.float32)
    vx_pos = torch.tensor(val_pos, dtype=torch.float32)
    vx_neg = torch.tensor(val_neg, dtype=torch.float32)
    vy_ones = torch.ones(len(val_pos), dtype=torch.float32)

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    model = PairwiseRerankerMLP(num_features=6)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    loss_fn = nn.MarginRankingLoss(margin=margin)

    ckpt_dir = PROJECT_ROOT / "ml" / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = ckpt_dir / "reranker_v2.pt"

    history: list[dict[str, float]] = []
    best_val_loss = float("inf")
    best_val_mrr = 0.0
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        model.train()
        optimizer.zero_grad()
        s_pos = model(x_pos)
        s_neg = model(x_neg)
        loss = loss_fn(s_pos, s_neg, y_ones)
        loss.backward()
        optimizer.step()
        scheduler.step()

        model.eval()
        val_r1, val_mrr = 0, 0.0
        with torch.no_grad():
            val_loss = float(loss_fn(model(vx_pos), model(vx_neg), vy_ones).item())
            for gold_sid, rows_v in val_cache:
                fx = torch.tensor([row[2] for row in rows_v], dtype=torch.float32)
                preds = model(fx).tolist()
                ranked = [
                    row[0]
                    for row, pred in sorted(
                        zip(rows_v, preds),
                        key=lambda item: item[0][1] + 0.09 * float(torch.sigmoid(torch.tensor(item[1])).item()),
                        reverse=True,
                    )
                ]
                pos = ranked.index(gold_sid) + 1
                if pos == 1:
                    val_r1 += 1
                val_mrr += 1.0 / pos
        n_val = max(len(val_cache), 1)
        row = {
            "epoch": epoch,
            "train_margin_loss": round(float(loss.item()), 4),
            "val_margin_loss": round(val_loss, 4),
            "val_recall_at_1": round(val_r1 / n_val, 4),
            "val_mrr": round(val_mrr / n_val, 4),
        }
        history.append(row)
        if row["val_margin_loss"] <= best_val_loss:
            best_val_loss = row["val_margin_loss"]
            best_val_mrr = row["val_mrr"]
            best_epoch = epoch
            torch.save(
                {
                    "model_state": model.state_dict(),
                    "num_features": 6,
                    "seed": seed,
                    "dataset": "retrieval_annotations_v2",
                    "hard_negative_traps_mined": mined_trap_count,
                },
                ckpt_path,
            )

    duration_sec = round(time.perf_counter() - started, 2)
    report = {
        "model_name": "PairwiseRerankerMLP-v2",
        "dataset": "retrieval_annotations_v2.jsonl (378 queries / 42 groups)",
        "seed": seed,
        "hyperparameters": {
            "epochs": epochs,
            "lr": lr,
            "margin": margin,
            "train_pairs": len(train_pos),
            "mined_bm25_trap_pairs": mined_trap_count,
        },
        "hardware": "CPU (torch)",
        "duration_sec": duration_sec,
        "best_epoch": best_epoch,
        "best_val_mrr": best_val_mrr,
        "checkpoint_path": str(ckpt_path.relative_to(PROJECT_ROOT)),
        "curves": history,
    }
    log_path = PROJECT_ROOT / "ml" / "experiments" / "reranker_v2_training_log.json"
    log_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(train_pairwise_reranker_v2(), indent=2))
