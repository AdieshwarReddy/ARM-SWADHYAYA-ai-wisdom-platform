"""Milestone 2 independent regression tests for retrieval disambiguation, negation, and chat flow."""

from pathlib import Path

from backend.app.database.schemas import ConversationTurn
from backend.app.retrieval.query_understanding import analyze_query
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import load_and_validate_corpus

REPO_ROOT = Path(__file__).resolve().parents[2]


def _engine() -> StoryGuidanceEngine:
    corpus = load_and_validate_corpus()
    return StoryGuidanceEngine(corpus, prefer_transformer=False)


def test_anger_queries_retrieve_anger_story_over_generic_clarity() -> None:
    eng = _engine()
    for q in (
        "I get angry easily and shout at people I care about.",
        "My short-tempered outbursts are hurting people around me.",
    ):
        resp = eng.answer_problem(q, language="en")
        assert resp.status == "ok"
        assert "anger" in resp.detected_themes
        assert resp.primary_story is not None
        assert "anger" in resp.primary_story.story.themes
        assert resp.primary_story.story.story_id != "story_spiritual_clarity_bhakti_karma_jnana"
        assert resp.citations_verified is True


def test_grief_loss_not_confused_with_financial_difficulties() -> None:
    eng = _engine()
    resp = eng.answer_problem(
        "I am grieving a painful loss and feel completely heartbroken.", language="en"
    )
    assert resp.status == "ok"
    assert "grief" in resp.detected_themes
    assert "financial_difficulties" not in resp.detected_themes
    assert resp.primary_story is not None
    assert "grief" in resp.primary_story.story.themes


def test_explicit_financial_loss_and_debt_classify_financial_difficulties() -> None:
    analysis = analyze_query("My business suffered a heavy financial loss and debt keeps growing.")
    assert "financial_difficulties" in analysis.detected_themes


def test_negated_themes_are_not_classified() -> None:
    a1 = analyze_query("I am not angry at anyone, I just feel sad after losing someone close.")
    assert "anger" not in a1.detected_themes
    assert "grief" in a1.detected_themes

    a2 = analyze_query("I have no financial worries, I simply feel lonely.")
    assert "financial_difficulties" not in a2.detected_themes
    assert "loneliness" in a2.detected_themes


def test_career_comparison_fear_retrieves_perseverance_story() -> None:
    eng = _engine()
    resp = eng.answer_problem(
        "I am working hard, but my friends are getting jobs and I am afraid of failure. What should I do?",
        language="en",
    )
    assert resp.status == "ok"
    assert "fear_of_failure" in resp.detected_themes
    assert resp.primary_story is not None
    assert resp.primary_story.story.story_id in {
        "story_hanuman_anirveda_lanka",
        "story_arjuna_despair_kurukshetra",
        "story_kiratarjuniya_deliberate_action",
        "story_kumarasambhava_parvati_tapas",
    }
    assert resp.citations_verified is True


def test_multilingual_failure_and_followup_flow() -> None:
    eng = _engine()
    te = eng.answer_problem(
        "నేను ఎంత కష్టపడినా ఫలితం రావడం లేదు. నాకు నిరాశగా ఉంది. నేను ఏమి చేయాలి?",
        language="te",
    )
    hi = eng.answer_problem(
        "मैं बहुत मेहनत करता हूँ लेकिन मुझे सफलता नहीं मिल रही है। मुझे क्या करना चाहिए?",
        language="hi",
    )
    assert te.status == "ok" and te.language == "te" and te.citations_verified
    assert hi.status == "ok" and hi.language == "hi" and hi.citations_verified

    followup = eng.answer_problem(
        "What should I practice daily based on this?",
        language="en",
        conversation_history=[
            ConversationTurn(
                role="user",
                content="I keep losing my temper at work.",
                verse_ids=[],
                themes=["anger"],
            )
        ],
    )
    assert followup.status == "ok" and followup.is_followup is True and followup.citations_verified


def test_react_bundle_contains_milestone2_conversational_sections() -> None:
    assets_dir = REPO_ROOT / "frontend_react" / "dist" / "assets"
    bundle_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in assets_dir.glob("*.js"))
    for marker in (
        "Stop generation",
        "A Story for You",
        "Scriptural Wisdom",
        "Connection to Your Life",
        "Practical Guidance",
        "Related Wisdom",
    ):
        assert marker in bundle_text
