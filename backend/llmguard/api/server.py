"""FastAPI application — LLM Guard."""

from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ..core.vault import Vault
from ..core.anonymizer import AnonymizerPipeline
from ..core.deanonymizer import DeanonymizerPipeline
from . import db
from .routes import router as proxy_router
from .admin_routes import router as admin_router

app = FastAPI(
    title="LLM Guard",
    description="PII anonymization proxy for LLM interactions (Kazakhstan and Russia recognizers)",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
_vault = Vault()
_anonymizer: AnonymizerPipeline | None = None
_deanonymizer: DeanonymizerPipeline | None = None


def _init_pipeline():
    """Initialize or re-initialize the anonymization pipeline from config."""
    global _anonymizer, _deanonymizer

    # Load config from DB
    raw = db.get_config("pii_settings", "{}")
    settings = json.loads(raw)

    categories = settings.get("categories", [])
    enabled = [c["entity_type"] for c in categories if c.get("enabled", True)]
    if not enabled:
        enabled = None  # All enabled by default

    thresholds = {c["entity_type"]: c.get("threshold", 0.3) for c in categories}
    global_threshold = min(thresholds.values()) if thresholds else 0.3

    _anonymizer = AnonymizerPipeline(
        vault=_vault,
        enabled_entities=enabled,
        threshold=global_threshold,
        whitelist=settings.get("whitelist", []),
        blacklist=settings.get("blacklist", []),
    )
    _deanonymizer = DeanonymizerPipeline(vault=_vault)


def get_anonymizer() -> AnonymizerPipeline:
    if _anonymizer is None:
        _init_pipeline()
    return _anonymizer


def get_deanonymizer() -> DeanonymizerPipeline:
    if _deanonymizer is None:
        _init_pipeline()
    return _deanonymizer


def reload_anonymizer(settings: dict):
    """Hot-reload anonymizer with new settings."""
    global _anonymizer
    categories = settings.get("categories", [])
    enabled = [c["entity_type"] for c in categories if c.get("enabled", True)]
    if not enabled:
        enabled = None

    thresholds = {c["entity_type"]: c.get("threshold", 0.3) for c in categories}
    global_threshold = min(thresholds.values()) if thresholds else 0.3

    _anonymizer = AnonymizerPipeline(
        vault=_vault,
        enabled_entities=enabled,
        threshold=global_threshold,
        whitelist=settings.get("whitelist", []),
        blacklist=settings.get("blacklist", []),
    )


@app.on_event("startup")
async def startup():
    db.init_db()
    _init_pipeline()


# Register routers
app.include_router(proxy_router)
app.include_router(admin_router)
