"""Pydantic-модели для API."""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


# --- Proxy/Anonymize ---

class AnonymizeRequest(BaseModel):
    text: str
    language: str = "ru"


class AnonymizeResponse(BaseModel):
    anonymized_text: str
    session_id: str
    entities_found: List[dict]


class DeanonymizeRequest(BaseModel):
    text: str
    session_id: str


class DeanonymizeResponse(BaseModel):
    original_text: str


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "gpt-4"
    messages: List[ChatMessage]
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


# --- Config: PII Settings ---

class PiiCategoryConfig(BaseModel):
    entity_type: str
    enabled: bool = True
    strategy: str = "replace"  # replace | faker | hash
    threshold: float = 0.3


class PiiSettingsResponse(BaseModel):
    categories: List[PiiCategoryConfig]
    whitelist: List[str] = []
    blacklist: List[str] = []


class PiiSettingsUpdate(BaseModel):
    categories: Optional[List[PiiCategoryConfig]] = None
    whitelist: Optional[List[str]] = None
    blacklist: Optional[List[str]] = None


# --- Config: Custom Rules ---

class CustomRule(BaseModel):
    id: Optional[str] = None
    name: str
    entity_type: str
    regex_pattern: str
    context_words: List[str] = []
    score: float = 0.7
    enabled: bool = True


# --- Config: Endpoints ---

class LlmEndpoint(BaseModel):
    id: Optional[str] = None
    name: str
    url: str
    api_key: str = ""
    default_model: str = ""
    max_tokens: int = 4096
    is_active: bool = False


class EndpointTestResult(BaseModel):
    success: bool
    message: str
    latency_ms: Optional[float] = None


# --- Stats ---

class StatsResponse(BaseModel):
    total_requests: int = 0
    total_entities_found: int = 0
    entities_by_type: Dict[str, int] = {}
    requests_today: int = 0
    uptime_seconds: float = 0


class StatsHistoryItem(BaseModel):
    timestamp: str
    requests: int
    entities: int


# --- Logs ---

class LogEntry(BaseModel):
    id: str
    timestamp: str
    original_text: str = ""
    anonymized_text: str = ""
    llm_response: str = ""
    deanonymized_response: str = ""
    entities_found: List[dict] = []
    endpoint_name: str = ""
    status: str = "success"


class LogsResponse(BaseModel):
    items: List[LogEntry]
    total: int
    page: int
    page_size: int


# --- Playground ---

class PlaygroundAnonymizeRequest(BaseModel):
    text: str
    language: str = "ru"


class PlaygroundChatRequest(BaseModel):
    text: str
    language: str = "ru"
    endpoint_id: Optional[str] = None
    model: Optional[str] = None
