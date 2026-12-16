"""Reproducible Hugging Face InfoNCE Fine-Tuning Script for intfloat/multilingual-e5-small.

Designed for free Google Colab / Kaggle T4 GPU (or cached local weights) using the
exact leakage-free train/val/test partitions from dataset_splitter.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

import torch
import torch.nn.functional as F
from transformers import AutoModel, AutoTokenizer

from backend.app.retrieval.phase1_retriever import _story_to_search_text
from backend.app.validation.corpus_validator import load_and_validate_corpus
from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
)


def mean_pool_l2(outputs, attention_mask: torch.Tensor) -> torch.Tensor:
    mask = attention_mask.unsqueeze(-1).expand(outputs.last_hidden_state.size()).float()
    pooled = torch.sum(outputs.last_hidden_state * mask, dim=1) / torch.clamp(mask.sum(dim=1), min=1e-9)
    return F.normalize(pooled, p=2, dim=-1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune multilingual-e5-small with InfoNCE + hard negatives.")
    parser.add_argument("--model", default="intfloat/multilingual-e5-small")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--annotations",
        default="data/annotations/retrieval_annotations_v2.jsonl",
        help="Path to reviewed EN/TE/HI JSONL annotations",
    )
    parser.add_argument("--out-dir", default="ml/checkpoints/e5_small_finetuned")
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    corpus = load_and_validate_corpus()
    story_map = {s.story_id: _story_to_search_text(s)[:600] for s in corpus.stories}
    recs = load_annotations(PROJECT_ROOT / args.annotations)
    splits = split_without_paraphrase_leakage(recs, seed=args.seed)

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModel.from_pretrained(args.model).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)

    story_ids = sorted(story_map)
    passage_texts = [f"passage: {story_map[sid]}" for sid in story_ids]
    out_path = PROJECT_ROOT / args.out_dir
    out_path.mkdir(parents=True, exist_ok=True)
    best_val_mrr = -1.0

    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        for rec in splits.train:
            q_text = f"query: {rec['user_query']}"
            pos_text = f"passage: {story_map[rec['positive_story_id']]}"
            neg_ids = rec.get("hard_negative_story_ids", [])
            neg_texts = [f"passage: {story_map[nid]}" for nid in neg_ids if nid in story_map]

            q_tok = tokenizer([q_text], padding=True, truncation=True, max_length=128, return_tensors="pt").to(device)
            p_tok = tokenizer([pos_text, *neg_texts], padding=True, truncation=True, max_length=256, return_tensors="pt").to(device)

            optimizer.zero_grad()
            q_emb = mean_pool_l2(model(**q_tok), q_tok["attention_mask"])
            p_emb = mean_pool_l2(model(**p_tok), p_tok["attention_mask"])
            logits = (q_emb @ p_emb.T) / 0.05
            loss = F.cross_entropy(logits, torch.zeros(1, dtype=torch.long, device=device))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += float(loss.item())

        # Validation MRR check on strictly unseen val paraphrase groups
        model.eval()
        with torch.no_grad():
            p_tok = tokenizer(passage_texts, padding=True, truncation=True, max_length=256, return_tensors="pt").to(device)
            p_all = mean_pool_l2(model(**p_tok), p_tok["attention_mask"])
            val_mrr = 0.0
            for vrec in splits.val:
                vq = tokenizer([f"query: {vrec['user_query']}"], padding=True, truncation=True, max_length=128, return_tensors="pt").to(device)
                qv = mean_pool_l2(model(**vq), vq["attention_mask"])
                scores = (qv @ p_all.T).squeeze(0).tolist()
                ranked = [sid for sid, _ in sorted(zip(story_ids, scores), key=lambda x: x[1], reverse=True)]
                val_mrr += 1.0 / (ranked.index(vrec["positive_story_id"]) + 1)
            val_mrr /= max(len(splits.val), 1)
        print(f"Epoch {epoch}/{args.epochs} avg_loss={total_loss / len(splits.train):.4f} val_mrr={val_mrr:.4f}")
        if val_mrr >= best_val_mrr:
            best_val_mrr = val_mrr
            model.save_pretrained(out_path)
            tokenizer.save_pretrained(out_path)
    print(f"Saved best E5 checkpoint (val_mrr={best_val_mrr:.4f}) to {out_path}")


if __name__ == "__main__":
    main()

