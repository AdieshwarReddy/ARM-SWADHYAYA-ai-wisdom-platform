"""Tests for Phase 2 language detection, BM25, dense LSA, Hybrid RRF, and benchmark suite."""

from __future__ import annotations

from backend.app.retrieval.bm25_retriever import OkapiBM25Index
from backend.app.retrieval.hybrid_retriever import HybridRetriever
from backend.app.retrieval.language_detector import detect_query_language
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus
from evaluation.evaluate_retrieval import run_benchmark


def test_language_detector_handles_en_te_hi_and_mixed() -> None:
    assert detect_query_language("I am afraid of failing my exam.") == "en"
    assert detect_query_language("నాకు పరీక్షల భయం ఎక్కువగా ఉంది") == "te"
    assert detect_query_language("मुझे परीक्षा में असफल होने का डर है") == "hi"
    assert detect_query_language("exam fear భయం మరియు ఆందోళన") == "mixed"


def test_query_understanding_extracts_characters_and_intent() -> None:
    q1 = analyze_query("How did Hanuman overcome despair in Lanka?")
    assert "Hanuman" in q1.mentioned_characters

    q2 = analyze_query("Explain Bhagavad Gita 2.47")
    assert q2.intent == "scripture_lookup"

    q3 = analyze_query("భరతుడు మరియు రాముడు చిత్రకూటంలో ఏం మాట్లాడుకున్నారు?")
    assert "Bharata" in q3.mentioned_characters
    assert "Rama" in q3.mentioned_characters


def test_bm25_and_hybrid_rrf_rank_relevant_stories_and_verses() -> None:
    bm25 = OkapiBM25Index(
        [
            "Arjuna felt fear of failure before Kurukshetra",
            "Hanuman crossed the ocean to Lanka with perseverance",
        ]
    )
    scores = bm25.score_all("Hanuman Lanka perseverance")
    assert scores[1] > scores[0]

    corpus = load_and_validate_corpus()
    retriever = HybridRetriever(corpus, prefer_transformer=False)
    analysis = analyze_query("Tell me about Bhagavad Gita 2.47 karma without fear of fruit")
    verse_hits = retriever.retrieve_verses(analysis, strategy="hybrid_rrf", top_k=3)
    assert verse_hits[0].verse.verse_id == "bg_02_047"


def test_story_engine_provides_explanation_and_cross_scripture() -> None:
    engine = StoryGuidanceEngine(load_and_validate_corpus())
    resp = engine.answer_problem(
        "I am afraid I will fail my interview and feel discouraged.",
        language="en",
        mode="detailed",
    )
    assert resp.status == "ok"
    assert resp.explanation is not None
    assert resp.explanation.retrieval_strategy in {"hybrid_rrf", "hybrid_rrf_reranked"}
    assert resp.citations_verified is True
    assert len(resp.cross_scripture_verses) >= 1


def test_phase2_benchmark_runs_cleanly_and_hybrid_outperforms_baseline() -> None:
    results = run_benchmark(prefer_transformer=False)
    assert results["eval_queries"] == 45
    tfidf_r1 = results["strategies"]["tfidf"]["all"]["story_recall_at_1"]
    hybrid_r1 = results["strategies"]["hybrid_rrf"]["all"]["story_recall_at_1"]
    assert hybrid_r1 >= tfidf_r1
    assert hybrid_r1 >= 0.85

