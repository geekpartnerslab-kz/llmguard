"""Python SDK для LLM Guard."""

from __future__ import annotations

from dataclasses import dataclass
from functools import wraps
from typing import Callable

from .core.vault import Vault
from .core.anonymizer import AnonymizerPipeline
from .core.deanonymizer import DeanonymizerPipeline


@dataclass
class AnonymizeMetadata:
    session_id: str
    entities_found: list[dict]


class LLMGuardClient:
    """SDK для анонимизации/деанонимизации текста.

    Usage:
        guard = LLMGuardClient()

        # Direct usage
        safe_text, meta = guard.anonymize("Иванов Иван, ИИН 010101500003")
        original = guard.deanonymize(safe_text, meta.session_id)

        # Decorator
        @guard.protect
        def ask_llm(prompt: str) -> str:
            return openai_call(prompt)
    """

    def __init__(
        self,
        enabled_entities: list[str] | None = None,
        strategy: str = "replace",
        threshold: float = 0.3,
        whitelist: list[str] | None = None,
        blacklist: list[str] | None = None,
        vault_ttl: int = 3600,
    ):
        self._vault = Vault(default_ttl=vault_ttl)
        self._anonymizer = AnonymizerPipeline(
            vault=self._vault,
            enabled_entities=enabled_entities,
            strategy=strategy,
            threshold=threshold,
            whitelist=whitelist,
            blacklist=blacklist,
        )
        self._deanonymizer = DeanonymizerPipeline(vault=self._vault)

    def anonymize(
        self, text: str, language: str = "ru"
    ) -> tuple[str, AnonymizeMetadata]:
        """Anonymize text, returning safe text and metadata."""
        result = self._anonymizer.anonymize(text, language=language)
        metadata = AnonymizeMetadata(
            session_id=result.session_id,
            entities_found=result.entities_found,
        )
        return result.text, metadata

    def deanonymize(self, text: str, session_id: str) -> str:
        """Restore original values from placeholders."""
        return self._deanonymizer.deanonymize(text, session_id)

    def protect(self, func: Callable) -> Callable:
        """Decorator that anonymizes input and deanonymizes output.

        The wrapped function receives anonymized text and should return
        the LLM response (which will be deanonymized automatically).
        """
        @wraps(func)
        def wrapper(prompt: str, *args, **kwargs) -> str:
            safe_text, meta = self.anonymize(prompt)
            response = func(safe_text, *args, **kwargs)
            return self.deanonymize(response, meta.session_id)
        return wrapper
