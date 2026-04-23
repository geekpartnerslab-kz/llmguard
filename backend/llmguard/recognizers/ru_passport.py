"""Распознаватель паспорта РФ."""

from presidio_analyzer import Pattern, PatternRecognizer


class RuPassportRecognizer(PatternRecognizer):
    """Распознаватель паспорта РФ (серия и номер: XX XX XXXXXX)."""

    PATTERNS = [
        Pattern(
            name="ru_passport_spaced",
            regex=r"\b\d{2}\s\d{2}\s\d{6}\b",
            score=0.7,
        ),
        Pattern(
            name="ru_passport_compact",
            regex=r"\b\d{4}\s?\d{6}\b",
            score=0.4,
        ),
    ]

    CONTEXT = [
        "паспорт", "серия", "passport", "серия и номер",
        "паспортные данные", "документ",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="RU_PASSPORT",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )
