"""Реестр всех кастомных PII-распознавателей (KZ + RU)."""

from __future__ import annotations

from presidio_analyzer import RecognizerRegistry

from .kz_iin import KzIinRecognizer
from .kz_bin import KzBinRecognizer
from .kz_phone import KzPhoneRecognizer
from .kz_id_card import KzIdCardRecognizer
from .ru_passport import RuPassportRecognizer
from .ru_snils import RuSnilsRecognizer
from .ru_inn import RuInnRecognizer
from .bank_card import BankCardRecognizer
from .person_ner import PersonNerRecognizer
from .ru_phone import RuPhoneRecognizer
from .common import (
    EmailRecognizer,
    IpAddressRecognizer,
    DateOfBirthRecognizer,
    UsSsnRecognizer,
    IbanRecognizer,
)

ALL_RECOGNIZERS = {
    "PERSON": PersonNerRecognizer,
    "KZ_IIN": KzIinRecognizer,
    "KZ_BIN": KzBinRecognizer,
    "KZ_PHONE": KzPhoneRecognizer,
    "KZ_ID_CARD": KzIdCardRecognizer,
    "RU_PHONE": RuPhoneRecognizer,
    "RU_PASSPORT": RuPassportRecognizer,
    "RU_SNILS": RuSnilsRecognizer,
    "RU_INN": RuInnRecognizer,
    "BANK_CARD": BankCardRecognizer,
    "EMAIL": EmailRecognizer,
    "IP_ADDRESS": IpAddressRecognizer,
    "DATE_OF_BIRTH": DateOfBirthRecognizer,
    "US_SSN": UsSsnRecognizer,
    "IBAN": IbanRecognizer,
}


def create_default_registry(
    enabled_entities: list[str] | None = None,
    languages: list[str] | None = None,
) -> RecognizerRegistry:
    """Создаёт реестр с выбранными распознавателями.

    Args:
        enabled_entities: Список включённых сущностей. None = все.
        languages: Список языков. По умолчанию ["ru", "en"].

    Returns:
        Настроенный RecognizerRegistry.
    """
    if languages is None:
        languages = ["ru", "en"]

    registry = RecognizerRegistry()
    registry.supported_languages = languages

    for entity_name, recognizer_cls in ALL_RECOGNIZERS.items():
        if enabled_entities is not None and entity_name not in enabled_entities:
            continue
        try:
            recognizer = recognizer_cls()
            registry.add_recognizer(recognizer)
        except Exception:
            pass  # Skip recognizers that fail to initialize

    return registry
