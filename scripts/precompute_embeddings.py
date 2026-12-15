"""Optional helper to download and precompute Multilingual E5-Small embeddings locally."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

import numpy as np
import torch
from sklearn.preprocessing import normalize
from transformers import AutoModel, AutoTokenizer

from backend.app.retrieval.phase1_retriever import (
    _story_to_search_text,
    _verse_to_search_text,
)
from backend.app.validation.corpus_validator import load_and_validate_corpus


def main() -> None:
    parser = argparse.ArgumentParser(description="Precompute dense embeddings for ADHI TATTVA corpus.")
    parser.add_argument("--model", default="intfloat/multilingual-e5-small")
    args = parser.parse_args()

    corpus = load_and_validate_corpus()
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModel.from_pretrained(args.model)
    model.eval()

    def encode(texts: list[str]) -> np.ndarray:
        prefixed = [f"passage: {t}" for t in texts]
        inputs = tokenizer(prefixed, padding=True, truncation=True, max_length=256, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
            mask = inputs["attention_mask"].unsqueeze(-1).expand(outputs.last_hidden_state.size()).float()
            pooled = (torch.sum(outputs.last_hidden_state * mask, dim=1) / torch.clamp(mask.sum(dim=1), min=1e-9)).cpu().numpy()
        return normalize(pooled, norm="l2")

    out_dir = PROJECT_ROOT / "ml" / "embeddings"
    out_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_dir / "story_e5_small.npz", embeddings=encode([_story_to_search_text(s) for s in corpus.stories]))
    np.savez_compressed(out_dir / "verse_e5_small.npz", embeddings=encode([_verse_to_search_text(v) for v in corpus.verses]))
    print("Saved precomputed embeddings to", out_dir)


if __name__ == "__main__":
    main()

