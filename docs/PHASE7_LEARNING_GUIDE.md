# ADHI TATTVA — Phase 7 Technical Learning & Interview Guide

## 1. What We Built in Phase 7

1. **Leakage-Free Multilingual Annotation Dataset (`ml/training/build_annotations.py`, `dataset_splitter.py`):** 234 reviewed queries (78 EN, 78 TE, 78 HI) across 26 `paraphrase_group_id`s with mined hard negatives, partitioned strictly by group into Train (135), Val (45), and Held-Out Test (54).
2. **Experiment 1 — From-Scratch Contrastive Projection (`train_contrastive_retriever.py`):** Trained a PyTorch `DualMetricProjectionNet` with InfoNCE loss (`tau=0.12`, AdamW, Cosine LR, seed=42) on CPU (`14.03s`). Honesty check: scored `0.3764` Val MRR and `0.2444` Test MRR on unseen problem groups—demonstrating why from-scratch projections underfit/overfit on small datasets compared to pretrained multilingual transformers (`train_e5_contrastive_hf.py`).
3. **Experiment 2 — Pairwise Neural Reranker (`train_reranker.py`, `reranker.py`):** Trained `PairwiseRerankerMLP` with `MarginRankingLoss(margin=0.25)` over 6 retrieval signals (`13.21s` on CPU), improving Hybrid RRF on 54 unseen test queries from `0.9080` MRR (`0.8333` R@1) to **`0.9471` MRR (`0.9074` R@1)** in `21.35 ms`.

## 2. Interview Talking Points

- **Why group by `paraphrase_group_id` before splitting?** If two paraphrases of *"interview fear"* land in `train` and `test`, the test score measures memorization rather than generalization. Grouping by situation forces `test` to evaluate genuinely unseen user problems.
- **How do you explain a negative experiment (`contrastive_trained`) honestly in an interview?** Show the exact `0.2444` held-out MRR, diagnose the root cause (135 training queries cannot learn unseen cross-lingual semantics from random weights), and explain how the pairwise feature reranker solved the fusion problem (`0.9471` MRR) while `train_e5_contrastive_hf.py` prepares pretrained E5 fine-tuning when GPU is available.

