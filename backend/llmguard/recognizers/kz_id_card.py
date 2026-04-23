"""Распознаватель номера удостоверения личности РК."""

from presidio_analyzer import Pattern, PatternRecognizer


class KzIdCardRecognizer(PatternRecognizer):
    """Распознаватель удостоверения личности РК (9 цифр)."""

    PATTERNS = [
        Pattern(
            name="kz_id_card_pattern",
            regex=r"\b\d{9}\b",
            score=0.3,
        ),
    ]

    CONTEXT = [
        "удостоверение", "удостоверение личности", "жеке куәлік",
        "id card", "номер документа", "document number",
        "уд. личности", "уд.личности",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="KZ_ID_CARD",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )
