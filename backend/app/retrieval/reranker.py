"""Runtime loader and scorer for the trained Phase 7 contrastive projection and pairwise reranker."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.app.core.config import CONFIG


class _DualProjRuntime(nn.Module):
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


class PairwiseRerankerMLP(nn.Module):
    """Lightweight neural reranker over retrieval fusion features."""

    def __init__(self, num_features: int = 6) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(num_features, 24),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(24, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


class TrainedContrastiveScorer:
    """Loads the trained Phase 7 contrastive projection checkpoint if present."""

    def __init__(
        self,
        story_texts: list[str],
        ckpt_path: Optional[Path] = None,
    ) -> None:
        path = ckpt_path or (
            CONFIG.data_dir.parent / "ml" / "checkpoints" / "contrastive_proj_v1.pt"
        )
        self.available = False
        self._model: Optional[_DualProjRuntime] = None
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._doc_embs: Optional[torch.Tensor] = None

        if not path.exists() or not story_texts:
            return
        payload = torch.load(path, map_location="cpu", weights_only=False)
        vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        vec.vocabulary_ = payload["vocabulary"]
        vec.idf_ = np.array(payload["idf"], dtype=np.float64)
        self._vectorizer = vec

        model = _DualProjRuntime(input_dim=payload["input_dim"])
        model.load_state_dict(payload["model_state"])
        model.eval()
        self._model = model

        doc_x = torch.tensor(vec.transform(story_texts).toarray(), dtype=torch.float32)
        with torch.no_grad():
            self._doc_embs = model(doc_x)
        self.available = True

    def score_all(self, query: str) -> list[float]:
        if not self.available or self._model is None or self._vectorizer is None or self._doc_embs is None:
            return [0.0] * 0
        qx = torch.tensor(self._vectorizer.transform([query]).toarray(), dtype=torch.float32)
        with torch.no_grad():
            q_emb = self._model(qx)
            sims = (q_emb @ self._doc_embs.T).squeeze(0).tolist()
        return [float(s) for s in sims]


class TrainedPairwiseReranker:
    """Loads the best trained pairwise MLP reranker checkpoint (prefers v2, falls back to v1)."""

    def __init__(self, ckpt_path: Optional[Path] = None) -> None:
        ckpt_dir = CONFIG.data_dir.parent / "ml" / "checkpoints"
        if ckpt_path is not None:
            path = ckpt_path
        elif (ckpt_dir / "reranker_v2.pt").exists():
            path = ckpt_dir / "reranker_v2.pt"
        else:
            path = ckpt_dir / "reranker_v1.pt"
        self.checkpoint_name = path.name
        self.available = False
        self._model: Optional[PairwiseRerankerMLP] = None
        if path.exists():
            payload = torch.load(path, map_location="cpu", weights_only=False)
            model = PairwiseRerankerMLP(num_features=payload.get("num_features", 6))
            model.load_state_dict(payload["model_state"])
            model.eval()
            self._model = model
            self.available = True

    def score_features(self, feature_rows: list[list[float]]) -> list[float]:
        if not self.available or self._model is None or not feature_rows:
            return [0.0] * len(feature_rows)
        x = torch.tensor(feature_rows, dtype=torch.float32)
        with torch.no_grad():
            scores = self._model(x).tolist()
        return [float(s) for s in scores]


def build_reranker_feature_row(
    bm25_rank: int,
    tfidf_rank: int,
    semantic_rank: int,
    theme_overlap_count: int,
    character_matched: bool,
    rrf_score: float,
    total_docs: int,
) -> list[float]:
    """Build normalized 6-D cross-retriever feature vector matching PairwiseRerankerMLP."""
    n = max(total_docs, 1)
    return [
        1.0 - ((bm25_rank - 1) / n),
        1.0 - ((tfidf_rank - 1) / n),
        1.0 - ((semantic_rank - 1) / n),
        min(theme_overlap_count / 3.0, 1.0),
        1.0 if character_matched else 0.0,
        rrf_score * 10.0,
    ]

