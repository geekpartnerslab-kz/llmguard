"""Распознаватель БИН (Бизнес Идентификационный Номер) Казахстана."""

from presidio_analyzer import Pattern, PatternRecognizer


def _validate_bin(text: str) -> bool:
    """Валидация БИН по контрольному разряду."""
    digits = "".join(c for c in text if c.isdigit())
    if len(digits) != 12:
        return False

    # Первые 4 цифры — YYMM (год и месяц регистрации)
    yy, mm = int(digits[0:2]), int(digits[2:4])
    if mm < 1 or mm > 12:
        return False

    # 5-я цифра — тип (4, 5, 6)
    type_digit = int(digits[4])
    if type_digit not in (4, 5, 6):
        return False

    # Контрольный разряд (12-я цифра) — аналогично ИИН
    weights1 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
    weights2 = [3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2]

    d = [int(c) for c in digits]
    s = sum(d[i] * weights1[i] for i in range(11)) % 11
    if s == 10:
        s = sum(d[i] * weights2[i] for i in range(11)) % 11
    if s == 10:
        return False

    return s == d[11]


class KzBinRecognizer(PatternRecognizer):
    """Распознаватель БИН Казахстана (12 цифр)."""

    PATTERNS = [
        Pattern(
            name="kz_bin_pattern",
            regex=r"\b\d{12}\b",
            score=0.3,
        ),
    ]

    CONTEXT = [
        "бин", "БИН", "bin", "бизнес идентификационный",
        "бизнес-идентификационный номер",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="KZ_BIN",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )

    def validate_result(self, pattern_text: str) -> bool:
        return _validate_bin(pattern_text)
