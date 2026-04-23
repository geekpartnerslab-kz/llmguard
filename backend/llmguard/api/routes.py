"""Core proxy routes: anonymize, deanonymize, chat completions."""

from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException

from .models import (
    AnonymizeRequest, AnonymizeResponse,
    DeanonymizeRequest, DeanonymizeResponse,
    ChatCompletionRequest,
)
from . import db

router = APIRouter(prefix="/v1", tags=["proxy"])


def get_pipeline():
    """Get the global anonymizer pipeline (lazy import to avoid circular)."""
    from .server import get_anonymizer, get_deanonymizer
    return get_anonymizer(), get_deanonymizer()


@router.post("/anonymize", response_model=AnonymizeResponse)
async def anonymize(req: AnonymizeRequest):
    """Anonymize text, replacing PII with placeholders."""
    anonymizer, _ = get_pipeline()
    result = anonymizer.anonymize(req.text, language=req.language)

    db.record_stats(requests=1, entities=len(result.entities_found))
    db.add_log(
        original_text=req.text,
        anonymized_text=result.text,
        entities_found=result.entities_found,
    )

    return AnonymizeResponse(
        anonymized_text=result.text,
        session_id=result.session_id,
        entities_found=result.entities_found,
    )


@router.post("/deanonymize", response_model=DeanonymizeResponse)
async def deanonymize(req: DeanonymizeRequest):
    """Restore original values from placeholders."""
    _, deanonymizer = get_pipeline()
    original = deanonymizer.deanonymize(req.text, req.session_id)
    return DeanonymizeResponse(original_text=original)


@router.post("/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    """OpenAI-compatible proxy with anonymization/deanonymization."""
    anonymizer, deanonymizer = get_pipeline()

    # Get active endpoint
    endpoints = db.get_endpoints()
    active = next((e for e in endpoints if e["is_active"]), None)
    if active is None:
        raise HTTPException(status_code=503, detail="No active LLM endpoint configured")

    # Anonymize all message contents
    session_ids = []
    anonymized_messages = []
    total_entities = 0

    for msg in req.messages:
        result = anonymizer.anonymize(msg.content)
        session_ids.append(result.session_id)
        total_entities += len(result.entities_found)
        anonymized_messages.append({"role": msg.role, "content": result.text})

    # Forward to LLM
    payload = {
        "model": req.model,
        "messages": anonymized_messages,
        "temperature": req.temperature,
    }
    if req.max_tokens:
        payload["max_tokens"] = req.max_tokens

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{active['url']}/v1/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {active['api_key']}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            llm_result = response.json()
    except httpx.HTTPError as e:
        db.add_log(
            original_text=str([m.content for m in req.messages]),
            anonymized_text=str(anonymized_messages),
            endpoint_name=active["name"],
            status="error",
        )
        raise HTTPException(status_code=502, detail=f"LLM API error: {e}")

    # Deanonymize response
    if "choices" in llm_result:
        for choice in llm_result["choices"]:
            content = choice.get("message", {}).get("content", "")
            # Apply deanonymization from all sessions
            for sid in session_ids:
                content = deanonymizer.deanonymize(content, sid)
            choice["message"]["content"] = content

    db.record_stats(requests=1, entities=total_entities)
    db.add_log(
        original_text=str([m.content for m in req.messages]),
        anonymized_text=str(anonymized_messages),
        llm_response=str(llm_result.get("choices", [])),
        endpoint_name=active["name"],
        entities_found=[{"total": total_entities}],
    )

    return llm_result


@router.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}
