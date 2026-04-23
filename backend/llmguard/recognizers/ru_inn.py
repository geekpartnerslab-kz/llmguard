"""Распознаватель ИНН (Россия)."""

from presidio_analyzer import Pattern, PatternRecognizer


def _validate_inn(text: str) -> bool:
    """Валидация ИНН по контрольным разрядам."""
    digits = "".join(c for c in text if c.isdigit())

    if len(digits) == 10:
        # ИНН юрлица
        weights = [2, 4, 10, 3, 5, 9, 4, 6, 8]
        d = [int(c) for c in digits]
        s = sum(d[i] * weights[i] for i in range(9)) % 11 % 10
        return s == d[9]
    elif len(digits) == 12:
        # ИНН физлица
        weights1 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        weights2 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        d = [int(c) for c in digits]
        s1 = sum(d[i] * weights1[i] for i in range(10)) % 11 % 10
        s2 = sum(d[i] * weights2[i] for i in range(11)) % 11 % 10
        return s1 == d[10] and s2 == d[11]

    return False


class RuInnRecognizer(PatternRecognizer):
    """Распознаватель ИНН РФ (10 или 12 цифр)."""

    PATTERNS = [
        Pattern(
            name="inn_12",
            regex=r"\b\d{12}\b",
            score=0.3,
        ),
        Pattern(
            name="inn_10",
            regex=r"\b\d{10}\b",
            score=0.3,
        ),
    ]

    CONTEXT = [
        "инн", "ИНН", "inn", "налоговый номер",
        "идентификационный номер налогоплательщика",
        "taxpayer", "налогоплательщик",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="RU_INN",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )

    def validate_result(self, pattern_text: str) -> bool:
        return _validate_inn(pattern_text)
