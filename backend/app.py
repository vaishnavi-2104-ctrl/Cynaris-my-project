"""
FastAPI Application entry point.
Mounts all routers, configures CORS, logging, and starts DB on startup.
"""

import logging
import sys
import os

# Ensure project root is on sys.path for all imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database.database import init_db
from ai_engine.ollama_client import OllamaClient
from backend.core.middleware import LoggingMiddleware
from backend.api.routes import chat, models, memory, career, settings as settings_routes, tools
from shopsmart.routes import router as classifier_router

# ------------------------------------------------------------------ #
#  Logging
# ------------------------------------------------------------------ #
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ------------------------------------------------------------------ #
#  App
# ------------------------------------------------------------------ #
app = FastAPI(
    title="Local AI Assistant API",
    description=(
        "REST API for the Local AI Assistant powered by Ollama. "
        "Supports chat, memory management, tool calling, and CIA career guidance."
    ),
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow Streamlit frontend on any localhost port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501",
                   "http://localhost:3000", "http://localhost:8080", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)

# ------------------------------------------------------------------ #
#  Routers
# ------------------------------------------------------------------ #
app.include_router(chat.router, tags=["Chat"])
app.include_router(models.router, tags=["Models"])
app.include_router(memory.router, tags=["Memory"])
app.include_router(career.router, tags=["Career Guidance"])
app.include_router(settings_routes.router, tags=["Settings"])
app.include_router(tools.router, tags=["Tools"])
app.include_router(classifier_router)


# ------------------------------------------------------------------ #
#  Startup / Health
# ------------------------------------------------------------------ #
@app.on_event("startup")
async def startup():
    logger.info("Starting Local AI Assistant API v%s", settings.app_version)
    init_db()
    ollama = OllamaClient()
    if ollama.is_running():
        models_list = ollama.list_model_names()
        logger.info("Ollama online. Installed models: %s", models_list)
    else:
        logger.warning(
            "Ollama is NOT running at %s. "
            "Start it with: ollama serve",
            settings.ollama_base_url,
        )


@app.get("/health", tags=["Health"], summary="Application health check")
def health():
    ollama = OllamaClient()
    server_info = ollama.get_server_info()
    return {
        "success": True,
        "status": "healthy",
        "ollama_status": server_info["status"],
        "ollama_url": settings.ollama_base_url,
        "version": settings.app_version,
        "models_available": server_info.get("models", []),
    }


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.app_title,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }
