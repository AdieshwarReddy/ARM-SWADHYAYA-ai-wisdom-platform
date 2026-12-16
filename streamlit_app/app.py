"""ARM SWADHYAYA AI — Streamlit Web Application."""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

# Ensure project root is importable and isolated from foreign venv .pth entries.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

import streamlit as st
import streamlit.components.v1 as components

from backend.app.core.config import CONFIG
from backend.app.core.i18n import (
    LANGUAGE_NAMES,
    SUGGESTED_SITUATIONS,
    THEME_LABELS,
    get_text,
    get_theme_label,
)
from backend.app.database.schemas import (
    ConversationTurn,
    GuidanceResponse,
    StoryRecord,
    VerseRecord,
)
from backend.app.database.session_store import PrivacySessionStore
from backend.app.ocr.document_processor import extract_from_uploaded_bytes
from backend.app.ocr.handwriting_ocr import get_ocr_capabilities, scan_handwritten_image
from backend.app.personalization.character_explorer import build_character_profiles
from backend.app.personalization.knowledge_graph import (
    build_knowledge_graph,
    render_knowledge_graph_svg,
)
from backend.app.personalization.daily_wisdom import (
    build_offline_corpus_bundle,
    format_shareable_wisdom_card,
    get_daily_wisdom,
)
from backend.app.personalization.learning_engine import (
    build_flashcards,
    build_verified_quiz,
)
from backend.app.security.rate_limiter import SlidingWindowRateLimiter
from backend.app.speech.audio_tts import build_web_speech_player_html
from backend.app.speech.voice_input import get_speech_capabilities, transcribe_audio_bytes
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import (
    VerifiedCorpus,
    load_and_validate_corpus,
)


@st.cache_resource
def get_corpus_and_engine() -> tuple[VerifiedCorpus, StoryGuidanceEngine]:
    """Load and validate the verified seed corpus once per server process."""
    corpus = load_and_validate_corpus()
    engine = StoryGuidanceEngine(corpus)
    return corpus, engine


@st.cache_resource
def get_session_store() -> PrivacySessionStore:
    """Return shared privacy-first session store."""
    return PrivacySessionStore()


@st.cache_resource
def get_rate_limiter() -> SlidingWindowRateLimiter:
    """Return per-session sliding-window rate limiter."""
    return SlidingWindowRateLimiter(max_requests=25, window_seconds=60.0)


def _init_state() -> None:
    store = get_session_store()
    if "user_session" not in st.session_state:
        st.session_state["user_session"] = store.create_ephemeral_session("en")
    if "last_response" not in st.session_state:
        st.session_state["last_response"] = None
    if "problem_draft" not in st.session_state:
        st.session_state["problem_draft"] = ""


def _inject_brand_css(theme_mode: str, large_text: bool) -> None:
    """Inject ARM SWADHYAYA AI brand palette (#101A29, #FAF5E9, #C6A064, #D68B42, #426B58) with accessible contrast."""
    base_font = "19px" if large_text else "16px"
    shloka_font = "1.35rem" if large_text else "1.18rem"
    color_scheme = "dark" if theme_mode == "dark" else "light"

    if theme_mode == "dark":
        bg = "#101A29"
        sidebar_bg = "#0C1420"
        card_bg = "#16243A"
        shloka_bg = "#1D304D"
        input_bg = "#16243A"
        text_main = "#FAF5E9"
        text_muted = "#C4D1E3"
        border = "#283B58"
        input_border = "#354F73"
        accent_trust = "#C6A064"
        accent_gold = "#C6A064"
        accent_saffron = "#D68B42"
        accent_saffron_hover = "#C27932"
        accent_peace = "#426B58"
        peace_bg = "#132922"
        accent_wise = "#E6C994"
        btn_sec_bg = "#182840"
        btn_sec_hover_bg = "#213656"
        btn_sec_text = "#FAF5E9"
        btn_disabled_bg = "#11223B"
        btn_disabled_text = "#8BA0BD"
    else:
        bg = "#FAF6EE"
        sidebar_bg = "#F4EFE4"
        card_bg = "#FFFFFF"
        shloka_bg = "#F6EFE0"
        input_bg = "#FFFFFF"
        text_main = "#142B4D"
        text_muted = "#475D7C"
        border = "#DFD3B8"
        input_border = "#C6B692"
        accent_trust = "#142B4D"
        accent_gold = "#C6A064"
        accent_saffron = "#C8611A"
        accent_saffron_hover = "#A94D0E"
        accent_peace = "#426B58"
        peace_bg = "#ECF5F0"
        accent_wise = "#8C692F"
        btn_sec_bg = "#FFFDF9"
        btn_sec_hover_bg = "#F1EAD8"
        btn_sec_text = "#142B4D"
        btn_disabled_bg = "#EDE6D8"
        btn_disabled_text = "#5C6D84"

    st.markdown(
        f"""
        <style>
        :root {{
            color-scheme: {color_scheme};
        }}
        html, body, [class*="css"] {{
            font-family: 'Segoe UI', 'Noto Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', sans-serif;
            font-size: {base_font};
            color: {text_main};
        }}
        .stApp, [data-testid="stAppViewContainer"] {{
            background-color: {bg} !important;
            color: {text_main} !important;
            overflow-x: hidden;
        }}
        [data-testid="stHeader"] {{
            background-color: {bg} !important;
            color: {text_main} !important;
        }}
        [data-testid="stToolbar"],
        [data-testid="stMainMenu"] button {{
            color: {text_main} !important;
        }}
        [data-testid="stMainMenu"] svg {{
            fill: {text_main} !important;
            color: {text_main} !important;
        }}
        /* Portal popovers, main menu (Rerun/Settings/Clear cache), and dialogs */
        [data-testid="stMainMenuPopover"],
        [data-testid="stMainMenuPopover"] > div,
        [data-testid="stMainMenuList"],
        [data-testid="stMainMenuList"] ul,
        [data-baseweb="menu"],
        [data-baseweb="menu"] ul,
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [role="menu"],
        [role="listbox"],
        [role="dialog"],
        [data-testid="stDialog"] {{
            background-color: {card_bg} !important;
            color: {text_main} !important;
            border-color: {border} !important;
        }}
        [data-testid="stMainMenuList"] li,
        [data-testid="stMainMenuList"] li *,
        [data-testid="stMainMenuPopover"] span,
        [data-testid="stMainMenuPopover"] div,
        [role="menuitem"],
        [role="menuitem"] *,
        [role="dialog"] label,
        [role="dialog"] p,
        [role="dialog"] span,
        [role="dialog"] h1,
        [role="dialog"] h2,
        [role="dialog"] h3 {{
            color: {text_main} !important;
        }}
        [data-testid="stMainMenuList"] li:hover,
        [role="menuitem"]:hover {{
            background-color: {btn_sec_hover_bg} !important;
        }}
        [data-testid="stMainMenuList"] li:hover *,
        [role="menuitem"]:hover * {{
            color: {accent_trust} !important;
        }}
        [data-testid="stMainMenuDivider"] {{
            background-color: {border} !important;
        }}
        [data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
            background-color: {sidebar_bg} !important;
            color: {text_main} !important;
            border-right: 1px solid {border};
        }}
        /* Guarantee crisp readable headings, markdown, and widget labels across OS/browser color schemes */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp p, .stApp li, .stApp label,
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stCaptionContainer"] {{
            color: {text_main};
        }}
        [data-testid="stCaptionContainer"] p {{
            color: {text_muted};
        }}
        /* Secondary & download buttons: Calm Ivory / Deep Trust Navy (never leaked pure black) */
        .stButton > button,
        .stButton > button[kind="secondary"],
        .stDownloadButton > button {{
            min-height: 44px;
            border-radius: 10px;
            background-color: {btn_sec_bg} !important;
            color: {btn_sec_text} !important;
            border: 1px solid {input_border} !important;
            font-weight: 600;
            transition: background-color 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
        }}
        .stButton > button:hover:not(:disabled),
        .stButton > button[kind="secondary"]:hover:not(:disabled),
        .stDownloadButton > button:hover:not(:disabled) {{
            background-color: {btn_sec_hover_bg} !important;
            border-color: {accent_trust} !important;
            color: {accent_trust} !important;
            box-shadow: 0 2px 8px rgba(20, 43, 77, 0.10);
        }}
        .stButton > button p,
        .stDownloadButton > button p {{
            color: inherit !important;
        }}
        /* Primary CTA: Friendly Warm Saffron-Amber (Confidence & Approachability instead of Red alarm) */
        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {accent_saffron} 0%, #DF7A28 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid {accent_saffron} !important;
            box-shadow: 0 3px 10px rgba(200, 97, 26, 0.22);
        }}
        .stButton > button[kind="primary"]:hover:not(:disabled) {{
            background: linear-gradient(135deg, {accent_saffron_hover} 0%, {accent_saffron} 100%) !important;
            color: #FFFFFF !important;
            border-color: {accent_gold} !important;
        }}
        .stButton > button:disabled,
        .stButton > button[disabled] {{
            background-color: {btn_disabled_bg} !important;
            color: {btn_disabled_text} !important;
            border-color: {border} !important;
            opacity: 1 !important;
            cursor: not-allowed;
        }}
        /* Form inputs, textareas, and selectboxes match chosen Light/Dark theme cleanly */
        .stTextArea textarea,
        .stTextInput input,
        .stNumberInput input,
        [data-baseweb="textarea"],
        [data-baseweb="input"],
        [data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            color: {text_main} !important;
            border-color: {input_border} !important;
            border-radius: 10px !important;
        }}
        .stTextArea textarea::placeholder,
        .stTextInput input::placeholder {{
            color: {text_muted} !important;
            opacity: 0.85;
        }}
        [data-baseweb="select"] span,
        [data-baseweb="select"] svg {{
            color: {text_main} !important;
            fill: {text_main} !important;
        }}
        [data-baseweb="popover"],
        [role="listbox"] {{
            background-color: {card_bg} !important;
            color: {text_main} !important;
            border: 1px solid {border} !important;
        }}
        [role="option"] {{
            background-color: {card_bg} !important;
            color: {text_main} !important;
        }}
        [role="option"]:hover,
        [role="option"][aria-selected="true"] {{
            background-color: {btn_sec_hover_bg} !important;
            color: {accent_trust} !important;
        }}
        [data-testid="stExpander"] {{
            background-color: {card_bg};
            border: 1px solid {border};
            border-radius: 10px;
        }}
        .adhi-hero {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.15rem;
            background: linear-gradient(135deg, #101A29 0%, #1B2C45 100%);
            color: #FAF5E9 !important;
            padding: 1.15rem 1.4rem;
            border-radius: 14px;
            border: 1px solid rgba(198, 160, 100, 0.45);
            border-bottom: 3px solid {accent_gold};
            margin-bottom: 0.9rem;
            overflow-wrap: anywhere;
            box-shadow: 0 6px 18px rgba(16, 26, 41, 0.16);
        }}
        .adhi-hero-text {{
            flex: 1;
            min-width: 0;
        }}
        .adhi-hero-art {{
            width: 112px;
            height: 76px;
            object-fit: cover;
            border-radius: 10px;
            border: 1px solid rgba(198, 160, 100, 0.55);
            flex-shrink: 0;
        }}
        .adhi-hero h1 {{
            margin: 0;
            font-size: 1.65rem;
            letter-spacing: 0.04em;
            color: #FAF5E9 !important;
        }}
        .adhi-hero p {{
            margin: 0.25rem 0 0 0;
            color: #E7DEC8 !important;
        }}
        .adhi-card {{
            background-color: {card_bg};
            border: 1px solid {border};
            border-left: 4px solid {accent_trust};
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 0.95rem;
            color: {text_main};
            overflow-wrap: anywhere;
        }}
        .adhi-shloka-box {{
            background-color: {shloka_bg};
            border: 1px solid {accent_gold};
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            margin: 0.75rem 0;
            color: {text_main};
            overflow-wrap: anywhere;
        }}
        .adhi-sanskrit {{
            font-size: {shloka_font};
            line-height: 1.75;
            font-weight: 600;
            white-space: pre-line;
            overflow-wrap: anywhere;
            margin-bottom: 0.5rem;
            color: {text_main};
        }}
        .adhi-iast {{
            font-style: italic;
            color: {text_muted};
            white-space: pre-line;
            overflow-wrap: anywhere;
            line-height: 1.6;
        }}
        .adhi-badge {{
            display: inline-block;
            background-color: {shloka_bg};
            color: {accent_wise};
            border: 1px solid {accent_gold};
            border-radius: 999px;
            padding: 0.18rem 0.65rem;
            font-size: 0.82rem;
            font-weight: 600;
            margin-right: 0.35rem;
            margin-bottom: 0.35rem;
        }}
        .adhi-boundary {{
            background-color: {peace_bg};
            border: 1px solid {border};
            border-left: 4px solid {accent_peace};
            border-radius: 10px;
            padding: 0.65rem 0.9rem;
            font-size: 0.88rem;
            color: {text_main};
            margin-bottom: 1rem;
        }}
        @media (max-width: 768px) {{
            .adhi-hero {{
                padding: 0.95rem 1.05rem;
            }}
            .adhi-hero h1 {{
                font-size: 1.38rem;
            }}
            .adhi-hero-art {{
                width: 84px;
                height: 60px;
            }}
            .adhi-card, .adhi-shloka-box {{
                padding: 0.85rem 0.95rem;
            }}
        }}
        @media (max-width: 480px) {{
            .adhi-hero h1 {{
                font-size: 1.25rem;
            }}
            .stButton > button, .stDownloadButton > button {{
                width: 100%;
                font-size: 0.92rem;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _localized(obj, lang: str) -> str:
    return getattr(obj, lang, getattr(obj, "en", ""))


def _render_verse_card(verse: VerseRecord, lang: str, compact: bool = False) -> None:
    cat_label = (
        get_text(lang, "category_mahakavya")
        if verse.work_category == "classical_mahakavya"
        else get_text(lang, "category_scripture")
    )
    st.markdown(
        f"""
        <div class="adhi-shloka-box">
            <div class="adhi-badge">{verse.canonical_ref}</div>
            <div class="adhi-badge">{verse.work}</div>
            <div class="adhi-badge">{cat_label}</div>
            <div class="adhi-badge">{get_text(lang, 'source_label_sanskrit')}</div>
            <div class="adhi-sanskrit">{verse.sanskrit_devanagari}</div>
            <div class="adhi-iast">{verse.transliteration_iast}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f"**{get_text(lang, 'sec_pd_translation')}** ({verse.translator}):")
    st.write(verse.translations.en_public_domain)
    st.markdown(
        f"**{get_text(lang, 'sec_meaning')}** "
        f"*({get_text(lang, 'source_label_authored')})*:"
    )
    st.write(_localized(verse.meanings, lang))

    if not compact:
        st.markdown(f"**{get_text(lang, 'sec_context')}:** {_localized(verse.philosophical_context, lang)}")
        st.markdown(
            f"**{get_text(lang, 'sec_connection')}:** {_localized(verse.practical_application, lang)}"
        )
    st.caption(
        f"{get_text(lang, 'verification_badge')}: `{verse.verification_status}` | "
        f"{get_text(lang, 'license_badge')}: {verse.license} | "
        f"Source: {verse.source_url}"
    )


def _format_markdown_export(response: GuidanceResponse, lang: str) -> str:
    """Create a clean, citation-grounded Markdown export without private user queries."""
    if not response.primary_story:
        return ""
    story = response.primary_story.story
    lines = [
        f"# ARM SWADHYAYA AI — {_localized(story.title, lang)}",
        f"**Source:** {story.source_work} ({story.section})",
        f"**Generation Mode:** {response.generation_mode}",
        "",
        "## Grounded Reflection",
        response.generated_synthesis,
        "",
        "## Story Summary",
        _localized(story.summary, lang),
        "",
    ]
    for v in response.supporting_verses:
        lines.extend(
            [
                f"### {v.canonical_ref}",
                v.sanskrit_devanagari,
                f"*{v.transliteration_iast}*",
                f"- **Translation ({v.translator}):** {v.translations.en_public_domain}",
                f"- **Meaning ({lang}):** {_localized(v.meanings, lang)}",
                "",
            ]
        )
    lines.append("## Practical Actions")
    for act in getattr(story.practical_actions, lang, story.practical_actions.en):
        lines.append(f"- {act}")
    lines.extend(["", f"**Reflection Question:** {_localized(story.reflection_question, lang)}"])
    return "\n".join(lines)


def _render_guidance_response(
    response: GuidanceResponse, lang: str, store: PrivacySessionStore
) -> None:
    if response.status == "invalid_input":
        st.warning(get_text(lang, response.error_key or "empty_input_error"))
        return

    if response.status == "crisis_priority":
        st.error(f"### {get_text(lang, 'crisis_title')}\n\n{get_text(lang, 'crisis_body')}")
        return

    if response.status == "no_match" or response.primary_story is None:
        st.info(get_text(lang, response.error_key or "no_match_notice"))
        if response.requires_professional_note:
            st.warning(get_text(lang, "medical_note"))
        return

    if response.requires_professional_note:
        st.warning(get_text(lang, "medical_note"))

    story = response.primary_story.story
    gen_badge = (
        get_text(lang, "gen_badge_extractive")
        if response.generation_mode == "extractive_grounded"
        else get_text(lang, "gen_badge_rag")
    )
    theme_badges = " ".join(
        f"<span class='adhi-badge'>{get_theme_label(t, lang)}</span>"
        for t in response.detected_themes
    )

    if response.mode != "story_only":
        st.markdown(f"### {get_text(lang, 'sec_understanding')}")
        st.markdown(
            f"<div class='adhi-card'>{theme_badges}"
            f"<span class='adhi-badge'>{gen_badge}</span>"
            f"<p style='margin-top:0.5rem;'>{response.generated_synthesis}</p></div>",
            unsafe_allow_html=True,
        )

    st.markdown(f"### {get_text(lang, 'sec_story')}: {_localized(story.title, lang)}")
    st.caption(
        f"{story.source_work} — {story.section} | "
        f"Characters: {', '.join(story.characters)} | "
        f"{get_text(lang, 'verification_badge')}: `{story.verification_status}`"
    )
    st.write(_localized(story.summary, lang))

    if response.supporting_verses:
        st.markdown(f"### {get_text(lang, 'sec_shloka')} & {get_text(lang, 'sec_reference')}")
        for idx, verse in enumerate(response.supporting_verses):
            _render_verse_card(
                verse,
                lang,
                compact=(response.mode not in ("detailed", "research") or idx > 0),
            )
            if response.mode == "research" and verse.edition_notes:
                st.caption(f"Edition Notes: {verse.edition_notes}")

    if response.mode in ("detailed", "research"):
        st.markdown(f"### {get_text(lang, 'sec_connection')}")
        st.write(_localized(story.modern_applications, lang))

    if response.mode in ("detailed", "concise", "research"):
        st.markdown(f"### {get_text(lang, 'sec_actions')}")
        for action in getattr(story.practical_actions, lang, story.practical_actions.en):
            st.markdown(f"- {action}")

        st.markdown(f"### {get_text(lang, 'sec_reflection')}")
        st.info(_localized(story.reflection_question, lang))

    # Client-side Audio Narration ("Listen")
    meaning_narration = (
        _localized(response.supporting_verses[0].meanings, lang)
        if response.supporting_verses
        else ""
    )
    st.markdown(f"**{get_text(lang, 'listen_heading')}**")
    components.html(
        build_web_speech_player_html(
            story_text=_localized(story.summary, lang),
            meaning_text=meaning_narration,
            language=lang,
            dark_mode=(st.session_state["user_session"].theme_mode == "dark"),
        ),
        height=145,
    )

    if response.mode in ("detailed", "research") and response.additional_verses:
        with st.expander(get_text(lang, "sec_additional")):
            for extra_v in response.additional_verses:
                _render_verse_card(extra_v, lang, compact=True)

    if response.mode in ("detailed", "research") and response.cross_scripture_verses:
        with st.expander(get_text(lang, "sec_cross_scripture")):
            for cross_v in response.cross_scripture_verses:
                _render_verse_card(cross_v, lang, compact=True)

    if response.explanation is not None:
        with st.expander(get_text(lang, "sec_explainability"), expanded=(response.mode == "research")):
            exp = response.explanation
            st.markdown(
                f"- **Detected Query Script/Language:** `{exp.detected_language}` | **Intent:** `{exp.intent}` | **Follow-up:** `{response.is_followup}`\n"
                f"- **Mentioned Characters:** `{', '.join(exp.mentioned_characters) if exp.mentioned_characters else 'None'}`\n"
                f"- **Retrieval Strategy:** `{exp.retrieval_strategy}` | **Semantic Backend:** `{exp.semantic_backend}`\n"
                f"- **Top Story Ranks:** BM25 `#{exp.bm25_rank}`, Semantic `#{exp.semantic_rank}`, TF-IDF `#{exp.tfidf_rank}`\n"
                f"- **Theme Overlap:** `{exp.theme_overlap_count}` | **Character Matched:** `{exp.character_matched}` | **RRF Score:** `{exp.rrf_score}`\n"
                f"- **Generation Mode:** `{response.generation_mode}` (`used_fallback={response.used_fallback}`, `safety_passed={response.safety_output_passed}`)"
            )

    # Save & Export controls (privacy-aware)
    col_save_story, col_save_verse, col_dl = st.columns(3)
    session = st.session_state["user_session"]
    with col_save_story:
        if st.button(get_text(lang, "save_story_btn"), key=f"save_st_{story.story_id}"):
            st.session_state["user_session"] = store.save_story(session, story.story_id)
            st.success(get_text(lang, "saved_feedback"))
    with col_save_verse:
        if response.supporting_verses:
            primary_v = response.supporting_verses[0]
            if st.button(get_text(lang, "save_verse_btn"), key=f"save_v_{primary_v.verse_id}"):
                st.session_state["user_session"] = store.save_verse(
                    st.session_state["user_session"], primary_v.verse_id
                )
                st.success(get_text(lang, "saved_feedback"))
    with col_dl:
        st.download_button(
            label=get_text(lang, "download_answer_btn"),
            data=_format_markdown_export(response, lang),
            file_name=f"arm_swadhyaya_{story.story_id}.md",
            mime="text/markdown",
            key=f"dl_{story.story_id}_{response.mode}",
        )

    if not st.session_state["user_session"].consent_granted:
        st.caption(get_text(lang, "consent_needed_notice"))

    with st.expander(get_text(lang, "share_copy_heading")):
        st.code(_format_markdown_export(response, lang), language="markdown")

    with st.expander(get_text(lang, "feedback_heading")):
        fb_list = st.session_state.setdefault("quality_feedback", [])
        if st.button(
            get_text(lang, "feedback_helpful_btn"),
            key=f"fb_ok_{story.story_id}_{response.mode}",
        ):
            fb_list.append(
                {
                    "story_id": story.story_id,
                    "verse_ids": [v.verse_id for v in response.supporting_verses],
                    "rating": "helpful",
                    "note": "",
                }
            )
            st.success(get_text(lang, "feedback_saved_msg"))
        corr_note = st.text_input(
            get_text(lang, "feedback_note_label"),
            key=f"fb_note_{story.story_id}_{response.mode}",
            max_chars=300,
        )
        if st.button(
            get_text(lang, "feedback_report_btn"),
            key=f"fb_rep_{story.story_id}_{response.mode}",
        ) and corr_note.strip():
            fb_list.append(
                {
                    "story_id": story.story_id,
                    "verse_ids": [v.verse_id for v in response.supporting_verses],
                    "rating": "needs_correction",
                    "note": corr_note.strip(),
                }
            )
            st.success(get_text(lang, "feedback_saved_msg"))

    st.caption(
        f"{get_text(lang, 'sec_sources')}: {story.source_license} | "
        f"Citations verified: {response.citations_verified} | "
        f"Latency: {response.response_latency_ms} ms"
    )


def _render_ask_page(
    corpus: VerifiedCorpus, engine: StoryGuidanceEngine, store: PrivacySessionStore, lang: str
) -> None:
    daily = get_daily_wisdom(corpus)
    if daily is not None:
        with st.expander(f"{get_text(lang, 'daily_heading')} — {daily.verse.canonical_ref}"):
            st.write(_localized(daily.verse.meanings, lang))
            st.caption(daily.verse.sanskrit_devanagari.replace("\n", " / "))

    st.markdown(f"**{get_text(lang, 'suggested_heading')}:**")
    suggestions = SUGGESTED_SITUATIONS.get(lang, SUGGESTED_SITUATIONS["en"])
    cols = st.columns(len(suggestions))
    for col, item in zip(cols, suggestions):
        with col:
            if st.button(item["label"], use_container_width=True):
                st.session_state["problem_draft"] = item["query"]
                st.session_state["last_response"] = None

    col_scope, col_mode = st.columns(2)
    with col_scope:
        scope_options = {
            "all": get_text(lang, "scope_all"),
            "Bhagavad Gita": get_text(lang, "scope_gita"),
            "Valmiki Ramayana": get_text(lang, "scope_ramayana"),
            "Mahabharata": get_text(lang, "scope_mahabharata"),
            "Pancha Mahakavyas": get_text(lang, "scope_mahakavyas"),
        }
        work_filter = st.selectbox(
            get_text(lang, "scope_label"),
            options=list(scope_options.keys()),
            format_func=lambda k: scope_options[k],
        )
    with col_mode:
        mode_options = {
            "detailed": get_text(lang, "mode_detailed"),
            "concise": get_text(lang, "mode_concise"),
            "story_only": get_text(lang, "mode_story_only"),
            "research": get_text(lang, "mode_research"),
        }
        response_mode = st.selectbox(
            get_text(lang, "mode_label"),
            options=list(mode_options.keys()),
            format_func=lambda k: mode_options[k],
        )

    session = st.session_state["user_session"]
    if session.conversation_history:
        with st.expander(f"{get_text(lang, 'followup_heading')} ({len(session.conversation_history)} turns)"):
            for turn in session.conversation_history[-4:]:
                st.markdown(f"**{turn.role.title()}:** {turn.content}")

    user_problem = st.text_area(
        get_text(lang, "problem_input_label"),
        key="problem_draft",
        placeholder=get_text(lang, "problem_input_placeholder"),
        height=120,
    )

    col_sub, col_regen, col_clr = st.columns([2.5, 1.2, 1])
    with col_sub:
        submitted = st.button(get_text(lang, "submit_btn"), type="primary", use_container_width=True)
    with col_regen:
        regenerated = st.button(
            get_text(lang, "regenerate_btn"),
            disabled=not bool(st.session_state.get("last_user_query")),
            use_container_width=True,
        )
    with col_clr:
        cleared = st.button(get_text(lang, "clear_chat_btn"), use_container_width=True)

    if cleared:
        st.session_state["user_session"] = store.clear_conversation(session)
        st.session_state["last_response"] = None
        st.session_state["last_user_query"] = ""
        st.rerun()

    active_query = None
    if submitted:
        active_query = user_problem
        st.session_state["last_user_query"] = user_problem
    elif regenerated and st.session_state.get("last_user_query"):
        active_query = st.session_state["last_user_query"]

    if active_query is not None:
        allowed, _retry = get_rate_limiter().allow_request(session.session_id)
        if not allowed:
            st.warning(get_text(lang, "rate_limited_error"))
        else:
            resp = engine.answer_problem(
                raw_query=active_query,
                language=lang,  # type: ignore[arg-type]
                mode=response_mode,  # type: ignore[arg-type]
                work_filter=work_filter,
                conversation_history=session.conversation_history,
            )
            st.session_state["last_response"] = resp
            if resp.status == "ok" and resp.primary_story is not None:
                updated_sess = store.append_conversation_turn(
                    session,
                    ConversationTurn(
                        role="user",
                        content=active_query.strip(),
                        story_id=resp.primary_story.story.story_id,
                        verse_ids=[v.verse_id for v in resp.supporting_verses],
                        themes=resp.detected_themes,
                    ),
                )
                updated_sess = store.append_conversation_turn(
                    updated_sess,
                    ConversationTurn(
                        role="assistant",
                        content=resp.generated_synthesis,
                        story_id=resp.primary_story.story.story_id,
                        verse_ids=[v.verse_id for v in resp.supporting_verses],
                        themes=resp.detected_themes,
                    ),
                )
                st.session_state["user_session"] = updated_sess

    if st.session_state.get("last_response") is not None:
        st.divider()
        _render_guidance_response(st.session_state["last_response"], lang, store)


def _render_library_page(corpus: VerifiedCorpus, lang: str) -> None:
    st.subheader(get_text(lang, "library_heading"))
    scope_options = {
        "all": get_text(lang, "scope_all"),
        "Bhagavad Gita": get_text(lang, "scope_gita"),
        "Valmiki Ramayana": get_text(lang, "scope_ramayana"),
        "Mahabharata": get_text(lang, "scope_mahabharata"),
        "Pancha Mahakavyas": get_text(lang, "scope_mahakavyas"),
    }
    selected_work = st.selectbox(
        get_text(lang, "scope_label"),
        options=list(scope_options.keys()),
        format_func=lambda k: scope_options[k],
    )
    from backend.app.retrieval.hybrid_retriever import _matches_work_filter

    filtered = [
        v
        for v in corpus.verses
        if _matches_work_filter(v.work, v.work_category, selected_work)
    ]
    st.caption(
        f"Showing {len(filtered)} verified verses "
        f"(Corpus totals: {corpus.report.verse_count} verses, {corpus.report.story_count} stories)."
    )
    for verse in filtered:
        with st.expander(f"{verse.canonical_ref} — {verse.section_name}"):
            _render_verse_card(verse, lang, compact=False)

    with st.expander(get_text(lang, "catalog_heading")):
        catalog_files = [
            ("Bhagavad Gita (18 Chapters)", CONFIG.data_dir / "bhagavad_gita" / "chapters_metadata.json"),
            ("Valmiki Ramayana (7 Kandas)", CONFIG.data_dir / "ramayana" / "kandas_metadata.json"),
            ("Mahabharata (18 Parvas)", CONFIG.data_dir / "mahabharata" / "parvas_metadata.json"),
            ("Sanskrit Pancha Mahakavyas (5 Works)", CONFIG.data_dir / "pancha_mahakavyas" / "mahakavyas_metadata.json"),
            ("Future Expansion Registry", CONFIG.data_dir / "future_collections.json"),
        ]
        for label, path in catalog_files:
            if path.exists():
                st.markdown(f"**{label}**")
                st.json(json.loads(path.read_text(encoding="utf-8")), expanded=False)


def _render_story_explorer_page(
    corpus: VerifiedCorpus, lang: str, theme_mode: str = "light"
) -> None:
    tab_stories, tab_graph = st.tabs(
        [get_text(lang, "story_explorer_heading"), get_text(lang, "kg_tab_label")]
    )
    with tab_stories:
        st.subheader(get_text(lang, "story_explorer_heading"))
        available_themes = sorted({t for s in corpus.stories for t in s.themes})
        available_chars = sorted({c for s in corpus.stories for c in s.characters})
        col_t, col_c = st.columns(2)
        with col_t:
            theme_choice = st.selectbox(
                get_text(lang, "filter_theme"),
                options=["all", *available_themes],
                format_func=lambda t: get_text(lang, "all_themes")
                if t == "all"
                else get_theme_label(t, lang),
            )
        with col_c:
            char_choice = st.selectbox(
                get_text(lang, "filter_character"),
                options=["all", *available_chars],
                format_func=lambda c: get_text(lang, "all_characters") if c == "all" else c,
            )
        stories: list[StoryRecord] = [
            s
            for s in corpus.stories
            if (theme_choice == "all" or theme_choice in s.themes)
            and (char_choice == "all" or char_choice in s.characters)
        ]
        for story in stories:
            with st.expander(f"{_localized(story.title, lang)} ({story.source_work})"):
                st.write(_localized(story.summary, lang))
                st.markdown(
                    f"**{get_text(lang, 'sec_connection')}:** {_localized(story.modern_applications, lang)}"
                )
                st.caption(
                    f"Section: {story.section} | Supporting verses: {', '.join(story.supporting_verse_ids)}"
                )

    with tab_graph:
        st.subheader(get_text(lang, "kg_heading"))
        kg = build_knowledge_graph(corpus)
        summary = kg.summary()
        st.caption(
            f"Nodes: {summary['total_nodes']} | Edges: {summary['total_edges']} | "
            + ", ".join(f"{k}: {v}" for k, v in sorted(summary["node_counts"].items()))
        )
        type_options = ["character", "theme", "concept", "scripture", "story", "verse"]
        col_nt, col_nd = st.columns(2)
        with col_nt:
            chosen_type = st.selectbox(get_text(lang, "kg_node_type_label"), options=type_options)
        matching_nodes = sorted(
            [n for n in kg.nodes.values() if n.node_type == chosen_type],
            key=lambda n: n.label,
        )
        with col_nd:
            chosen_node_id = st.selectbox(
                get_text(lang, "kg_select_node_label"),
                options=[n.node_id for n in matching_nodes],
                format_func=lambda nid: kg.nodes[nid].label if nid in kg.nodes else nid,
            )
        subgraph = kg.neighborhood(chosen_node_id, max_edges=18)
        svg_html = render_knowledge_graph_svg(subgraph, dark_mode=(theme_mode == "dark"))
        components.html(svg_html, height=440, scrolling=False)
        st.markdown(f"**{get_text(lang, 'kg_connections_label')} ({len(subgraph['edges'])})**")
        for edge in subgraph["edges"]:
            src_lbl = kg.nodes[edge["source"]].label
            tgt_lbl = kg.nodes[edge["target"]].label
            st.markdown(f"- **{src_lbl}** —`{edge['relation']}`→ **{tgt_lbl}**")


def _render_daily_page(corpus: VerifiedCorpus, lang: str) -> None:
    st.subheader(get_text(lang, "daily_heading"))
    bundle = get_daily_wisdom(corpus)
    if bundle is None:
        return
    st.caption(f"Date: `{bundle.day_iso}`")
    _render_verse_card(bundle.verse, lang, compact=False)
    if bundle.story is not None:
        st.markdown(f"### {get_text(lang, 'sec_story')}: {_localized(bundle.story.title, lang)}")
        st.write(_localized(bundle.story.summary, lang))
        st.markdown(f"**{get_text(lang, 'sec_reflection')}:** {_localized(bundle.story.reflection_question, lang)}")
    card_txt = format_shareable_wisdom_card(bundle, lang)
    st.download_button(
        label=get_text(lang, "share_card_btn"),
        data=card_txt,
        file_name=f"arm_swadhyaya_daily_{bundle.day_iso}.txt",
        mime="text/plain",
    )


def _render_characters_page(corpus: VerifiedCorpus, lang: str) -> None:
    st.subheader(get_text(lang, "characters_heading"))
    st.info(get_text(lang, "characters_notice"))
    profiles = build_character_profiles(corpus)
    if not profiles:
        return
    selected_name = st.selectbox("Character", options=list(profiles.keys()))
    prof = profiles[selected_name]
    st.markdown(f"**Works:** {', '.join(prof.works)}")
    theme_badges = " ".join(
        f"<span class='adhi-badge'>{get_theme_label(t, lang)}</span>" for t in prof.themes
    )
    st.markdown(theme_badges, unsafe_allow_html=True)
    for st_rec in prof.stories:
        with st.expander(f"{_localized(st_rec.title, lang)} ({st_rec.source_work})"):
            st.markdown(f"**Conflict:** {_localized(st_rec.central_conflict, lang)}")
            st.markdown(f"**Decisions:** {_localized(st_rec.decisions_taken, lang)}")
            st.markdown(f"**Consequences:** {_localized(st_rec.consequences, lang)}")
    for v_rec in prof.verses:
        with st.expander(f"{v_rec.canonical_ref}"):
            _render_verse_card(v_rec, lang, compact=True)


def _render_journal_page(store: PrivacySessionStore, lang: str) -> None:
    st.subheader(get_text(lang, "journal_heading"))
    session = st.session_state["user_session"]
    if not session.consent_granted:
        st.info(get_text(lang, "consent_needed_notice"))

    cat_map = get_text(lang, "journal_cats")
    selected_cat = st.selectbox(
        get_text(lang, "journal_cat_label"),
        options=list(cat_map.keys()),
        format_func=lambda k: cat_map[k],
    )
    note_txt = st.text_area(get_text(lang, "reflection_note_label"), height=110, key="journal_note_box")
    if st.button(get_text(lang, "save_reflection_btn"), key="journal_save_btn"):
        if note_txt.strip():
            st.session_state["user_session"] = store.add_reflection(
                session=session,
                note=note_txt,
                themes=[],
                category=selected_cat,
            )
            st.success(get_text(lang, "saved_feedback"))

    reflections = st.session_state["user_session"].reflections
    if reflections:
        for r in reversed(reflections):
            cat_label = cat_map.get(r.category, r.category)
            st.markdown(f"- **[{cat_label}]** `{r.created_at[:19]}` — {r.note}")


def _render_learning_page(
    corpus: VerifiedCorpus, store: PrivacySessionStore, lang: str
) -> None:
    st.subheader(get_text(lang, "learning_heading"))
    track = st.selectbox(
        get_text(lang, "learning_track"),
        options=["all", "beginner", "philosophical"],
    )
    cards = build_flashcards(corpus, track=track)
    st.caption(f"Flashcards in track: {len(cards)}")
    for idx, card in enumerate(cards[:6]):
        with st.expander(f"Card {idx + 1}: {card.verse.canonical_ref} ({card.track})"):
            _render_verse_card(card.verse, lang, compact=True)

    st.divider()
    questions = build_verified_quiz(corpus, lang=lang)
    if questions:
        answers: dict[str, int] = {}
        for q in questions:
            choice = st.radio(
                q.prompt,
                options=list(range(len(q.options))),
                format_func=lambda i, opts=q.options: opts[i],
                key=q.question_id,
            )
            answers[q.question_id] = choice
        if st.button(get_text(lang, "learning_check_btn"), type="primary"):
            score = sum(1 for q in questions if answers.get(q.question_id) == q.correct_index)
            st.session_state["user_session"] = store.record_quiz_score(
                st.session_state["user_session"], score=score, total=len(questions)
            )
            st.success(f"Score: {score} / {len(questions)}")
            for q in questions:
                st.caption(q.explanation)


def _render_multimodal_page(
    engine: StoryGuidanceEngine, store: PrivacySessionStore, lang: str
) -> None:
    st.subheader(get_text(lang, "multimodal_heading"))
    ocr_caps = get_ocr_capabilities()
    speech_caps = get_speech_capabilities()
    st.caption(
        f"Local Engines — OpenCV: `{ocr_caps.opencv_available}` | "
        f"Tesseract: `{ocr_caps.tesseract_available}` | "
        f"TrOCR Cached: `{ocr_caps.trocr_cached}` | "
        f"faster-whisper: `{speech_caps.faster_whisper_available}`"
    )

    if "multimodal_draft" not in st.session_state:
        st.session_state["multimodal_draft"] = ""

    tab_voice, tab_ocr, tab_doc = st.tabs(
        [
            get_text(lang, "voice_heading"),
            get_text(lang, "ocr_heading"),
            get_text(lang, "doc_heading"),
        ]
    )

    with tab_voice:
        audio_val = st.audio_input(get_text(lang, "voice_heading"))
        if audio_val is not None:
            t_res = transcribe_audio_bytes(audio_val.getvalue(), language=lang)
            if t_res.status == "ok":
                st.session_state["multimodal_draft"] = t_res.transcript
                st.success(f"Transcribed ({t_res.duration_seconds}s via {t_res.backend_used}).")
            else:
                st.info(t_res.message)

    with tab_ocr:
        img_file = st.file_uploader(
            get_text(lang, "ocr_heading"),
            type=["png", "jpg", "jpeg"],
            key="ocr_uploader",
        )
        if img_file is not None:
            raw_bytes = img_file.getvalue()
            scan = scan_handwritten_image(raw_bytes, language=lang)
            if scan.preprocessed is not None:
                c1, c2 = st.columns(2)
                with c1:
                    st.image(raw_bytes, caption="Original Upload")
                with c2:
                    st.image(
                        scan.preprocessed.processed_image,
                        caption=f"Preprocessed ({scan.preprocessing_backend}, Otsu={scan.preprocessed.otsu_threshold})",
                    )
            for w in scan.warnings:
                st.warning(w)
            if scan.status == "ok":
                st.session_state["multimodal_draft"] = scan.extracted_text
                st.success(f"Extracted via {scan.backend_used}.")
            else:
                st.info(scan.message)

    with tab_doc:
        doc_file = st.file_uploader(
            get_text(lang, "doc_heading"),
            type=["txt", "pdf", "docx"],
            key="doc_uploader",
        )
        if doc_file is not None:
            doc_res = extract_from_uploaded_bytes(doc_file.name, doc_file.getvalue())
            if not doc_res.ok:
                st.error(f"Rejected upload: `{doc_res.error_code}`")
            else:
                if doc_res.injection_stripped:
                    st.warning("Suspicious instruction-like lines were stripped from the uploaded document.")
                for w in doc_res.warnings:
                    st.info(w)
                if doc_res.extracted_text:
                    st.session_state["multimodal_draft"] = doc_res.extracted_text
                    st.success(f"Extracted {doc_res.char_count} characters in memory (not saved to disk).")

    st.divider()
    confirmed_text = st.text_area(
        get_text(lang, "review_confirm_label"),
        key="multimodal_draft",
        height=120,
    )
    if st.button(get_text(lang, "submit_confirmed_btn"), type="primary"):
        resp = engine.answer_problem(
            raw_query=confirmed_text,
            language=lang,  # type: ignore[arg-type]
            mode="detailed",
            conversation_history=st.session_state["user_session"].conversation_history,
        )
        _render_guidance_response(resp, lang, store)


def _render_saved_privacy_page(
    corpus: VerifiedCorpus, store: PrivacySessionStore, lang: str
) -> None:
    st.subheader(get_text(lang, "privacy_heading"))
    session = st.session_state["user_session"]

    if session.consent_granted:
        st.success(get_text(lang, "privacy_consented_status"))
    else:
        st.info(get_text(lang, "privacy_ephemeral_status"))

    consent_checked = st.checkbox(
        get_text(lang, "privacy_consent_checkbox"),
        value=session.consent_granted,
    )
    if consent_checked != session.consent_granted:
        session = store.set_consent(session, consent_checked)
        st.session_state["user_session"] = session
        st.rerun()

    st.caption(f"Anonymous Session ID: `{session.session_id[:10]}...` (no personal identity stored)")

    st.markdown(f"**Saved Stories ({len(session.saved_story_ids)}):**")
    for sid in session.saved_story_ids:
        st_rec = corpus.get_story(sid)
        if st_rec:
            st.markdown(f"- **{_localized(st_rec.title, lang)}** ({st_rec.source_work})")

    st.markdown(f"**Saved Verses ({len(session.saved_verse_ids)}):**")
    for vid in session.saved_verse_ids:
        v_rec = corpus.get_verse(vid)
        if v_rec:
            st.markdown(f"- **{v_rec.canonical_ref}**: {_localized(v_rec.meanings, lang)}")

    reflection_text = st.text_area(get_text(lang, "reflection_note_label"), height=90)
    if st.button(get_text(lang, "save_reflection_btn")):
        if reflection_text.strip():
            st.session_state["user_session"] = store.add_reflection(
                session=st.session_state["user_session"],
                note=reflection_text,
                themes=[],
            )
            st.success(get_text(lang, "saved_feedback"))

    if st.session_state["user_session"].reflections:
        st.markdown(f"**Reflections ({len(st.session_state['user_session'].reflections)}):**")
        for r in st.session_state["user_session"].reflections:
            st.markdown(f"- `{r.created_at[:19]}` — {r.note}")

    col_exp, col_off, col_del = st.columns(3)
    with col_exp:
        export_payload = store.export_session_json(st.session_state["user_session"])
        st.download_button(
            label=get_text(lang, "export_btn"),
            data=export_payload,
            file_name="arm_swadhyaya_session_export.json",
            mime="application/json",
        )
    with col_off:
        offline_json = build_offline_corpus_bundle(corpus)
        st.download_button(
            label=get_text(lang, "offline_export_btn"),
            data=offline_json,
            file_name="arm_swadhyaya_offline_corpus.json",
            mime="application/json",
        )
    with col_del:
        if st.button(get_text(lang, "delete_btn")):
            store.delete_session(session.session_id)
            st.session_state["user_session"] = store.create_ephemeral_session(lang)
            st.session_state["last_response"] = None
            st.success(get_text(lang, "delete_done"))


def _render_about_page(corpus: VerifiedCorpus, lang: str) -> None:
    st.subheader(get_text(lang, "nav_about"))
    report = corpus.report
    st.markdown(
        f"- **Corpus Validation Status:** `{'VALID' if report.is_valid else 'ERRORS'}` "
        f"({report.verse_count} verified verses, {report.story_count} verified stories)\n"
        f"- **Generation Mode:** `{CONFIG.generation_mode}` (zero paid APIs, zero fabricated citations)\n"
        f"- **Phase 1 Cost:** ₹0"
    )
    if CONFIG.sources_path.exists():
        sources_data = json.loads(CONFIG.sources_path.read_text(encoding="utf-8"))
        for src in sources_data.get("sources", []):
            st.markdown(
                f"- **{src['title']}** — License: `{src['license']}` | "
                f"Status: `{src['verification_status']}` | {src['source_url']}"
            )


def _hero_art_tag(theme_mode: str) -> str:
    """Load bespoke non-watermarked hero artwork as inline base64 thumbnail if available."""
    filename = "hero-mandala-dark.jpg" if theme_mode == "dark" else "hero-temple-light.jpg"
    asset_path = PROJECT_ROOT / "frontend_react" / "public" / "assets" / filename
    if not asset_path.exists():
        return ""
    encoded = base64.b64encode(asset_path.read_bytes()).decode("ascii")
    return (
        f'<img class="adhi-hero-art" src="data:image/jpeg;base64,{encoded}" '
        f'alt="ARM SWADHYAYA AI artwork" />'
    )


def main() -> None:
    st.set_page_config(
        page_title="ARM SWADHYAYA AI — Ancient Wisdom. Modern Intelligence.",
        page_icon="🕉️",
        layout="wide",
    )
    _init_state()
    corpus, engine = get_corpus_and_engine()
    store = get_session_store()
    session = st.session_state["user_session"]

    with st.sidebar:
        st.markdown(
            "### 🕉️ ARM SWADHYAYA AI\n"
            "<span style='font-size:0.82rem;opacity:0.82;'>"
            "स्वाध्याय • స్వాధ్యాయం · Private session"
            "</span>",
            unsafe_allow_html=True,
        )
        lang = st.selectbox(
            get_text(session.preferred_language, "lang_select"),
            options=list(CONFIG.supported_languages),
            index=list(CONFIG.supported_languages).index(session.preferred_language),
            format_func=lambda code: LANGUAGE_NAMES[code],
        )
        if lang != session.preferred_language:
            session = session.model_copy(update={"preferred_language": lang})
            st.session_state["user_session"] = session

        theme_mode = st.radio(
            get_text(lang, "theme_select"),
            options=["light", "dark"],
            index=0 if session.theme_mode == "light" else 1,
            format_func=lambda m: get_text(lang, "theme_light")
            if m == "light"
            else get_text(lang, "theme_dark"),
        )
        large_text = st.checkbox(
            get_text(lang, "large_text_toggle"),
            value=session.accessibility_large_text,
        )
        if theme_mode != session.theme_mode or large_text != session.accessibility_large_text:
            st.session_state["user_session"] = session.model_copy(
                update={
                    "theme_mode": theme_mode,
                    "accessibility_large_text": large_text,
                }
            )

        nav_options = [
            "ask",
            "daily",
            "library",
            "stories",
            "characters",
            "journal",
            "learning",
            "multimodal",
            "saved",
            "about",
        ]
        nav_labels = {
            "ask": get_text(lang, "nav_ask"),
            "daily": get_text(lang, "nav_daily"),
            "library": get_text(lang, "nav_library"),
            "stories": get_text(lang, "nav_stories"),
            "characters": get_text(lang, "nav_characters"),
            "journal": get_text(lang, "nav_journal"),
            "learning": get_text(lang, "nav_learning"),
            "multimodal": get_text(lang, "nav_multimodal"),
            "saved": get_text(lang, "nav_saved"),
            "about": get_text(lang, "nav_about"),
        }
        page = st.radio(
            get_text(lang, "nav_label"),
            options=nav_options,
            format_func=lambda p: nav_labels[p],
        )

    _inject_brand_css(theme_mode=theme_mode, large_text=large_text)
    hero_art = _hero_art_tag(theme_mode)

    st.markdown(
        f"""
        <div class="adhi-hero">
            <div class="adhi-hero-text">
                <h1>🕉️ {get_text(lang, 'brand_title')}</h1>
                <p>{get_text(lang, 'brand_subtitle')}</p>
                <p style="font-size:0.9rem; opacity:0.9;">{get_text(lang, 'mission_line')}</p>
            </div>
            {hero_art}
        </div>
        <div class="adhi-boundary">{get_text(lang, 'boundary_banner')}</div>
        """,
        unsafe_allow_html=True,
    )

    if page == "ask":
        _render_ask_page(corpus, engine, store, lang)
    elif page == "daily":
        _render_daily_page(corpus, lang)
    elif page == "library":
        _render_library_page(corpus, lang)
    elif page == "stories":
        _render_story_explorer_page(corpus, lang, theme_mode=theme_mode)
    elif page == "characters":
        _render_characters_page(corpus, lang)
    elif page == "journal":
        _render_journal_page(store, lang)
    elif page == "learning":
        _render_learning_page(corpus, store, lang)
    elif page == "multimodal":
        _render_multimodal_page(engine, store, lang)
    elif page == "saved":
        _render_saved_privacy_page(corpus, store, lang)
    else:
        _render_about_page(corpus, lang)


if __name__ == "__main__":
    main()

