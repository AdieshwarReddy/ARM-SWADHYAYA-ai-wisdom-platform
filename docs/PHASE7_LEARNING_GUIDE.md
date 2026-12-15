# ADHI TATTVA — Phase 7 Technical Learning & Interview Guide

## 1. What We Built in Phase 7

1. **Leakage-Free Multilingual Annotation Dataset (`ml/training/build_annotations.py`, `dataset_splitter.py`):** 216 reviewed queries (72 EN, 72 TE, 72 HI) across 24 `paraphrase_group_id`s with mined hard negatives, partitioned strictly by group into Train (135), Val (36), and Held-Out Test (45).
2. **Experiment 1 — From-Scratch Contrastive Projection (`train_contrastive_retriever.py`):** Trained a PyTorch `DualMetricProjectionNet` with InfoNCE loss (`tau=0.12`, AdamW, Cosine LR, seed=42) on CPU (`12.85s`). Honesty check: scored `0.3203` Val MRR and `0.3292` Test MRR on unseen problem groups—demonstrating why from-scratch projections underfit/overfit on small datasets compared to pretrained multilingual transformers (`train_e5_contrastive_hf.py`).
3. **Experiment 2 — Pairwise Neural Reranker (`train_reranker.py`, `reranker.py`):** Trained `PairwiseRerankerMLP` with `MarginRankingLoss(margin=0.25)` over 6 retrieval signals (`13.51s` on CPU), improving Hybrid RRF on unseen test groups from `0.9111` MRR (`0.8444` R@1) to **`0.9476` MRR (`0.9111` R@1)** in `18.08 ms`.

## 2. Interview Talking Points

- **Why group by `paraphrase_group_id` before splitting?** If two paraphrases of *"interview fear"* land in `train` and `test`, the test score measures memorization rather than generalization. Grouping by situation forces `test` to evaluate genuinely unseen user problems.
- **How do you explain a negative experiment (`contrastive_trained`) honestly in an interview?** Show the exact `0.3292` held-out MRR, diagnose the root cause (135 training queries cannot learn unseen cross-lingual semantics from random weights), and explain how the pairwise feature reranker solved the fusion problem (`0.9476` MRR) while `train_e5_contrastive_hf.py` prepares pretrained E5 fine-tuning when GPU is available.

