"""Tests for common PII recognizers."""

from __future__ import annotations

from llmguard.recognizers.common import (
    EmailRecognizer,
    IpAddressRecognizer,
    DateOfBirthRecognizer,
    UsSsnRecognizer,
    IbanRecognizer,
)
from llmguard.recognizers.bank_card import BankCardRecognizer, _luhn_check


class TestBankCard:
    def test_valid_visa(self):
        assert _luhn_check("4111111111111111")

    def test_valid_mastercard(self):
        assert _luhn_check("5500000000000004")

    def test_invalid_card(self):
        assert not _luhn_check("1234567890123456")

    def test_short_number(self):
        assert not _luhn_check("12345")


class TestEmail:
    rec = EmailRecognizer()

    def test_entity_type(self):
        assert self.rec.supported_entities == ["EMAIL"]

    def test_language(self):
        assert self.rec.supported_language == "ru"


class TestIpAddress:
    rec = IpAddressRecognizer()

    def test_entity_type(self):
        assert self.rec.supported_entities == ["IP_ADDRESS"]


class TestDateOfBirth:
    rec = DateOfBirthRecognizer()

    def test_entity_type(self):
        assert self.rec.supported_entities == ["DATE_OF_BIRTH"]


class TestUsSsn:
    rec = UsSsnRecognizer()

    def test_entity_type(self):
        assert self.rec.supported_entities == ["US_SSN"]

    def test_language(self):
        assert self.rec.supported_language == "en"


class TestIban:
    rec = IbanRecognizer()

    def test_entity_type(self):
        assert self.rec.supported_entities == ["IBAN"]
