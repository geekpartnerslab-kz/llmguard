"""Распознаватель казахстанских номеров телефонов."""

from presidio_analyzer import Pattern, PatternRecognizer


class KzPhoneRecognizer(PatternRecognizer):
    """Распознаватель телефонов KZ (+7 7xx xxx xx xx)."""

    PATTERNS = [
        Pattern(
            name="kz_phone_plus7",
            regex=r"\+7[\s-]?7\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}",
            score=0.85,
        ),
        Pattern(
            name="kz_phone_8",
            regex=r"\b8[\s-]?7\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b",
            score=0.7,
        ),
        Pattern(
            name="kz_phone_parentheses",
            regex=r"\+7[\s-]?\(7\d{2}\)[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}",
            score=0.85,
        ),
    ]

    CONTEXT = [
        "телефон", "тел", "phone", "mobile", "мобильный",
        "сотовый", "контакт", "звонить", "номер",
        "байланыс", "ұялы",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="KZ_PHONE",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )
