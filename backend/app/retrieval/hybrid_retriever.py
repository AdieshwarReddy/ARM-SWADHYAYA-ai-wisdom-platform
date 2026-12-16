"""Hybrid BM25 + TF-IDF + Dense Semantic + Theme/Character Reciprocal Rank Fusion retriever."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.app.core.config import CONFIG
from backend.app.database.schemas import (
    RetrievedStory,
    RetrievedVerse,
    StoryRecord,
    VerseRecord,
)
from backend.app.retrieval.bm25_retriever import OkapiBM25Index
from backend.app.retrieval.phase1_retriever import (
    _story_to_search_text,
    _verse_to_search_text,
)
from backend.app.retrieval.query_understanding import QueryAnalysis
from backend.app.retrieval.reranker import (
    TrainedPairwiseReranker,
    build_reranker_feature_row,
)
from backend.app.retrieval.semantic_retriever import DenseSemanticIndex
from backend.app.validation.corpus_validator import VerifiedCorpus

RetrievalStrategy = Literal["tfidf", "bm25", "dense", "hybrid_rrf", "hybrid_rrf_reranked"]


@dataclass(frozen=True)
class RankedStorySignal:
    """Detailed ranking metadata for explainability and evaluation."""

    retrieved: RetrievedStory
    bm25_rank: int
    tfidf_rank: int
    semantic_rank: int
    theme_overlap_count: int
    character_matched: bool


def _ranks_from_scores(scores: list[float]) -> list[int]:
    """Convert raw descending scores into 1-based dense ranks."""
    indexed = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)
    ranks = [len(scores)] * len(scores)
    for rank_pos, (doc_idx, _) in enumerate(indexed, start=1):
        ranks[doc_idx] = rank_pos
    return ranks


def _rrf_fuse(
    rank_lists: list[tuple[list[int], float]],
    rrf_k: int = 60,
) -> list[float]:
    """Compute weighted Reciprocal Rank Fusion score for each document."""
    if not rank_lists:
        return []
    n_docs = len(rank_lists[0][0])
    fused = [0.0] * n_docs
    for ranks, weight in rank_lists:
        for idx, r in enumerate(ranks):
            fused[idx] += weight / (rrf_k + r)
    return fused


_MAHAKAVYA_WORKS = {
    "Raghuvamsha",
    "Kumarasambhava",
    "Kiratarjuniya",
    "Shishupala Vadha",
    "Naishadha Charita",
}


def _matches_work_filter(work_name: str, work_category: str | None, work_filter: str) -> bool:
    if work_filter == "all":
        return True
    if work_filter == "Pancha Mahakavyas":
        return work_category == "classical_mahakavya" or work_name in _MAHAKAVYA_WORKS
    return work_name == work_filter


class HybridRetriever:
    """Phase 2 retrieval engine supporting TF-IDF, BM25, Dense, and Hybrid RRF."""

    def __init__(
        self,
        corpus: VerifiedCorpus,
        prefer_transformer: bool = False,
        embeddings_dir: Optional[Path] = None,
        reranker_ckpt_path: Optional[Path] = None,
    ) -> None:
        self.corpus = corpus
        emb_dir = embeddings_dir or (CONFIG.data_dir.parent / "ml" / "embeddings")
        self._reranker = TrainedPairwiseReranker(ckpt_path=reranker_ckpt_path)

        self._story_docs = [_story_to_search_text(s) for s in corpus.stories]
        self._verse_docs = [_verse_to_search_text(v) for v in corpus.verses]

        # Story indexes
        self._story_bm25 = OkapiBM25Index(self._story_docs)
        self._story_tfidf_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self._story_tfidf_mat = (
            self._story_tfidf_vec.fit_transform(self._story_docs)
            if self._story_docs
            else None
        )
        self._story_dense = DenseSemanticIndex(
            self._story_docs,
            prefer_transformer=prefer_transformer,
            cache_path=emb_dir / "story_e5_small.npz",
        )

        # Verse indexes
        self._verse_bm25 = OkapiBM25Index(self._verse_docs)
        self._verse_tfidf_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self._verse_tfidf_mat = (
            self._verse_tfidf_vec.fit_transform(self._verse_docs)
            if self._verse_docs
            else None
        )
        self._verse_dense = DenseSemanticIndex(
            self._verse_docs,
            prefer_transformer=prefer_transformer,
            cache_path=emb_dir / "verse_e5_small.npz",
        )

    @property
    def semantic_backend_name(self) -> str:
        return self._story_dense.backend_name

    @property
    def reranker_available(self) -> bool:
        return self._reranker.available

    def retrieve_stories_with_signals(
        self,
        analysis: QueryAnalysis,
        work_filter: str = "all",
        strategy: RetrievalStrategy = "hybrid_rrf",
        top_k: int = 3,
    ) -> list[RankedStorySignal]:
        """Rank stories using the selected retrieval strategy with full rank signals."""
        if not self.corpus.stories or self._story_tfidf_mat is None:
            return []

        q = analysis.normalized_query
        bm25_scores = self._story_bm25.score_all(q)
        tfidf_scores = list(
            cosine_similarity(
                self._story_tfidf_vec.transform([q]), self._story_tfidf_mat
            ).flatten()
        )
        dense_scores = self._story_dense.score_all(q)

        theme_set = set(analysis.detected_themes)
        char_set = set(analysis.mentioned_characters)

        # Metadata alignment scores (theme overlap + character match + canonical ref)
        meta_scores: list[float] = []
        matched_themes_per_doc: list[list[str]] = []
        char_matched_per_doc: list[bool] = []
        lowered_q = q.lower()

        for story in self.corpus.stories:
            matched = [t for t in story.themes if t in theme_set]
            matched_themes_per_doc.append(matched)
            c_match = bool(char_set.intersection(story.characters))
            char_matched_per_doc.append(c_match)
            ref_bonus = 1.0 if story.section.lower() in lowered_q else 0.0
            theme_frac = (len(matched) / max(len(theme_set), 1)) if theme_set else 0.0
            meta_scores.append(theme_frac + (0.6 if c_match else 0.0) + ref_bonus)

        bm25_ranks = _ranks_from_scores(bm25_scores)
        tfidf_ranks = _ranks_from_scores(tfidf_scores)
        dense_ranks = _ranks_from_scores(dense_scores)
        meta_ranks = _ranks_from_scores(meta_scores)

        if strategy == "tfidf":
            final_scores = [float(s) for s in tfidf_scores]
        elif strategy == "bm25":
            final_scores = [float(s) for s in bm25_scores]
        elif strategy == "dense":
            final_scores = [float(s) for s in dense_scores]
        else:
            # Hybrid RRF combines lexical precision (BM25), subword Indic matching (TF-IDF),
            # dense semantics, and problem-theme/character alignment.
            weights = [
                (bm25_ranks, 1.0),
                (tfidf_ranks, 0.9),
                (dense_ranks, 1.0),
                (meta_ranks, 1.35 if (theme_set or char_set) else 0.20),
            ]
            final_scores = _rrf_fuse(weights, rrf_k=60)

        signals: list[RankedStorySignal] = []
        for idx, story in enumerate(self.corpus.stories):
            if not _matches_work_filter(story.source_work, None, work_filter):
                continue
            signals.append(
                RankedStorySignal(
                    retrieved=RetrievedStory(
                        story=story,
                        score=round(final_scores[idx], 5),
                        matched_themes=matched_themes_per_doc[idx],
                    ),
                    bm25_rank=bm25_ranks[idx],
                    tfidf_rank=tfidf_ranks[idx],
                    semantic_rank=dense_ranks[idx],
                    theme_overlap_count=len(matched_themes_per_doc[idx]),
                    character_matched=char_matched_per_doc[idx],
                )
            )

        signals.sort(key=lambda sig: sig.retrieved.score, reverse=True)
        if strategy == "hybrid_rrf_reranked" and self._reranker.available and signals:
            total_docs = len(self.corpus.stories)
            feat_rows = [
                build_reranker_feature_row(
                    bm25_rank=sig.bm25_rank,
                    tfidf_rank=sig.tfidf_rank,
                    semantic_rank=sig.semantic_rank,
                    theme_overlap_count=sig.theme_overlap_count,
                    character_matched=sig.character_matched,
                    rrf_score=sig.retrieved.score,
                    total_docs=total_docs,
                )
                for sig in signals
            ]
            rr_scores = self._reranker.score_features(feat_rows)
            import math
            n_themes = max(len(theme_set), 1)
            signals = [
                sig
                for sig, _ in sorted(
                    zip(signals, rr_scores),
                    key=lambda item: (
                        item[0].retrieved.score
                        + 0.09 * (1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, item[1])))))
                        + (
                            0.0005 * (item[0].theme_overlap_count / n_themes)
                            + (0.0005 if item[0].character_matched else 0.0)
                            if (theme_set or char_set)
                            else 0.0
                        )
                    ),
                    reverse=True,
                )
            ]
        return signals[:top_k]

    def retrieve_verses(
        self,
        analysis: QueryAnalysis,
        work_filter: str = "all",
        exclude_ids: Optional[set[str]] = None,
        strategy: RetrievalStrategy = "hybrid_rrf",
        top_k: int = 3,
    ) -> list[RetrievedVerse]:
        """Rank verified verses using the chosen strategy with exact reference boosting."""
        if not self.corpus.verses or self._verse_tfidf_mat is None:
            return []

        excluded = exclude_ids or set()
        q = analysis.normalized_query
        lowered_q = q.lower()
        theme_set = set(analysis.detected_themes)
        char_set = set(analysis.mentioned_characters)

        bm25_scores = self._verse_bm25.score_all(q)
        tfidf_scores = list(
            cosine_similarity(
                self._verse_tfidf_vec.transform([q]), self._verse_tfidf_mat
            ).flatten()
        )
        dense_scores = self._verse_dense.score_all(q)

        meta_scores: list[float] = []
        for verse in self.corpus.verses:
            t_count = sum(1 for t in verse.themes if t in theme_set)
            t_frac = (t_count / max(len(theme_set), 1)) if theme_set else 0.0
            speaker_match = 0.5 if (verse.speaker and verse.speaker in char_set) else 0.0
            ref_match = (
                1.5
                if (
                    f"{verse.section_number}.{verse.verse_number}" in lowered_q
                    or verse.canonical_ref.lower() in lowered_q
                )
                else 0.0
            )
            meta_scores.append(t_frac + speaker_match + ref_match)

        bm25_ranks = _ranks_from_scores(bm25_scores)
        tfidf_ranks = _ranks_from_scores(tfidf_scores)
        dense_ranks = _ranks_from_scores(dense_scores)
        meta_ranks = _ranks_from_scores(meta_scores)

        if strategy == "tfidf":
            final_scores = [float(s) for s in tfidf_scores]
        elif strategy == "bm25":
            final_scores = [float(s) for s in bm25_scores]
        elif strategy == "dense":
            final_scores = [float(s) for s in dense_scores]
        else:
            final_scores = _rrf_fuse(
                [
                    (bm25_ranks, 1.0),
                    (tfidf_ranks, 0.9),
                    (dense_ranks, 1.0),
                    (meta_ranks, 1.3 if (theme_set or char_set or any(m >= 1.5 for m in meta_scores)) else 0.25),
                ],
                rrf_k=60,
            )

        ranked: list[RetrievedVerse] = []
        for idx, verse in enumerate(self.corpus.verses):
            if verse.verse_id in excluded:
                continue
            if not _matches_work_filter(verse.work, verse.work_category, work_filter):
                continue
            ranked.append(RetrievedVerse(verse=verse, score=round(final_scores[idx], 5)))

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:top_k]

    def has_sufficient_signal(
        self, analysis: QueryAnalysis, top_signal: Optional[RankedStorySignal]
    ) -> bool:
        """Check whether the top result has genuine lexical, semantic, or theme support."""
        if top_signal is None:
            return False
        if analysis.detected_themes and top_signal.theme_overlap_count > 0:
            return True
        if analysis.mentioned_characters and top_signal.character_matched:
            return True
        # Check underlying lexical/dense signal so pure nonsense returns no_match.
        q = analysis.normalized_query
        bm25_max = max(self._story_bm25.score_all(q), default=0.0)
        tfidf_max = float(
            max(
                cosine_similarity(
                    self._story_tfidf_vec.transform([q]), self._story_tfidf_mat
                ).flatten(),
                default=0.0,
            )
        )
        return bm25_max >= 1.2 or tfidf_max >= 0.05

