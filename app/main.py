from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.links import router as links_router
from app.api.redirect import router as redirect_router
from app.api.shorten import router as shorten_router
from app.core.config import settings
from app.db.session import init_db
from app.middleware.security import SecurityHeadersMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="URL Shortener",
        description="A production-ready URL shortener with analytics.",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Security headers
    app.add_middleware(SecurityHeadersMiddleware)

    # Routers
    app.include_router(shorten_router)
    app.include_router(redirect_router)
    app.include_router(links_router, prefix="/api")

    return app


app = create_app()
