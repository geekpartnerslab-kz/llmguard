"""Расширенный Vault для хранения маппингов анонимизации."""

from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field


@dataclass
class AnonymizationMapping:
    """Маппинг одной замены."""
    entity_type: str
    original: str
    replacement: str
    start: int = 0
    end: int = 0


@dataclass
class Session:
    """Сессия анонимизации с TTL."""
    session_id: str
    mappings: list[AnonymizationMapping] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    ttl: int = 3600  # секунд


class Vault:
    """Потокобезопасное хранилище маппингов анонимизации.

    Каждая сессия (request) хранит свои маппинги отдельно.
    Поддерживает TTL и автоочистку.
    """

    def __init__(self, default_ttl: int = 3600):
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()
        self._default_ttl = default_ttl
        self._counters: dict[str, dict[str, int]] = {}

    def create_session(self, ttl: int | None = None) -> str:
        """Создаёт новую сессию."""
        session_id = str(uuid.uuid4())
        with self._lock:
            self._sessions[session_id] = Session(
                session_id=session_id,
                ttl=ttl or self._default_ttl,
            )
            self._counters[session_id] = {}
        return session_id

    def add_mapping(
        self,
        session_id: str,
        entity_type: str,
        original: str,
        replacement: str | None = None,
    ) -> str:
        """Добавляет маппинг в сессию. Возвращает placeholder."""
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                raise KeyError(f"Session {session_id} not found")

            # Проверяем, есть ли уже такой оригинал
            for m in session.mappings:
                if m.original == original and m.entity_type == entity_type:
                    return m.replacement

            # Генерируем placeholder
            if replacement is None:
                counters = self._counters[session_id]
                count = counters.get(entity_type, 0) + 1
                counters[entity_type] = count
                replacement = f"[{entity_type}_{count}]"

            mapping = AnonymizationMapping(
                entity_type=entity_type,
                original=original,
                replacement=replacement,
            )
            session.mappings.append(mapping)
            return replacement

    def get_mappings(self, session_id: str) -> list[AnonymizationMapping]:
        """Возвращает все маппинги сессии."""
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                return []
            return list(session.mappings)

    def deanonymize(self, session_id: str, text: str) -> str:
        """Заменяет все placeholder-ы обратно на оригиналы."""
        mappings = self.get_mappings(session_id)
        # Сортируем по длине replacement (длинные первые) для корректной замены
        for m in sorted(mappings, key=lambda x: len(x.replacement), reverse=True):
            text = text.replace(m.replacement, m.original)
        return text

    def cleanup_expired(self) -> int:
        """Удаляет истёкшие сессии. Возвращает количество удалённых."""
        now = time.time()
        removed = 0
        with self._lock:
            expired = [
                sid for sid, s in self._sessions.items()
                if now - s.created_at > s.ttl
            ]
            for sid in expired:
                del self._sessions[sid]
                self._counters.pop(sid, None)
                removed += 1
        return removed

    def delete_session(self, session_id: str) -> bool:
        """Удаляет сессию вручную."""
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                self._counters.pop(session_id, None)
                return True
            return False

    @property
    def session_count(self) -> int:
        with self._lock:
            return len(self._sessions)
