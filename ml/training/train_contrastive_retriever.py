"""Train a PyTorch contrastive bi-encoder projection model with InfoNCE loss and hard negatives."""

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
import torch.nn.functional as F
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.app.retrieval.phase1_retriever import _story_to_search_text
from backend.app.validation.corpus_validator import load_and_validate_corpus
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
)


class DualMetricProjectionNet(nn.Module):
    """Learns a shared 64-D L2-normalized semantic projection over multilingual n-gram features."""

    def __init__(self, input_dim: int, hidden_dim: int = 128, out_dim: int = 64) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(0.15),
            nn.Linear(hidden_dim, out_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.net(x), p=2, dim=-1)


def _set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def _eval_split(
    model: DualMetricProjectionNet,
    q_feats: torch.Tensor,
    doc_feats: torch.Tensor,
    target_indices: list[int],
    temperature: float,
) -> dict[str, float]:
    model.eval()
    with torch.no_grad():
        q_emb = model(q_feats)
        d_emb = model(doc_feats)
        logits = (q_emb @ d_emb.T) / temperature
        targets = torch.tensor(target_indices, dtype=torch.long)
        loss = float(F.cross_entropy(logits, targets).item())
        ranked = torch.argsort(logits, dim=-1, descending=True).tolist()

    r1, r3, rr_sum = 0, 0, 0.0
    for row_ranks, gold_idx in zip(ranked, target_indices):
        pos = row_ranks.index(gold_idx) + 1
        if pos == 1:
            r1 += 1
        if pos <= 3:
            r3 += 1
        rr_sum += 1.0 / pos
    n = max(len(target_indices), 1)
    return {
        "loss": round(loss, 4),
        "recall_at_1": round(r1 / n, 4),
        "recall_at_3": round(r3 / n, 4),
        "mrr": round(rr_sum / n, 4),
    }


def train_contrastive_projection(
    seed: int = 42,
    epochs: int = 35,
    lr: float = 3e-3,
    temperature: float = 0.12,
    weight_decay: float = 1e-2,
) -> dict[str, Any]:
    """Train contrastive retriever strictly on train split, select best checkpoint on val split."""
    started = time.perf_counter()
    _set_seed(seed)

    corpus = load_and_validate_corpus()
    annotations = load_annotations(
        PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v1.jsonl"
    )
    splits = split_without_paraphrase_leakage(annotations, seed=seed)

    story_ids = [s.story_id for s in corpus.stories]
    story_idx = {sid: i for i, sid in enumerate(story_ids)}
    story_texts = [_story_to_search_text(s) for s in corpus.stories]

    # Fit vectorizer strictly on corpus texts + TRAIN queries only (zero val/test leakage).
    train_texts = [r["user_query"] for r in splits.train]
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=3072)
    vectorizer.fit(story_texts + train_texts)

    doc_feats = torch.tensor(vectorizer.transform(story_texts).toarray(), dtype=torch.float32)
    train_feats = torch.tensor(vectorizer.transform(train_texts).toarray(), dtype=torch.float32)
    val_feats = torch.tensor(
        vectorizer.transform([r["user_query"] for r in splits.val]).toarray(),
        dtype=torch.float32,
    )

    train_targets = [story_idx[r["positive_story_id"]] for r in splits.train]
    val_targets = [story_idx[r["positive_story_id"]] for r in splits.val]

    model = DualMetricProjectionNet(input_dim=doc_feats.shape[1], hidden_dim=128, out_dim=64)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    ckpt_dir = PROJECT_ROOT / "ml" / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = ckpt_dir / "contrastive_proj_v1.pt"

    history: list[dict[str, float]] = []
    best_val_mrr = -1.0
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        model.train()
        perm = torch.randperm(len(splits.train))
        batch_size = 18
        epoch_loss = 0.0
        steps = 0

        for start in range(0, len(splits.train), batch_size):
            batch_idx = perm[start : start + batch_size]
            xb = train_feats[batch_idx]
            yb = torch.tensor([train_targets[i] for i in batch_idx.tolist()], dtype=torch.long)

            optimizer.zero_grad()
            q_emb = model(xb)
            d_emb = model(doc_feats)
            logits = (q_emb @ d_emb.T) / temperature
            loss = F.cross_entropy(logits, yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()

            epoch_loss += float(loss.item())
            steps += 1

        scheduler.step()
        val_metrics = _eval_split(model, val_feats, doc_feats, val_targets, temperature)
        train_metrics = _eval_split(model, train_feats, doc_feats, train_targets, temperature)
        row = {
            "epoch": epoch,
            "train_loss": round(epoch_loss / max(steps, 1), 4),
            "train_mrr": train_metrics["mrr"],
            "val_loss": val_metrics["loss"],
            "val_recall_at_1": val_metrics["recall_at_1"],
            "val_mrr": val_metrics["mrr"],
        }
        history.append(row)

        if val_metrics["mrr"] > best_val_mrr:
            best_val_mrr = val_metrics["mrr"]
            best_epoch = epoch
            torch.save(
                {
                    "model_state": model.state_dict(),
                    "input_dim": doc_feats.shape[1],
                    "story_ids": story_ids,
                    "vocabulary": vectorizer.vocabulary_,
                    "idf": vectorizer.idf_.tolist(),
                    "temperature": temperature,
                    "seed": seed,
                    "best_epoch": best_epoch,
                },
                ckpt_path,
            )

    duration_sec = round(time.perf_counter() - started, 2)
    report = {
        "model_name": "DualMetricProjectionNet-InfoNCE-v1",
        "dataset_version": "retrieval_annotations_v1",
        "seed": seed,
        "hyperparameters": {
            "epochs": epochs,
            "lr": lr,
            "weight_decay": weight_decay,
            "temperature": temperature,
            "batch_size": 18,
            "hidden_dim": 128,
            "out_dim": 64,
        },
        "splits": {
            "train": len(splits.train),
            "val": len(splits.val),
            "test": len(splits.test),
        },
        "hardware": "CPU (torch 2.14.1+cpu)",
        "duration_sec": duration_sec,
        "best_epoch": best_epoch,
        "best_val_mrr": best_val_mrr,
        "checkpoint_path": str(ckpt_path.relative_to(PROJECT_ROOT)),
        "curves": history,
    }
    exp_dir = PROJECT_ROOT / "ml" / "experiments"
    exp_dir.mkdir(parents=True, exist_ok=True)
    (exp_dir / "contrastive_training_log.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    res = train_contrastive_projection()
    print(
        f"Contrastive training finished in {res['duration_sec']}s | "
        f"Best Epoch={res['best_epoch']} | Best Val MRR={res['best_val_mrr']}"
    )

