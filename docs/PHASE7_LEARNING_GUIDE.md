# ADHI TATTVA — Phase 7 Technical Learning & Interview Guide

## 1. What We Built in Phase 7

1. **Leakage-Free Multilingual Annotation Dataset (`ml/training/build_annotations.py`, `dataset_splitter.py`):** 306 reviewed queries (102 EN, 102 TE, 102 HI) across 34 `paraphrase_group_id`s with mined hard negatives, partitioned strictly by group into Train (189), Val (54), and Held-Out Test (63).
2. **Experiment 1 — From-Scratch Contrastive Projection (`train_contrastive_retriever.py`):** Trained a PyTorch `DualMetricProjectionNet` with InfoNCE loss (`tau=0.12`, AdamW, Cosine LR, seed=42) on CPU (`4.87s`). Honesty check: scored `0.4742` Val MRR and `0.3346` Test MRR on unseen problem groups—demonstrating why from-scratch projections underfit/overfit on small datasets compared to pretrained multilingual transformers (`train_e5_contrastive_hf.py`).
3. **Experiment 2 — Pairwise Neural Reranker (`train_reranker.py`, `reranker.py`):** Trained `PairwiseRerankerMLP` with `MarginRankingLoss(margin=0.25)` over 6 retrieval signals (`6.68s` on CPU, `0.9055` Val MRR), improving Hybrid RRF on 63 unseen test queries from `0.9132` MRR (`0.8413` R@1) to **`0.9163` MRR (`0.8571` R@1)** in `9.19 ms`, and lifting unseen Hindi R@1 (`0.8095` vs `0.7619` lexical baselines).

## 2. Interview Talking Points

- **Why group by `paraphrase_group_id` before splitting?** If two paraphrases of *"interview fear"* land in `train` and `test`, the test score measures memorization rather than generalization. Grouping by situation forces `test` to evaluate genuinely unseen user problems.
- **How do you explain a negative experiment (`contrastive_trained`) honestly in an interview?** Show the exact `0.3346` held-out MRR, diagnose the root cause (189 training queries cannot learn unseen cross-lingual semantics from random weights), and explain how the pairwise feature reranker improved RRF fusion (`0.9163` MRR) while `train_e5_contrastive_hf.py` prepares pretrained E5 fine-tuning when GPU is available.

