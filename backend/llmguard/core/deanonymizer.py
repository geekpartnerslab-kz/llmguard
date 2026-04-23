"""Pipeline деанонимизации — восстановление оригинальных данных."""

from __future__ import annotations

from .vault import Vault


class DeanonymizerPipeline:
    """Восстанавливает оригинальные значения из placeholder-ов."""

    def __init__(self, vault: Vault):
        self._vault = vault

    def deanonymize(self, text: str, session_id: str) -> str:
        """Заменяет placeholder-ы обратно на оригинальные значения."""
        return self._vault.deanonymize(session_id, text)

    def get_mappings(self, session_id: str) -> list[dict]:
        """Возвращает все маппинги сессии."""
        mappings = self._vault.get_mappings(session_id)
        return [
            {
                "entity_type": m.entity_type,
                "original": m.original,
                "replacement": m.replacement,
            }
            for m in mappings
        ]
