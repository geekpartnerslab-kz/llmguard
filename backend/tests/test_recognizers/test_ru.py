"""Tests for Russian PII recognizers."""

from __future__ import annotations

from llmguard.recognizers.ru_passport import RuPassportRecognizer
from llmguard.recognizers.ru_snils import RuSnilsRecognizer, _validate_snils
from llmguard.recognizers.ru_inn import RuInnRecognizer, _validate_inn


class TestRuSnils:
    def test_valid_snils(self):
        # 112-233-445 95
        assert _validate_snils("11223344595")

    def test_invalid_snils(self):
        assert not _validate_snils("11223344500")

    def test_short_snils(self):
        assert not _validate_snils("123")


class TestRuInn:
    def test_valid_inn_10(self):
        # Known valid 10-digit INN: 7707083893 (Sberbank)
        assert _validate_inn("7707083893")

    def test_invalid_inn_10(self):
        assert not _validate_inn("1234567890")

    def test_valid_inn_12(self):
        # Compute valid 12-digit INN
        digits = [5, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0]
        weights1 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        weights2 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        d10 = sum(digits[i] * weights1[i] for i in range(10)) % 11 % 10
        digits[10] = d10
        d11 = sum(digits[i] * weights2[i] for i in range(11)) % 11 % 10
        digits[11] = d11
        inn = "".join(str(d) for d in digits)
        assert _validate_inn(inn)

    def test_invalid_length(self):
        assert not _validate_inn("12345")


class TestRuPassport:
    rec = RuPassportRecognizer()

    def test_entity_type(self):
        assert self.rec.supported_entities == ["RU_PASSPORT"]

    def test_patterns_count(self):
        assert len(self.rec.patterns) == 2
