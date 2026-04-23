"""Integration tests for the anonymization/deanonymization pipeline."""

from __future__ import annotations

from llmguard.core.vault import Vault
from llmguard.core.anonymizer import AnonymizerPipeline
from llmguard.core.deanonymizer import DeanonymizerPipeline


def _make_pipeline():
    vault = Vault()
    anon = AnonymizerPipeline(vault=vault)
    deanon = DeanonymizerPipeline(vault=vault)
    return anon, deanon


class TestAnonymizePipeline:
    def test_kz_iin_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("ИИН 010101500003")
        types = [e["entity_type"] for e in result.entities_found]
        assert "KZ_IIN" in types

    def test_kz_phone_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("Тел +7 701 234 56 78")
        types = [e["entity_type"] for e in result.entities_found]
        assert "KZ_PHONE" in types

    def test_ru_phone_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("Тел +79857636495")
        types = [e["entity_type"] for e in result.entities_found]
        assert "RU_PHONE" in types

    def test_email_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("email user@example.com")
        types = [e["entity_type"] for e in result.entities_found]
        assert "EMAIL" in types

    def test_bank_card_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("Карта 4111 1111 1111 1111")
        types = [e["entity_type"] for e in result.entities_found]
        assert "BANK_CARD" in types

    def test_ip_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("IP: 192.168.1.100")
        types = [e["entity_type"] for e in result.entities_found]
        assert "IP_ADDRESS" in types

    def test_dob_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("Дата рождения 16.01.1977")
        types = [e["entity_type"] for e in result.entities_found]
        assert "DATE_OF_BIRTH" in types

    def test_person_detected(self):
        anon, _ = _make_pipeline()
        result = anon.anonymize("Клиент Иванов Иван Петрович подал заявку")
        types = [e["entity_type"] for e in result.entities_found]
        assert "PERSON" in types


class TestDeanonymize:
    def test_full_roundtrip(self):
        anon, deanon = _make_pipeline()
        original = "ИИН 010101500003, тел +7 701 234 56 78, email test@mail.com"
        result = anon.anonymize(original)
        restored = deanon.deanonymize(result.text, result.session_id)
        assert restored == original

    def test_multiple_entities_roundtrip(self):
        anon, deanon = _make_pipeline()
        original = "Карта 4111 1111 1111 1111, IP 10.0.0.1"
        result = anon.anonymize(original)
        assert "[BANK_CARD_1]" in result.text
        assert "[IP_ADDRESS_1]" in result.text
        restored = deanon.deanonymize(result.text, result.session_id)
        assert restored == original


class TestVault:
    def test_create_session(self):
        vault = Vault()
        sid = vault.create_session()
        assert sid is not None
        assert vault.session_count == 1

    def test_add_and_get_mappings(self):
        vault = Vault()
        sid = vault.create_session()
        r = vault.add_mapping(sid, "EMAIL", "test@mail.com")
        assert r == "[EMAIL_1]"
        mappings = vault.get_mappings(sid)
        assert len(mappings) == 1
        assert mappings[0].original == "test@mail.com"

    def test_duplicate_mapping(self):
        vault = Vault()
        sid = vault.create_session()
        r1 = vault.add_mapping(sid, "EMAIL", "test@mail.com")
        r2 = vault.add_mapping(sid, "EMAIL", "test@mail.com")
        assert r1 == r2  # Same replacement for same original

    def test_delete_session(self):
        vault = Vault()
        sid = vault.create_session()
        assert vault.delete_session(sid)
        assert vault.session_count == 0

    def test_deanonymize(self):
        vault = Vault()
        sid = vault.create_session()
        vault.add_mapping(sid, "EMAIL", "test@mail.com")
        result = vault.deanonymize(sid, "Contact: [EMAIL_1]")
        assert result == "Contact: test@mail.com"
