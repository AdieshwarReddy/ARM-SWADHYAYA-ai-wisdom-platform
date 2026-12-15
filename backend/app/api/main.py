"""Stateless FastAPI backend service for ADHI TATTVA (Web, Mobile, and Future React Clients)."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.app.api.resilience import CircuitBreaker, PublicTTLCache
from backend.app.core.config import CONFIG
from backend.app.database.schemas import GuidanceResponse
from backend.app.personalization.daily_wisdom import get_daily_wisdom
from backend.app.personalization.knowledge_graph import build_knowledge_graph
from backend.app.retrieval.hybrid_retriever import _matches_work_filter
from backend.app.security.rate_limiter import SlidingWindowRateLimiter
from backend.app.stories.story_engine import StoryGuidanceEngine
from backend.app.validation.corpus_validator import (
    VerifiedCorpus,
    load_and_validate_corpus,
)


class GuidanceRequest(BaseModel):
    """Stateless reflective guidance request payload."""

    query: str = Field(min_length=1, max_length=2500)
    language: Literal["en", "te", "hi"] = "en"
    mode: Literal["detailed", "concise", "story_only", "research"] = "detailed"
    work_filter: str = "all"


class AppRuntimeState:
    """Shared process-level stateless dependencies."""

    def __init__(self, max_concurrent_inference: int = 32) -> None:
        self.corpus: VerifiedCorpus = load_and_validate_corpus()
        self.engine: StoryGuidanceEngine = StoryGuidanceEngine(self.corpus)
        self.knowledge_graph = build_knowledge_graph(self.corpus)
        self.public_cache = PublicTTLCache(max_items=512, ttl_seconds=3600.0)
        self.circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=30.0)
        self.rate_limiter = SlidingWindowRateLimiter(max_requests=60, window_seconds=60.0)
        self.inference_semaphore = asyncio.Semaphore(max_concurrent_inference)
        self.total_requests = 0
        self.shed_requests = 0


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

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:8501",
            "http://127.0.0.1:8501",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
            "http://localhost:8080",
            "http://127.0.0.1:8080",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-Session-Token"],
    )

    @app.middleware("http")
    async def security_headers_middleware(request: Request, call_next):
        resp: Response = await call_next(request)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        return resp

    frontend_dir = Path(CONFIG.data_dir).parent / "frontend"
    if frontend_dir.exists():
        app.mount("/pwa", StaticFiles(directory=str(frontend_dir), html=True), name="pwa")

    @app.get("/")
    def root() -> dict:
        return {
            "service": "ADHI TATTVA API",
            "version": CONFIG.version,
            "docs": "/docs",
            "pwa": "/pwa/" if frontend_dir.exists() else None,
            "health": "/health",
            "ready": "/ready",
            "endpoints": ["/v1/verses", "/v1/stories", "/v1/daily", "/v1/graph", "/v1/guidance"],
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

    @app.get("/v1/verses")
    def list_verses(
        response: Response,
        work: str = Query(default="all"),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=20, ge=1, le=100),
    ) -> dict:
        rt = get_runtime()
        cache_key = f"verses:{work}:{offset}:{limit}"
        cached = rt.public_cache.get(cache_key)
        response.headers["Cache-Control"] = "public, max-age=3600"
        if cached is not None:
            return cached

        filtered = [
            v.model_dump()
            for v in rt.corpus.verses
            if _matches_work_filter(v.work, v.work_category, work)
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

        client_key = x_session_token or (request.client.host if request.client else "anon")
        allowed, retry_after = rt.rate_limiter.allow_request(client_key)
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded",
                headers={"Retry-After": str(int(retry_after) + 1)},
            )

        # Bounded concurrency control with backpressure timeout
        try:
            await asyncio.wait_for(rt.inference_semaphore.acquire(), timeout=0.5)
        except asyncio.TimeoutError as exc:
            rt.shed_requests += 1
            raise HTTPException(
                status_code=503,
                detail="Server busy; public scripture endpoints remain available.",
                headers={"Retry-After": "2"},
            ) from exc

        try:
            result = await asyncio.to_thread(
                rt.engine.answer_problem,
                raw_query=req.query,
                language=req.language,
                mode=req.mode,
                work_filter=req.work_filter,
            )
            return result
        finally:
            rt.inference_semaphore.release()

    return app


app = create_app()
