"""Распознаватель российских номеров телефонов."""

from __future__ import annotations

from presidio_analyzer import Pattern, PatternRecognizer


class RuPhoneRecognizer(PatternRecognizer):
    """Распознаватель телефонов РФ (+7 9xx / 8 9xx)."""

    PATTERNS = [
        Pattern(
            name="ru_phone_plus7",
            regex=r"\+7[\s-]?9\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}",
            score=0.85,
        ),
        Pattern(
            name="ru_phone_8",
            regex=r"\b8[\s-]?9\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b",
            score=0.7,
        ),
        Pattern(
            name="ru_phone_parentheses",
            regex=r"\+7[\s-]?\(9\d{2}\)[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}",
            score=0.85,
        ),
    ]

    CONTEXT = [
        "телефон", "тел", "phone", "mobile", "мобильный",
        "сотовый", "контакт", "звонить", "номер",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="RU_PHONE",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )
