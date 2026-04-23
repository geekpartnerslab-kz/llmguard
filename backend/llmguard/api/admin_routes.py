"""Admin API routes for frontend: config, logs, stats, playground."""

from __future__ import annotations

import json
import time
import csv
import io
import re
import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from .models import (
    PiiSettingsResponse, PiiSettingsUpdate, PiiCategoryConfig,
    CustomRule, LlmEndpoint, EndpointTestResult,
    StatsResponse, LogsResponse, LogEntry,
    PlaygroundAnonymizeRequest, PlaygroundChatRequest,
    AnonymizeResponse,
)
from . import db
from ..recognizers.registry import ALL_RECOGNIZERS

router = APIRouter(prefix="/api/v1", tags=["admin"])

_start_time = time.time()


# --- Stats ---

@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    summary = db.get_stats_summary()
    return StatsResponse(
        **summary,
        uptime_seconds=time.time() - _start_time,
    )


@router.get("/stats/history")
async def get_stats_history(hours: int = Query(24, ge=1, le=720)):
    return db.get_stats_history(hours)


# --- PII Config ---

@router.get("/config/pii", response_model=PiiSettingsResponse)
async def get_pii_config():
    raw = db.get_config("pii_settings", "{}")
    settings = json.loads(raw)

    # Build categories from registry + stored config
    stored_cats = {c["entity_type"]: c for c in settings.get("categories", [])}
    categories = []
    for entity_type in ALL_RECOGNIZERS:
        if entity_type in stored_cats:
            categories.append(PiiCategoryConfig(**stored_cats[entity_type]))
        else:
            categories.append(PiiCategoryConfig(entity_type=entity_type))

    return PiiSettingsResponse(
        categories=categories,
        whitelist=settings.get("whitelist", []),
        blacklist=settings.get("blacklist", []),
    )


@router.put("/config/pii", response_model=PiiSettingsResponse)
async def update_pii_config(update: PiiSettingsUpdate):
    raw = db.get_config("pii_settings", "{}")
    settings = json.loads(raw)

    if update.categories is not None:
        settings["categories"] = [c.model_dump() for c in update.categories]
    if update.whitelist is not None:
        settings["whitelist"] = update.whitelist
    if update.blacklist is not None:
        settings["blacklist"] = update.blacklist

    db.set_config("pii_settings", json.dumps(settings))

    # Hot-reload anonymizer
    from .server import reload_anonymizer
    reload_anonymizer(settings)

    return await get_pii_config()


# --- Whitelist / Blacklist ---

@router.get("/config/whitelist")
async def get_whitelist():
    settings = json.loads(db.get_config("pii_settings", "{}"))
    return {"whitelist": settings.get("whitelist", [])}


@router.put("/config/whitelist")
async def update_whitelist(data: dict):
    settings = json.loads(db.get_config("pii_settings", "{}"))
    settings["whitelist"] = data.get("whitelist", [])
    db.set_config("pii_settings", json.dumps(settings))
    return {"whitelist": settings["whitelist"]}


@router.get("/config/blacklist")
async def get_blacklist():
    settings = json.loads(db.get_config("pii_settings", "{}"))
    return {"blacklist": settings.get("blacklist", [])}


@router.put("/config/blacklist")
async def update_blacklist(data: dict):
    settings = json.loads(db.get_config("pii_settings", "{}"))
    settings["blacklist"] = data.get("blacklist", [])
    db.set_config("pii_settings", json.dumps(settings))
    return {"blacklist": settings["blacklist"]}


# --- Custom Rules ---

@router.get("/config/rules")
async def get_rules():
    return db.get_custom_rules()


@router.post("/config/rules")
async def create_rule(rule: CustomRule):
    rule_id = db.add_custom_rule(rule.model_dump())
    return {"id": rule_id, **rule.model_dump()}


@router.put("/config/rules/{rule_id}")
async def update_rule(rule_id: str, rule: CustomRule):
    ok = db.update_custom_rule(rule_id, rule.model_dump())
    if not ok:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"id": rule_id, **rule.model_dump()}


@router.delete("/config/rules/{rule_id}")
async def delete_rule(rule_id: str):
    ok = db.delete_custom_rule(rule_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"deleted": True}


# --- Endpoints ---

@router.get("/config/endpoints")
async def get_endpoints():
    eps = db.get_endpoints()
    # Mask API keys
    for ep in eps:
        if ep.get("api_key"):
            ep["api_key"] = ep["api_key"][:8] + "..." if len(ep["api_key"]) > 8 else "***"
    return eps


@router.post("/config/endpoints")
async def create_endpoint(ep: LlmEndpoint):
    ep_id = db.add_endpoint(ep.model_dump())
    return {"id": ep_id, **ep.model_dump()}


@router.put("/config/endpoints/{ep_id}")
async def update_endpoint(ep_id: str, ep: LlmEndpoint):
    ok = db.update_endpoint(ep_id, ep.model_dump())
    if not ok:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return {"id": ep_id, **ep.model_dump()}


@router.delete("/config/endpoints/{ep_id}")
async def delete_endpoint(ep_id: str):
    ok = db.delete_endpoint(ep_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return {"deleted": True}


@router.post("/config/endpoints/{ep_id}/test", response_model=EndpointTestResult)
async def test_endpoint(ep_id: str):
    eps = db.get_endpoints()
    ep = next((e for e in eps if e["id"] == ep_id), None)
    if ep is None:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                ep["url"],
                headers={"Authorization": f"Bearer {ep['api_key']}"},
            )
            latency = (time.time() - start) * 1000
            return EndpointTestResult(
                success=resp.status_code < 500,
                message=f"HTTP {resp.status_code}",
                latency_ms=round(latency, 1),
            )
    except Exception as e:
        return EndpointTestResult(
            success=False,
            message=str(e),
            latency_ms=None,
        )


# --- Logs ---

@router.get("/logs", response_model=LogsResponse)
async def get_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    items, total = db.get_logs(page, page_size)
    return LogsResponse(
        items=[LogEntry(**item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/logs/export")
async def export_logs():
    items, _ = db.get_logs(page=1, page_size=10000)

    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["id", "timestamp", "original_text", "anonymized_text",
                     "endpoint_name", "status", "entities_found"],
    )
    writer.writeheader()
    for item in items:
        item["entities_found"] = json.dumps(item["entities_found"])
        writer.writerow({k: item.get(k, "") for k in writer.fieldnames})

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=llmguard_logs.csv"},
    )


@router.get("/logs/{log_id}")
async def get_log_detail(log_id: str):
    log = db.get_log_by_id(log_id)
    if log is None:
        raise HTTPException(status_code=404, detail="Log not found")
    return LogEntry(**log)


# --- Playground ---

@router.post("/playground/anonymize", response_model=AnonymizeResponse)
async def playground_anonymize(req: PlaygroundAnonymizeRequest):
    from .server import get_anonymizer
    anonymizer = get_anonymizer()
    result = anonymizer.anonymize(req.text, language=req.language)
    return AnonymizeResponse(
        anonymized_text=result.text,
        session_id=result.session_id,
        entities_found=result.entities_found,
    )


@router.post("/playground/chat")
async def playground_chat(req: PlaygroundChatRequest):
    from .server import get_anonymizer, get_deanonymizer
    anonymizer = get_anonymizer()
    deanonymizer = get_deanonymizer()

    # Anonymize
    result = anonymizer.anonymize(req.text, language=req.language)

    # Get endpoint
    endpoints = db.get_endpoints()
    if req.endpoint_id:
        ep = next((e for e in endpoints if e["id"] == req.endpoint_id), None)
    else:
        ep = next((e for e in endpoints if e["is_active"]), None)

    if ep is None:
        return {
            "anonymized_text": result.text,
            "entities_found": result.entities_found,
            "llm_response": "(No active endpoint configured)",
            "deanonymized_response": "(No active endpoint configured)",
            "session_id": result.session_id,
        }

    # Call LLM
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            payload = {
                "model": req.model or ep["default_model"],
                "messages": [{"role": "user", "content": result.text}],
            }
            resp = await client.post(
                f"{ep['url']}/v1/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {ep['api_key']}",
                    "Content-Type": "application/json",
                },
            )
            resp.raise_for_status()
            llm_data = resp.json()
            llm_text = llm_data["choices"][0]["message"]["content"]
    except Exception as e:
        llm_text = f"Error: {e}"

    # Deanonymize
    restored = deanonymizer.deanonymize(llm_text, result.session_id)

    db.record_stats(requests=1, entities=len(result.entities_found))

    return {
        "anonymized_text": result.text,
        "entities_found": result.entities_found,
        "llm_response": llm_text,
        "deanonymized_response": restored,
        "session_id": result.session_id,
    }
