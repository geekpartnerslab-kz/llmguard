"""Общие распознаватели: Email, IP, дата рождения, US SSN, IBAN."""

from presidio_analyzer import Pattern, PatternRecognizer


class EmailRecognizer(PatternRecognizer):
    """Распознаватель email-адресов."""

    PATTERNS = [
        Pattern(
            name="email_pattern",
            regex=r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
            score=0.9,
        ),
    ]

    CONTEXT = ["email", "почта", "e-mail", "mail", "электронная почта"]

    def __init__(self):
        super().__init__(
            supported_entity="EMAIL",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )


class IpAddressRecognizer(PatternRecognizer):
    """Распознаватель IP-адресов (IPv4)."""

    PATTERNS = [
        Pattern(
            name="ipv4",
            regex=r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b",
            score=0.6,
        ),
    ]

    CONTEXT = ["ip", "ip-адрес", "ip address", "адрес", "айпи"]

    def __init__(self):
        super().__init__(
            supported_entity="IP_ADDRESS",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )


class DateOfBirthRecognizer(PatternRecognizer):
    """Распознаватель дат рождения (DD.MM.YYYY)."""

    PATTERNS = [
        Pattern(
            name="dob_dot",
            regex=r"\b(?:0[1-9]|[12]\d|3[01])\.(?:0[1-9]|1[0-2])\.\d{4}\b",
            score=0.4,
        ),
        Pattern(
            name="dob_dash",
            regex=r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b",
            score=0.4,
        ),
    ]

    CONTEXT = [
        "дата рождения", "рождения", "birthday", "date of birth",
        "дата народження", "туған күні", "дата рожд", "д.р.",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="DATE_OF_BIRTH",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )


class UsSsnRecognizer(PatternRecognizer):
    """Распознаватель US SSN (XXX-XX-XXXX)."""

    PATTERNS = [
        Pattern(
            name="us_ssn",
            regex=r"\b\d{3}-\d{2}-\d{4}\b",
            score=0.7,
        ),
    ]

    CONTEXT = ["ssn", "social security", "social security number"]

    def __init__(self):
        super().__init__(
            supported_entity="US_SSN",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="en",
        )


class IbanRecognizer(PatternRecognizer):
    """Распознаватель IBAN."""

    PATTERNS = [
        Pattern(
            name="iban_pattern",
            regex=r"\b[A-Z]{2}\d{2}\s?[A-Z0-9]{4}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{0,4}\b",
            score=0.7,
        ),
    ]

    CONTEXT = ["iban", "IBAN", "международный номер счета"]

    def __init__(self):
        super().__init__(
            supported_entity="IBAN",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="ru",
        )
