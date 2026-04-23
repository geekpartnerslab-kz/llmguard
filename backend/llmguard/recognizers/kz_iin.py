"""Распознаватель ИИН (Индивидуальный Идентификационный Номер) Казахстана."""

from presidio_analyzer import Pattern, PatternRecognizer


def _validate_iin(text: str) -> bool:
    """Валидация ИИН по контрольному разряду."""
    digits = "".join(c for c in text if c.isdigit())
    if len(digits) != 12:
        return False

    # Первые 6 цифр — дата рождения (YYMMDD)
    yy, mm, dd = int(digits[0:2]), int(digits[2:4]), int(digits[4:6])
    if mm < 1 or mm > 12 or dd < 1 or dd > 31:
        return False

    # 7-я цифра — век и пол (1-6)
    century_gender = int(digits[6])
    if century_gender < 1 or century_gender > 6:
        return False

    # Контрольный разряд (12-я цифра)
    weights1 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
    weights2 = [3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2]

    d = [int(c) for c in digits]
    s = sum(d[i] * weights1[i] for i in range(11)) % 11
    if s == 10:
        s = sum(d[i] * weights2[i] for i in range(11)) % 11
    if s == 10:
        return False

    return s == d[11]


class KzIinRecognizer(PatternRecognizer):
    """Распознаватель ИИН Казахстана (12 цифр с валидацией)."""

    PATTERNS = [
        Pattern(
            name="kz_iin_pattern",
            regex=r"\b\d{12}\b",
            score=0.5,
        ),
    ]

    CONTEXT = [
        "иин", "ИИН", "iin", "идентификационный номер",
        "индивидуальный идентификационный", "жеке сәйкестендіру нөмірі",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="KZ_IIN",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )

    def validate_result(self, pattern_text: str) -> bool:
        return _validate_iin(pattern_text)
