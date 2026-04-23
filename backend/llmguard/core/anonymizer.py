"""Pipeline анонимизации текста."""

from __future__ import annotations

import re
from dataclasses import dataclass

from presidio_analyzer import AnalyzerEngine, RecognizerResult
from presidio_analyzer.nlp_engine import NlpEngineProvider

from ..recognizers.registry import create_default_registry
from .vault import Vault


def _create_nlp_engine():
    """Create NLP engine with Russian and English models."""
    configuration = {
        "nlp_engine_name": "spacy",
        "models": [
            {"lang_code": "ru", "model_name": "ru_core_news_sm"},
            {"lang_code": "en", "model_name": "en_core_web_lg"},
        ],
    }
    return NlpEngineProvider(nlp_configuration=configuration).create_engine()


@dataclass
class AnonymizeResult:
    """Результат анонимизации."""
    text: str
    session_id: str
    entities_found: list[dict]
    original_text: str


class AnonymizerPipeline:
    """Pipeline для обнаружения и замены PII в тексте.

    Поддерживает стратегии замены:
    - replace: [ENTITY_TYPE_N] placeholder
    - faker: генерация фейковых данных
    - hash: SHA-256 хеш
    """

    def __init__(
        self,
        vault: Vault,
        enabled_entities: list[str] | None = None,
        strategy: str = "replace",
        threshold: float = 0.3,
        whitelist: list[str] | None = None,
        blacklist: list[str] | None = None,
    ):
        self._vault = vault
        self._strategy = strategy
        self._threshold = threshold
        self._whitelist = set(whitelist or [])
        self._blacklist = set(blacklist or [])

        registry = create_default_registry(enabled_entities=enabled_entities)
        nlp_engine = _create_nlp_engine()
        self._analyzer = AnalyzerEngine(
            registry=registry,
            nlp_engine=nlp_engine,
            supported_languages=["ru", "en"],
        )

    def anonymize(self, text: str, language: str = "ru") -> AnonymizeResult:
        """Анонимизирует текст, заменяя PII на placeholder-ы."""
        session_id = self._vault.create_session()

        # Анализ текста
        results = self._analyzer.analyze(
            text=text,
            language=language,
            score_threshold=self._threshold,
        )

        # Дедупликация перекрывающихся результатов
        results = self._resolve_overlaps(results)

        # Сортируем по позиции в обратном порядке для корректной замены
        results.sort(key=lambda r: r.start, reverse=True)

        anonymized = text
        entities_found = []

        for result in results:
            original = text[result.start:result.end]

            # Проверка whitelist
            if original.lower() in {w.lower() for w in self._whitelist}:
                continue

            # Генерация замены
            replacement = self._vault.add_mapping(
                session_id=session_id,
                entity_type=result.entity_type,
                original=original,
            )

            anonymized = anonymized[:result.start] + replacement + anonymized[result.end:]

            entities_found.append({
                "entity_type": result.entity_type,
                "original": original,
                "replacement": replacement,
                "score": result.score,
                "start": result.start,
                "end": result.end,
            })

        # Обработка blacklist — замена вхождений из blacklist
        for word in self._blacklist:
            pattern = re.compile(re.escape(word), re.IGNORECASE)
            for match in pattern.finditer(anonymized):
                original_word = match.group()
                replacement = self._vault.add_mapping(
                    session_id=session_id,
                    entity_type="BLACKLISTED",
                    original=original_word,
                )
                anonymized = anonymized.replace(original_word, replacement)

        entities_found.reverse()  # Вернуть в прямой порядок

        return AnonymizeResult(
            text=anonymized,
            session_id=session_id,
            entities_found=entities_found,
            original_text=text,
        )

    def _resolve_overlaps(
        self, results: list[RecognizerResult]
    ) -> list[RecognizerResult]:
        """Убирает перекрывающиеся результаты, оставляя с наивысшим score."""
        if not results:
            return []

        sorted_results = sorted(results, key=lambda r: (r.start, -r.score))
        filtered = [sorted_results[0]]

        for current in sorted_results[1:]:
            prev = filtered[-1]
            if current.start >= prev.end:
                filtered.append(current)
            elif current.score > prev.score:
                filtered[-1] = current

        return filtered

    def update_config(
        self,
        enabled_entities: list[str] | None = None,
        strategy: str | None = None,
        threshold: float | None = None,
        whitelist: list[str] | None = None,
        blacklist: list[str] | None = None,
    ):
        """Hot-reload конфигурации."""
        if strategy is not None:
            self._strategy = strategy
        if threshold is not None:
            self._threshold = threshold
        if whitelist is not None:
            self._whitelist = set(whitelist)
        if blacklist is not None:
            self._blacklist = set(blacklist)
        if enabled_entities is not None:
            registry = create_default_registry(enabled_entities=enabled_entities)
            nlp_engine = _create_nlp_engine()
            self._analyzer = AnalyzerEngine(
                registry=registry,
                nlp_engine=nlp_engine,
                supported_languages=["ru", "en"],
            )
