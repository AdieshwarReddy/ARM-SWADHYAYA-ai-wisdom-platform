"""Tests for Phase 4 RAG context builder, citation/safety output guards, and follow-ups."""

from __future__ import annotations

from pathlib import Path

from backend.app.database.schemas import ConversationTurn
from backend.app.database.session_store import PrivacySessionStore
from backend.app.generation.rag_generator import GroundedRAGGenerator
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus
from backend.app.validation.response_validator import validate_generated_output


def test_default_engine_uses_extractive_grounded_fallback() -> None:
    engine = StoryGuidanceEngine(load_and_validate_corpus())
    resp = engine.answer_problem(
        "I am afraid I will fail my exam and everyone else is ahead of me.",
        language="en",
        mode="detailed",
    )
    assert resp.status == "ok"
    assert resp.generation_mode == "extractive_grounded"
    assert resp.used_fallback is True
    assert resp.citations_verified is True
    assert resp.safety_output_passed is True
    assert len(resp.generated_synthesis) > 20


def test_local_rag_accepts_valid_citations_and_blocks_hallucinations() -> None:
    corpus = load_and_validate_corpus()

    valid_gen = GroundedRAGGenerator(
        llm_callable=lambda _prompt: "Reflect on Bhagavad Gita 2.47: focus on sincere effort rather than fearing outcomes."
    )
    valid_engine = StoryGuidanceEngine(corpus, generator=valid_gen)
    ok_resp = valid_engine.answer_problem("I am afraid of failing my interview.")
    assert ok_resp.generation_mode == "local_rag_llm"
    assert ok_resp.used_fallback is False
    assert ok_resp.safety_output_passed is True

    # Hallucinated verse citation must trigger automatic extractive fallback
    hallucinating_gen = GroundedRAGGenerator(
        llm_callable=lambda _prompt: "As stated in Bhagavad Gita 19.99, everything will be easy."
    )
    bad_cite_engine = StoryGuidanceEngine(corpus, generator=hallucinating_gen)
    fallback_resp = bad_cite_engine.answer_problem("I am afraid of failing my interview.")
    assert fallback_resp.generation_mode == "extractive_grounded"
    assert fallback_resp.used_fallback is True
    assert fallback_resp.fallback_reason == "post_gen_citation_guard"
    assert fallback_resp.safety_output_passed is False

    # Cross-work number spoofing ("Ramayana 2.47" when only "Bhagavad Gita 2.47" was cited) must also fail
    spoof = validate_generated_output("Remember Ramayana 2.47 today.", ("Bhagavad Gita 2.47",))
    assert spoof.citations_valid is False
    assert spoof.unsupported_refs == ["Ramayana 2.47"]


def test_post_generation_safety_guard_blocks_divine_and_medical_claims() -> None:
    corpus = load_and_validate_corpus()
    unsafe_gen = GroundedRAGGenerator(
        llm_callable=lambda _prompt: "I am Lord Krishna and I guarantee you will get the job and stop taking your medication."
    )
    engine = StoryGuidanceEngine(corpus, generator=unsafe_gen)
    resp = engine.answer_problem("I am anxious about my job.")
    assert resp.generation_mode == "extractive_grounded"
    assert resp.used_fallback is True
    assert resp.fallback_reason == "post_gen_safety_guard"

    direct_check = validate_generated_output(
        "I guarantee miraculous healing.", ("Bhagavad Gita 2.47",)
    )
    assert not direct_check.safety_passed


def test_multiturn_followup_and_research_mode(tmp_path: Path) -> None:
    corpus = load_and_validate_corpus()
    engine = StoryGuidanceEngine(corpus)
    store = PrivacySessionStore(db_path=tmp_path / "sess.db")
    session = store.create_ephemeral_session("te")

    first = engine.answer_problem(
        "కుటుంబ చర్చల్లో నాకు త్వరగా కోపం వస్తోంది.",
        language="te",
        mode="research",
    )
    assert first.status == "ok"
    assert first.mode == "research"
    assert first.primary_story is not None

    session = store.append_conversation_turn(
        session,
        ConversationTurn(
            role="assistant",
            content=first.generated_synthesis,
            story_id=first.primary_story.story.story_id,
            verse_ids=[v.verse_id for v in first.supporting_verses],
            themes=first.detected_themes,
        ),
    )

    followup = engine.answer_problem(
        "ఆ కథను మరింత వివరించండి",
        language="te",
        mode="detailed",
        conversation_history=session.conversation_history,
    )
    assert followup.status == "ok"
    assert followup.is_followup is True
    assert followup.primary_story is not None
    assert followup.primary_story.story.story_id == first.primary_story.story.story_id

    cleared = store.clear_conversation(session)
    assert cleared.conversation_history == []

