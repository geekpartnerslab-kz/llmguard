"""Распознаватель номеров банковских карт (Luhn)."""

from presidio_analyzer import Pattern, PatternRecognizer


def _luhn_check(number: str) -> bool:
    """Проверка номера карты по алгоритму Луна."""
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False

    checksum = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


class BankCardRecognizer(PatternRecognizer):
    """Распознаватель номеров банковских карт (13-19 цифр, Luhn)."""

    PATTERNS = [
        Pattern(
            name="card_spaced",
            regex=r"\b\d{4}[\s-]\d{4}[\s-]\d{4}[\s-]\d{4}\b",
            score=0.85,
        ),
        Pattern(
            name="card_compact",
            regex=r"\b[2-6]\d{15}\b",
            score=0.4,
        ),
    ]

    CONTEXT = [
        "карта", "card", "номер карты", "card number",
        "банковская карта", "кредитная", "дебетовая",
        "visa", "mastercard", "мир",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="BANK_CARD",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )

    def validate_result(self, pattern_text: str) -> bool:
        return _luhn_check(pattern_text)
