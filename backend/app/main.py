from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, load_settings
from app.core.db import build_engine
from app.core.errors import register_error_handlers
from app.core.health import router as health_router
from app.core.logging import RequestLoggingMiddleware, configure_logging
from app.modules.career_profile.router import router as career_profile_router
from app.modules.identity.router import router as identity_router
from app.modules.jira.router import router as jira_router
from app.modules.roadmap.router import router as roadmap_router
from app.modules.skills.router import router as skills_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the app. A factory lets tests pass their own settings."""
    settings = settings or load_settings()
    configure_logging(settings)
    engine = build_engine(settings)  # lazy: does not connect yet

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(
        title="Career Assistant API",
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.state.settings = settings
    app.state.session_factory = sessionmaker(engine, expire_on_commit=False)
    app.add_middleware(RequestLoggingMiddleware)
    register_error_handlers(app)
    app.include_router(health_router, prefix="/api")
    app.include_router(identity_router, prefix="/api")
    app.include_router(career_profile_router, prefix="/api")
    app.include_router(skills_router, prefix="/api")
    app.include_router(roadmap_router, prefix="/api")
    app.include_router(jira_router, prefix="/api")
    return app
