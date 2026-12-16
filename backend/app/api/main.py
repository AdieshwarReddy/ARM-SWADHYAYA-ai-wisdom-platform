"""Stateless FastAPI backend service for ADHI TATTVA (Web, Mobile, and Future React Clients)."""

from __future__ import annotations

import asyncio
import base64
import io
import json
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.app.api.resilience import CircuitBreaker, PublicTTLCache
from backend.app.core.config import CONFIG
from backend.app.database.schemas import ConversationTurn, GuidanceResponse
from backend.app.database.session_store import PrivacySessionStore
from backend.app.ocr.document_processor import extract_from_uploaded_bytes
from backend.app.ocr.handwriting_ocr import get_ocr_capabilities, scan_handwritten_image
from backend.app.personalization.character_explorer import build_character_profiles
from backend.app.personalization.daily_wisdom import (
    build_offline_corpus_bundle,
    get_daily_wisdom,
)
from backend.app.personalization.knowledge_graph import build_knowledge_graph
from backend.app.personalization.learning_engine import (
    build_flashcards,
    build_verified_quiz,
)
from backend.app.personalization.library_overview import build_library_collections
from backend.app.retrieval.hybrid_retriever import _matches_work_filter
from backend.app.security.rate_limiter import SlidingWindowRateLimiter
from backend.app.speech.voice_input import get_speech_capabilities, transcribe_audio_bytes
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import (
    VerifiedCorpus,
    load_and_validate_corpus,
)


class HistoryTurnIn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2500)
    story_id: Optional[str] = None
    verse_ids: list[str] = Field(default_factory=list)
    themes: list[str] = Field(default_factory=list)


class GuidanceRequest(BaseModel):
    """Stateless reflective guidance request payload."""

    query: str = Field(min_length=1, max_length=2500)
    language: Literal["en", "te", "hi"] = "en"
    mode: Literal["detailed", "concise", "story_only", "research"] = "detailed"
    work_filter: str = "all"
    history: list[HistoryTurnIn] = Field(default_factory=list)


class DocumentUploadIn(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content_base64: str = Field(min_length=1, max_length=8_000_000)


class ImageOCRIn(BaseModel):
    image_base64: str = Field(min_length=1, max_length=8_000_000)
    language: Literal["en", "te", "hi"] = "en"
    rotate_degrees: Literal[0, 90, 180, 270] = 0


class VoiceUploadIn(BaseModel):
    audio_base64: str = Field(min_length=1, max_length=15_000_000)
    language: Literal["en", "te", "hi"] = "en"


class SessionCreateIn(BaseModel):
    language: Literal["en", "te", "hi"] = "en"


class SessionConsentIn(BaseModel):
    granted: bool


class SessionBookmarkIn(BaseModel):
    kind: Literal["story", "verse"]
    item_id: str = Field(min_length=1, max_length=120)
    action: Literal["add", "remove"] = "add"


class SessionReflectionIn(BaseModel):
    note: str = Field(min_length=1, max_length=2000)
    category: Literal[
        "gratitude",
        "daily_responsibilities",
        "emotional_reflection",
        "nishkama_karma",
        "attachments",
        "next_intentions",
    ] = "emotional_reflection"
    themes: list[str] = Field(default_factory=list)
    matched_story_id: Optional[str] = None


class SessionQuizIn(BaseModel):
    score: int = Field(ge=0, le=50)
    total: int = Field(ge=1, le=50)


class FeedbackIn(BaseModel):
    helpful: bool


class AppRuntimeState:
    """Shared process-level stateless dependencies."""

    def __init__(self, max_concurrent_inference: int = 12) -> None:
        self.corpus: VerifiedCorpus = load_and_validate_corpus()
        self.engine: StoryGuidanceEngine = StoryGuidanceEngine(self.corpus)
        self.knowledge_graph = build_knowledge_graph(self.corpus)
        self.session_store = PrivacySessionStore()
        self.public_cache = PublicTTLCache(max_items=512, ttl_seconds=3600.0)
        self.circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=30.0)
        self.rate_limiter = SlidingWindowRateLimiter(max_requests=60, window_seconds=60.0)
        self.ip_flood_limiter = SlidingWindowRateLimiter(max_requests=1500, window_seconds=60.0)
        self.inference_semaphore = asyncio.Semaphore(max_concurrent_inference)
        self.total_requests = 0
        self.shed_requests = 0
        self.feedback_helpful = 0
        self.feedback_corrections = 0


_STATE: Optional[AppRuntimeState] = None


def get_runtime() -> AppRuntimeState:
    global _STATE
    if _STATE is None:
        _STATE = AppRuntimeState()
    return _STATE


@asynccontextmanager
async def lifespan(_app: FastAPI):
    get_runtime()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="ADHI TATTVA API",
        version=CONFIG.version,
        description="Stateless, explainable, multilingual scripture & story intelligence API.",
        lifespan=lifespan,
    )

    default_origins = [
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:7860",
    ]
    extra_origins = [
        o.strip()
        for o in os.getenv("CORS_ALLOW_ORIGINS", "").split(",")
        if o.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[*default_origins, *extra_origins],
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type", "X-Session-Token"],
    )

    @app.middleware("http")
    async def security_headers_middleware(request: Request, call_next):
        resp: Response = await call_next(request)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = "geolocation=(), payment=()"
        req_path = request.url.path
        accept_hdr = request.headers.get("accept", "").lower()
        is_ui_frameable = req_path.startswith(("/app", "/pwa")) or (
            req_path == "/" and "text/html" in accept_hdr
        )
        if is_ui_frameable:
            resp.headers["Content-Security-Policy"] = (
                "frame-ancestors 'self' https://huggingface.co https://*.hf.space"
            )
        else:
            resp.headers["X-Frame-Options"] = "DENY"
        return resp

    frontend_dir = Path(CONFIG.data_dir).parent / "frontend"
    if frontend_dir.exists():
        app.mount("/pwa", StaticFiles(directory=str(frontend_dir), html=True), name="pwa")

    react_dist_dir = Path(CONFIG.data_dir).parent / "frontend_react" / "dist"
    if react_dist_dir.exists():
        app.mount("/app", StaticFiles(directory=str(react_dist_dir), html=True), name="react_app")

    @app.get("/")
    def root(request: Request):
        accept_hdr = request.headers.get("accept", "").lower()
        if "text/html" in accept_hdr and react_dist_dir.exists():
            return RedirectResponse(url="/app/", status_code=307)
        return {
            "service": "ADHI TATTVA API",
            "version": CONFIG.version,
            "docs": "/docs",
            "app": "/app/" if react_dist_dir.exists() else None,
            "pwa": "/pwa/" if frontend_dir.exists() else None,
            "health": "/health",
            "ready": "/ready",
            "endpoints": [
                "/v1/verses",
                "/v1/stories",
                "/v1/characters",
                "/v1/daily",
                "/v1/graph",
                "/v1/guidance",
                "/v1/learning/flashcards",
                "/v1/learning/quiz",
                "/v1/sources",
                "/v1/multimodal/ocr",
                "/v1/multimodal/voice",
                "/v1/multimodal/document",
                "/v1/session/create",
                "/v1/admin/telemetry",
            ],
        }

    @app.get("/health")
    def health() -> dict:
        rt = get_runtime()
        return {
            "status": "ok",
            "version": CONFIG.version,
            "corpus_valid": rt.corpus.report.is_valid,
            "circuit_breaker": rt.circuit_breaker.state,
        }

    @app.get("/ready")
    def ready() -> dict:
        rt = get_runtime()
        if not rt.corpus.report.is_valid or rt.corpus.report.verse_count == 0:
            raise HTTPException(status_code=503, detail="Corpus not ready")
        return {
            "ready": True,
            "verses": rt.corpus.report.verse_count,
            "stories": rt.corpus.report.story_count,
        }

    @app.get("/metrics/summary")
    def metrics_summary() -> dict:
        rt = get_runtime()
        return {
            "total_guidance_requests": rt.total_requests,
            "shed_requests": rt.shed_requests,
            "public_cache_hits": rt.public_cache.hits,
            "public_cache_misses": rt.public_cache.misses,
            "circuit_breaker_state": rt.circuit_breaker.state,
        }

    @app.get("/v1/library/collections")
    def library_collections(response: Response) -> dict:
        rt = get_runtime()
        cache_key = "library:collections"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached
        items = build_library_collections(rt.corpus)
        payload = {
            "corpus_verses": rt.corpus.report.verse_count,
            "corpus_stories": rt.corpus.report.story_count,
            "items": items,
        }
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/verses")
    def list_verses(
        response: Response,
        work: str = Query(default="all"),
        section: str = Query(default="all"),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=20, ge=1, le=200),
    ) -> dict:
        rt = get_runtime()
        cache_key = f"verses:{work}:{section}:{offset}:{limit}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached

        filtered = [
            v.model_dump()
            for v in rt.corpus.verses
            if _matches_work_filter(v.work, v.work_category, work)
            and (
                section == "all"
                or v.section_name == section
                or v.section_number == section
            )
        ]
        payload = {
            "total": len(filtered),
            "offset": offset,
            "limit": limit,
            "items": filtered[offset : offset + limit],
        }
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/verses/{verse_id}")
    def get_verse(verse_id: str, response: Response) -> dict:
        rt = get_runtime()
        cache_key = f"verse:{verse_id}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached
        verse = rt.corpus.get_verse(verse_id)
        if verse is None:
            raise HTTPException(status_code=404, detail="Verse not found")
        data = verse.model_dump()
        rt.public_cache.set(cache_key, data)
        return data

    @app.get("/v1/stories")
    def list_stories(
        response: Response,
        theme: str = Query(default="all"),
        work: str = Query(default="all"),
    ) -> dict:
        rt = get_runtime()
        cache_key = f"stories:{theme}:{work}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached

        items = [
            s.model_dump()
            for s in rt.corpus.stories
            if (theme == "all" or theme in s.themes)
            and _matches_work_filter(s.source_work, None, work)
        ]
        payload = {"total": len(items), "items": items}
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/daily")
    def daily_wisdom(response: Response) -> dict:
        rt = get_runtime()
        bundle = get_daily_wisdom(rt.corpus)
        if bundle is None:
            raise HTTPException(status_code=404, detail="No corpus records")
        response.headers["Cache-Control"] = "public, max-age=1800"
        return {
            "date": bundle.day_iso,
            "verse": bundle.verse.model_dump(),
            "story": bundle.story.model_dump() if bundle.story else None,
        }

    @app.get("/v1/graph")
    def graph_overview(
        response: Response,
        node_type: str = Query(default="all"),
        limit: int = Query(default=60, ge=1, le=250),
    ) -> dict:
        rt = get_runtime()
        cache_key = f"graph:{node_type}:{limit}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached

        kg = rt.knowledge_graph
        nodes = [
            n.to_dict()
            for n in kg.nodes.values()
            if node_type == "all" or n.node_type == node_type
        ][:limit]
        node_ids = {n["node_id"] for n in nodes}
        edges = [
            e.to_dict()
            for e in kg.edges
            if e.source in node_ids or e.target in node_ids
        ][:limit]
        payload = {"summary": kg.summary(), "nodes": nodes, "edges": edges}
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/graph/neighborhood/{node_id}")
    def graph_neighborhood(
        node_id: str,
        response: Response,
        max_edges: int = Query(default=30, ge=1, le=100),
    ) -> dict:
        rt = get_runtime()
        cache_key = f"graph_nb:{node_id}:{max_edges}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached

        sub = rt.knowledge_graph.neighborhood(node_id, max_edges=max_edges)
        if sub["center"] is None:
            raise HTTPException(status_code=404, detail="Graph node not found")
        rt.public_cache.set(cache_key, sub)
        return sub

    @app.get("/v1/research/cross-scripture")
    def research_cross_scripture(
        response: Response,
        theme: str = Query(default="fear_of_failure", min_length=2, max_length=64),
    ) -> dict:
        """Compare verified stories and passages across scriptures for a shared life theme."""
        rt = get_runtime()
        clean_theme = theme.strip().lower().replace(" ", "_")
        cache_key = f"cross_scripture:{clean_theme}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached

        bridges = rt.knowledge_graph.cross_work_bridges(clean_theme)
        stories_by_work: dict[str, list[dict]] = {}
        for st in rt.corpus.stories:
            if clean_theme in st.themes:
                stories_by_work.setdefault(st.source_work, []).append(st.model_dump())
        verses_by_work: dict[str, list[dict]] = {}
        for v in rt.corpus.verses:
            if clean_theme in v.themes:
                verses_by_work.setdefault(v.work, []).append(v.model_dump())

        payload = {
            "theme": clean_theme,
            "bridge_count": len(bridges),
            "bridges": bridges,
            "stories_by_work": stories_by_work,
            "verses_by_work": verses_by_work,
        }
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.post("/v1/guidance", response_model=GuidanceResponse)
    async def guidance(
        req: GuidanceRequest,
        request: Request,
        response: Response,
        x_session_token: Optional[str] = Header(default=None),
    ) -> GuidanceResponse:
        # Sensitive guidance answers must never be stored in shared/public caches.
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        rt.total_requests += 1

        client_ip = request.client.host if request.client else "anon"
        ip_ok, ip_retry = rt.ip_flood_limiter.allow_request(f"ip:{client_ip}")
        if not ip_ok:
            raise HTTPException(
                status_code=429,
                detail="IP flood limit exceeded",
                headers={"Retry-After": str(int(ip_retry) + 1)},
            )
        valid_token = (
            x_session_token
            if x_session_token and re.fullmatch(r"[A-Za-z0-9_-]{8,96}", x_session_token)
            else None
        )
        client_key = valid_token or f"ip:{client_ip}"
        allowed, retry_after = rt.rate_limiter.allow_request(client_key)
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded",
                headers={"Retry-After": str(int(retry_after) + 1)},
            )

        if not rt.circuit_breaker.allow():
            rt.shed_requests += 1
            raise HTTPException(
                status_code=503,
                detail="Guidance inference temporarily degraded; public scripture endpoints remain available.",
                headers={"Retry-After": "10"},
            )

        # Bounded concurrency control with fast fail-closed backpressure
        try:
            await asyncio.wait_for(rt.inference_semaphore.acquire(), timeout=2.0)
        except asyncio.TimeoutError as exc:
            rt.shed_requests += 1
            raise HTTPException(
                status_code=503,
                detail="Server busy; public scripture endpoints remain available.",
                headers={"Retry-After": "2"},
            ) from exc

        try:
            conv_turns = [
                ConversationTurn(
                    role=t.role,
                    content=t.content,
                    story_id=t.story_id,
                    verse_ids=t.verse_ids,
                    themes=t.themes,
                )
                for t in req.history[-4:]
            ]
            result = await asyncio.to_thread(
                rt.engine.answer_problem,
                raw_query=req.query,
                language=req.language,
                mode=req.mode,
                work_filter=req.work_filter,
                conversation_history=conv_turns or None,
            )
            rt.circuit_breaker.record_success()
            return result
        except Exception as exc:
            rt.circuit_breaker.record_failure()
            raise HTTPException(status_code=500, detail="Guidance inference error") from exc
        finally:
            rt.inference_semaphore.release()

    @app.get("/v1/characters")
    def list_characters(response: Response) -> dict:
        rt = get_runtime()
        cache_key = "characters:all"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached
        profiles = build_character_profiles(rt.corpus)
        items = []
        for p in profiles.values():
            c_node_id = f"char:{p.name.lower()}"
            nb = rt.knowledge_graph.neighborhood(c_node_id, max_edges=25)
            node_labels = {
                n["node_id"]: (n["label"], n["node_type"])
                for n in nb.get("nodes", [])
            }
            kg_relations = []
            for e in nb.get("edges", []):
                other_id = e["target"] if e["source"] == c_node_id else e["source"]
                lbl, ntype = node_labels.get(other_id, (other_id, "entity"))
                kg_relations.append(
                    {
                        "relation": e["relation"],
                        "target_label": lbl,
                        "target_type": ntype,
                    }
                )
            items.append(
                {
                    "name": p.name,
                    "works": p.works,
                    "themes": p.themes,
                    "stories": [s.model_dump() for s in p.stories],
                    "verses": [v.model_dump() for v in p.verses],
                    "kg_relations": kg_relations,
                }
            )
        payload = {
            "total": len(items),
            "items": items,
        }
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/learning/flashcards")
    def learning_flashcards(
        response: Response,
        track: Literal["all", "beginner", "philosophical"] = "all",
    ) -> dict:
        rt = get_runtime()
        cache_key = f"flashcards:{track}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached
        cards = build_flashcards(rt.corpus, track=track)
        payload = {
            "total": len(cards),
            "items": [{"track": c.track, "verse": c.verse.model_dump()} for c in cards],
        }
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/learning/quiz")
    def learning_quiz(
        response: Response,
        lang: Literal["en", "te", "hi"] = "en",
    ) -> dict:
        rt = get_runtime()
        cache_key = f"quiz:{lang}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached
        qs = build_verified_quiz(rt.corpus, lang=lang)
        payload = {
            "language": lang,
            "total": len(qs),
            "items": [
                {
                    "question_id": q.question_id,
                    "prompt": q.prompt,
                    "options": q.options,
                    "correct_index": q.correct_index,
                    "explanation": q.explanation,
                    "canonical_ref": q.canonical_ref,
                }
                for q in qs
            ],
        }
        rt.public_cache.set(cache_key, payload)
        return payload

    @app.get("/v1/sources")
    def get_sources(response: Response) -> dict:
        rt = get_runtime()
        cache_key = "sources:all"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached
        src = json.loads(CONFIG.sources_path.read_text(encoding="utf-8"))
        rt.public_cache.set(cache_key, src)
        return src

    @app.get("/v1/offline-bundle")
    def get_offline_bundle(response: Response) -> Response:
        rt = get_runtime()
        bundle_json = build_offline_corpus_bundle(rt.corpus)
        return Response(
            content=bundle_json,
            media_type="application/json",
            headers={
                "Cache-Control": "public, max-age=3600",
                "Content-Disposition": 'attachment; filename="adhi_tattva_offline_corpus.json"',
            },
        )

    @app.post("/v1/multimodal/document")
    def parse_document_upload(payload: DocumentUploadIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        try:
            raw_bytes = base64.b64decode(payload.content_base64, validate=True)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid base64 upload payload") from exc
        if len(raw_bytes) > 5 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Uploaded document exceeds 5 MB limit")
        res = extract_from_uploaded_bytes(payload.filename, raw_bytes)
        return {
            "ok": res.ok,
            "file_type": res.file_type,
            "extracted_text": res.extracted_text,
            "char_count": res.char_count,
            "injection_stripped": res.injection_stripped,
            "requires_ocr": res.requires_ocr,
            "error_code": res.error_code,
            "warnings": res.warnings,
        }

    @app.post("/v1/multimodal/ocr")
    def run_ocr_scan(payload: ImageOCRIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        try:
            raw_bytes = base64.b64decode(payload.image_base64, validate=True)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid base64 image payload") from exc
        if len(raw_bytes) > 5 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Uploaded image exceeds 5 MB limit")
        res = scan_handwritten_image(
            raw_bytes,
            language=payload.language,
            rotate_degrees=payload.rotate_degrees,
        )
        preproc_b64 = None
        if res.preprocessed is not None:
            buf = io.BytesIO()
            res.preprocessed.processed_image.save(buf, format="PNG")
            preproc_b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return {
            "status": res.status,
            "extracted_text": res.extracted_text,
            "backend_used": res.backend_used,
            "preprocessing_backend": res.preprocessing_backend,
            "otsu_threshold": res.preprocessed.otsu_threshold if res.preprocessed else None,
            "preprocessed_png_base64": preproc_b64,
            "requires_user_confirmation": res.requires_user_confirmation,
            "message": res.message,
            "warnings": res.warnings,
        }

    @app.post("/v1/multimodal/voice")
    def run_voice_transcription(payload: VoiceUploadIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        try:
            raw_bytes = base64.b64decode(payload.audio_base64, validate=True)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid base64 audio payload") from exc
        if len(raw_bytes) > 10 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Uploaded audio exceeds 10 MB limit")
        res = transcribe_audio_bytes(raw_bytes, language=payload.language)
        return {
            "status": res.status,
            "transcript": res.transcript,
            "duration_seconds": res.duration_seconds,
            "backend_used": res.backend_used,
            "requires_user_confirmation": res.requires_user_confirmation,
            "message": res.message,
            "warnings": res.warnings,
        }

    @app.post("/v1/session/create")
    def create_user_session(payload: SessionCreateIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.create_ephemeral_session(preferred_language=payload.language)
        return sess.model_dump()

    @app.get("/v1/session/{session_id}")
    def get_user_session(session_id: str, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return sess.model_dump()

    @app.post("/v1/session/{session_id}/consent")
    def update_user_consent(session_id: str, payload: SessionConsentIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        updated = rt.session_store.set_consent(sess, granted=payload.granted)
        return updated.model_dump()

    @app.post("/v1/session/{session_id}/bookmark")
    def update_user_bookmark(session_id: str, payload: SessionBookmarkIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        if payload.kind == "story":
            updated = (
                rt.session_store.save_story(sess, payload.item_id)
                if payload.action == "add"
                else rt.session_store.remove_story(sess, payload.item_id)
            )
        else:
            updated = (
                rt.session_store.save_verse(sess, payload.item_id)
                if payload.action == "add"
                else rt.session_store.remove_verse(sess, payload.item_id)
            )
        return updated.model_dump()

    @app.post("/v1/session/{session_id}/reflection")
    def add_user_reflection(session_id: str, payload: SessionReflectionIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        updated = rt.session_store.add_reflection(
            sess,
            note=payload.note,
            themes=payload.themes,
            matched_story_id=payload.matched_story_id,
            category=payload.category,
        )
        return updated.model_dump()

    @app.delete("/v1/session/{session_id}/reflection/{reflection_id}")
    def delete_user_reflection(
        session_id: str, reflection_id: str, response: Response
    ) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        updated = rt.session_store.delete_reflection(sess, reflection_id=reflection_id)
        return updated.model_dump()

    @app.post("/v1/session/{session_id}/quiz")
    def record_user_quiz(session_id: str, payload: SessionQuizIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        updated = rt.session_store.record_quiz_score(sess, score=payload.score, total=payload.total)
        return updated.model_dump()

    @app.get("/v1/session/{session_id}/export")
    def export_user_session(session_id: str) -> Response:
        rt = get_runtime()
        sess = rt.session_store.get_session(session_id)
        if sess is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return Response(
            content=rt.session_store.export_session_json(sess),
            media_type="application/json",
            headers={
                "Cache-Control": "private, no-store",
                "Content-Disposition": 'attachment; filename="adhi_tattva_session_export.json"',
            },
        )

    @app.delete("/v1/session/{session_id}")
    def delete_user_session(session_id: str, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        rt.session_store.delete_session(session_id)
        return {"deleted": True}

    @app.post("/v1/feedback")
    def record_aggregate_feedback(payload: FeedbackIn, response: Response) -> dict:
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        if payload.helpful:
            rt.feedback_helpful += 1
        else:
            rt.feedback_corrections += 1
        return {
            "recorded": True,
            "helpful_total": rt.feedback_helpful,
            "corrections_total": rt.feedback_corrections,
        }

    @app.get("/v1/admin/telemetry")
    def admin_telemetry(response: Response) -> dict:
        """Privacy-safe aggregate operations & corpus telemetry (never exposes private user data)."""
        response.headers["Cache-Control"] = "private, no-store"
        rt = get_runtime()
        ocr_caps = get_ocr_capabilities()
        speech_caps = get_speech_capabilities()
        return {
            "privacy_notice": "Aggregate counters only — private problems and user session payloads are never exposed.",
            "corpus": {
                "valid": rt.corpus.report.is_valid,
                "verses": rt.corpus.report.verse_count,
                "stories": rt.corpus.report.story_count,
                "kg_nodes": rt.knowledge_graph.summary()["total_nodes"],
                "kg_edges": rt.knowledge_graph.summary()["total_edges"],
            },
            "runtime": {
                "retrieval_strategy": "hybrid_rrf_reranked" if rt.engine.retriever.reranker_available else "hybrid_rrf",
                "semantic_backend": rt.engine.retriever.semantic_backend_name,
                "generation_mode": CONFIG.generation_mode,
                "session_encryption_at_rest": "fernet_aes128_hmac_sha256",
                "circuit_breaker_state": rt.circuit_breaker.state,
                "total_guidance_requests": rt.total_requests,
                "shed_requests": rt.shed_requests,
                "public_cache_hits": rt.public_cache.hits,
                "public_cache_misses": rt.public_cache.misses,
                "feedback_helpful": rt.feedback_helpful,
                "feedback_corrections": rt.feedback_corrections,
            },
            "capabilities": {
                "opencv": ocr_caps.opencv_available,
                "tesseract": ocr_caps.tesseract_available,
                "trocr_cached": ocr_caps.trocr_cached,
                "faster_whisper": speech_caps.faster_whisper_available,
                "openai_whisper": speech_caps.openai_whisper_available,
            },
            "cost_inr": 0,
        }

    return app


app = create_app()
