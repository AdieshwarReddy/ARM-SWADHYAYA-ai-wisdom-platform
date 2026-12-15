"""Grounded answer synthesizer supporting local zero-budget LLM or extractive fallback."""

from __future__ import annotations

import json
import logging
import os
import urllib.request
from dataclasses import dataclass
from typing import Callable, Optional

from backend.app.core.i18n import get_theme_label
from backend.app.database.schemas import RetrievedStory, VerseRecord
from backend.app.generation.context_builder import GroundedContext

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GeneratedDraft:
    """Raw draft output produced either by local LLM inference or extractive fallback."""

    narrative_text: str
    generation_mode: str  # "local_rag_llm" | "extractive_grounded"
    used_fallback: bool
    fallback_reason: Optional[str] = None


def _localized(obj, lang: str) -> str:
    return getattr(obj, lang, getattr(obj, "en", ""))


def build_extractive_narrative(
    language: str,
    mode: str,
    detected_themes: list[str],
    primary_story: RetrievedStory,
    supporting_verses: list[VerseRecord],
    is_followup: bool = False,
) -> str:
    """Deterministic, zero-hallucination narrative built solely from verified records."""
    story = primary_story.story
    theme_names = ", ".join(get_theme_label(t, language) for t in detected_themes)
    situation_txt = _localized(story.situation, language)
    summary_txt = _localized(story.summary, language)
    modern_txt = _localized(story.modern_applications, language)
    interp_txt = _localized(story.traditional_interpretation, language)
    primary_ref = supporting_verses[0].canonical_ref if supporting_verses else story.section

    if mode == "story_only":
        return summary_txt

    if mode == "concise":
        if language == "te":
            return f"ప్రధాన అంశాలు: {theme_names}. ప్రామాణిక సూచన ({primary_ref}): {modern_txt}"
        if language == "hi":
            return f"मुख्य विषय: {theme_names}। प्रामाणिक संदर्भ ({primary_ref}): {modern_txt}"
        return f"Key themes: {theme_names}. Grounded insight ({primary_ref}): {modern_txt}"

    if mode == "research":
        if language == "te":
            return (
                f"పరిశోధన సారాంశం ({story.source_work} — {story.edition}): {situation_txt} "
                f"సంప్రదాయ వ్యాఖ్యానం: {interp_txt} ఆధారిత శ్లోకాలు: {', '.join(v.canonical_ref for v in supporting_verses)}."
            )
        if language == "hi":
            return (
                f"शोध सारांश ({story.source_work} — {story.edition}): {situation_txt} "
                f"पारंपरिक व्याख्या: {interp_txt} प्रमाणित श्लोक: {', '.join(v.canonical_ref for v in supporting_verses)}."
            )
        return (
            f"Research synthesis ({story.source_work} — {story.edition}): {situation_txt} "
            f"Traditional context: {interp_txt} Verified passages: {', '.join(v.canonical_ref for v in supporting_verses)}."
        )

    # Detailed mode
    prefix = ""
    if is_followup:
        if language == "te":
            prefix = "మీ తదుపరి ప్రశ్న ఆధారంగా — "
        elif language == "hi":
            prefix = "आपके अनुवर्ती प्रश्न के संदर्भ में — "
        else:
            prefix = "Following up on our reflection — "

    if language == "te":
        return f"{prefix}గుర్తించిన అంశాలు: {theme_names}. {situation_txt} ({primary_ref}) {modern_txt}"
    if language == "hi":
        return f"{prefix}पहचाने गए विषय: {theme_names}। {situation_txt} ({primary_ref}) {modern_txt}"
    return f"{prefix}Recognized themes: {theme_names}. {situation_txt} ({primary_ref}) {modern_txt}"


class GroundedRAGGenerator:
    """Calls an optional local zero-budget LLM endpoint, falling back safely to extractive mode."""

    def __init__(
        self,
        local_endpoint: Optional[str] = None,
        local_model: str = "qwen2.5:1.5b",
        llm_callable: Optional[Callable[[str], str]] = None,
        timeout_sec: float = 8.0,
    ) -> None:
        self.local_endpoint = (
            local_endpoint
            if local_endpoint is not None
            else os.getenv("LOCAL_LLM_ENDPOINT", "").strip()
        )
        self.local_model = os.getenv("LOCAL_LLM_MODEL", local_model)
        self._llm_callable = llm_callable
        self.timeout_sec = timeout_sec

    def generate(
        self,
        context: GroundedContext,
        language: str,
        mode: str,
        detected_themes: list[str],
        primary_story: RetrievedStory,
        supporting_verses: list[VerseRecord],
        is_followup: bool = False,
    ) -> GeneratedDraft:
        """Attempt local RAG generation when configured; otherwise return extractive fallback."""
        extractive = build_extractive_narrative(
            language=language,
            mode=mode,
            detected_themes=detected_themes,
            primary_story=primary_story,
            supporting_verses=supporting_verses,
            is_followup=is_followup,
        )

        if self._llm_callable is not None:
            try:
                raw_text = (self._llm_callable(context.prompt_text) or "").strip()
                if raw_text:
                    return GeneratedDraft(
                        narrative_text=raw_text,
                        generation_mode="local_rag_llm",
                        used_fallback=False,
                    )
            except Exception as exc:
                logger.warning("Local LLM callable failed (%s); using extractive fallback.", type(exc).__name__)
                return GeneratedDraft(
                    narrative_text=extractive,
                    generation_mode="extractive_grounded",
                    used_fallback=True,
                    fallback_reason=f"local_llm_error:{type(exc).__name__}",
                )

        if self.local_endpoint:
            try:
                text = self._call_local_openai_compatible(context.prompt_text)
                if text:
                    return GeneratedDraft(
                        narrative_text=text,
                        generation_mode="local_rag_llm",
                        used_fallback=False,
                    )
            except Exception as exc:
                logger.info("Local endpoint unavailable (%s); using extractive fallback.", type(exc).__name__)
                return GeneratedDraft(
                    narrative_text=extractive,
                    generation_mode="extractive_grounded",
                    used_fallback=True,
                    fallback_reason=f"endpoint_unavailable:{type(exc).__name__}",
                )

        return GeneratedDraft(
            narrative_text=extractive,
            generation_mode="extractive_grounded",
            used_fallback=True,
            fallback_reason="no_local_llm_configured",
        )

    def _call_local_openai_compatible(self, prompt: str) -> str:
        """Call a strictly local OpenAI-compatible server (e.g., Ollama on localhost)."""
        if not (
            self.local_endpoint.startswith("http://127.0.0.1")
            or self.local_endpoint.startswith("http://localhost")
        ):
            raise ValueError("Only local loopback LLM endpoints are permitted under zero-budget policy.")
        payload = json.dumps(
            {
                "model": self.local_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "max_tokens": 350,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            self.local_endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"].strip()

