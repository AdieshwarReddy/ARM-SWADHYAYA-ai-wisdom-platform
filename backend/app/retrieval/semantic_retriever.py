"""Dense semantic retriever supporting Multilingual E5-Small (cached/HF) and offline LSA fallback."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

logger = logging.getLogger(__name__)


class DenseSemanticIndex:
    """Computes dense normalized vector similarity with HF E5-Small or offline SVD-LSA."""

    def __init__(
        self,
        documents: list[str],
        model_name: str = "intfloat/multilingual-e5-small",
        prefer_transformer: bool = False,
        cache_path: Optional[Path] = None,
    ) -> None:
        self.documents = documents
        self.model_name = model_name
        self.cache_path = cache_path
        self.backend_name = "tfidf_svd_lsa"
        self._tokenizer = None
        self._model = None
        self._tfidf: Optional[TfidfVectorizer] = None
        self._svd: Optional[TruncatedSVD] = None
        self._doc_matrix: Optional[np.ndarray] = None

        if not documents:
            return

        if prefer_transformer and self._try_init_transformer():
            self.backend_name = f"transformer:{model_name}"
            self._doc_matrix = self._load_or_encode_transformer_docs(documents)
        else:
            self._init_lsa_dense(documents)

    def _try_init_transformer(self) -> bool:
        """Load local cached HuggingFace encoder without triggering unintended downloads."""
        try:
            import torch
            from transformers import AutoModel, AutoTokenizer

            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name, local_files_only=True
            )
            self._model = AutoModel.from_pretrained(
                self.model_name, local_files_only=True
            )
            self._model.eval()
            self._torch = torch
            return True
        except Exception as exc:
            logger.info("Local HF model '%s' unavailable (%s); using offline LSA dense index.", self.model_name, type(exc).__name__)
            return False

    def _encode_transformer(self, texts: list[str], prefix: str) -> np.ndarray:
        assert self._tokenizer is not None and self._model is not None
        prefixed = [f"{prefix}{t}" for t in texts]
        inputs = self._tokenizer(
            prefixed,
            padding=True,
            truncation=True,
            max_length=256,
            return_tensors="pt",
        )
        with self._torch.no_grad():
            outputs = self._model(**inputs)
            mask = inputs["attention_mask"].unsqueeze(-1).expand(outputs.last_hidden_state.size()).float()
            summed = self._torch.sum(outputs.last_hidden_state * mask, dim=1)
            counts = self._torch.clamp(mask.sum(dim=1), min=1e-9)
            pooled = (summed / counts).cpu().numpy()
        return normalize(pooled, norm="l2")

    def _load_or_encode_transformer_docs(self, documents: list[str]) -> np.ndarray:
        if self.cache_path and self.cache_path.exists():
            data = np.load(self.cache_path, allow_pickle=False)
            if data["embeddings"].shape[0] == len(documents):
                return data["embeddings"]
        embs = self._encode_transformer(documents, prefix="passage: ")
        if self.cache_path:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(self.cache_path, embeddings=embs)
        return embs

    def _init_lsa_dense(self, documents: list[str]) -> None:
        self._tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        tfidf_mat = self._tfidf.fit_transform(documents)
        n_components = max(2, min(64, len(documents) - 1, tfidf_mat.shape[1] - 1))
        if n_components >= 2 and len(documents) >= 3:
            self._svd = TruncatedSVD(n_components=n_components, random_state=42)
            reduced = self._svd.fit_transform(tfidf_mat)
            self._doc_matrix = normalize(reduced, norm="l2")
        else:
            self._doc_matrix = normalize(tfidf_mat.toarray(), norm="l2")

    def score_all(self, query: str) -> list[float]:
        """Return cosine similarity against all indexed documents."""
        if not self.documents or self._doc_matrix is None:
            return []
        if self.backend_name.startswith("transformer:"):
            q_emb = self._encode_transformer([query], prefix="query: ")
        else:
            assert self._tfidf is not None
            q_tfidf = self._tfidf.transform([query])
            if self._svd is not None:
                q_emb = normalize(self._svd.transform(q_tfidf), norm="l2")
            else:
                q_emb = normalize(q_tfidf.toarray(), norm="l2")
        sims = cosine_similarity(q_emb, self._doc_matrix).flatten()
        return [float(x) for x in sims]

