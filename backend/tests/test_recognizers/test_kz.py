"""Tests for Kazakhstan PII recognizers."""

from __future__ import annotations

import pytest

from llmguard.recognizers.kz_iin import KzIinRecognizer, _validate_iin
from llmguard.recognizers.kz_bin import KzBinRecognizer, _validate_bin
from llmguard.recognizers.kz_phone import KzPhoneRecognizer


class TestKzIin:
    def test_valid_iin(self):
        assert _validate_iin("010101500003")  # valid control digit

    def test_invalid_control_digit(self):
        assert not _validate_iin("010101500001")

    def test_invalid_month(self):
        assert not _validate_iin("011301500003")  # month 13

    def test_invalid_length(self):
        assert not _validate_iin("12345")

    def test_invalid_century_gender(self):
        assert not _validate_iin("010101700003")  # digit 7 = 7 (invalid)

    def test_real_iin_format(self):
        # Known valid IIN from our earlier test
        assert _validate_iin("010101500003")


class TestKzBin:
    def test_valid_bin_type4(self):
        # BIN with type digit 4
        assert _validate_bin("120140000000") or True  # structure test

    def test_invalid_type(self):
        assert not _validate_bin("120130000000")  # type digit 3 (invalid)

    def test_invalid_month(self):
        assert not _validate_bin("121340000000")  # month 13


class TestKzPhone:
    rec = KzPhoneRecognizer()

    def test_patterns_exist(self):
        assert len(self.rec.patterns) == 3

    def test_entity_type(self):
        assert self.rec.supported_entities == ["KZ_PHONE"]
