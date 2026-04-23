"""Распознаватель СНИЛС (Россия)."""

from presidio_analyzer import Pattern, PatternRecognizer


def _validate_snils(text: str) -> bool:
    """Валидация СНИЛС по контрольной сумме."""
    digits = "".join(c for c in text if c.isdigit())
    if len(digits) != 11:
        return False

    number = digits[:9]
    control = int(digits[9:11])

    s = sum(int(number[i]) * (9 - i) for i in range(9))

    if s < 100:
        return s == control
    elif s == 100 or s == 101:
        return control == 0
    else:
        remainder = s % 101
        if remainder == 100:
            remainder = 0
        return remainder == control


class RuSnilsRecognizer(PatternRecognizer):
    """Распознаватель СНИЛС (XXX-XXX-XXX XX)."""

    PATTERNS = [
        Pattern(
            name="snils_dashes",
            regex=r"\b\d{3}-\d{3}-\d{3}\s?\d{2}\b",
            score=0.85,
        ),
        Pattern(
            name="snils_spaces",
            regex=r"\b\d{3}\s\d{3}\s\d{3}\s\d{2}\b",
            score=0.7,
        ),
    ]

    CONTEXT = [
        "снилс", "СНИЛС", "snils", "страховой номер",
        "страховое свидетельство", "пенсионное страхование",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="RU_SNILS",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )

    def validate_result(self, pattern_text: str) -> bool:
        return _validate_snils(pattern_text)
