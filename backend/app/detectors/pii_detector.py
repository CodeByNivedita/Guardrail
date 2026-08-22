import re


PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

    "phone": r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b",

    "aadhaar": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",

    "pan": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",

    "credit_card": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
}


def detect_pii(text: str) -> dict:
    """
    Detect common personally identifiable information.
    """

    detected = []

    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            detected.append(pii_type)

    return {
        "detected": len(detected) > 0,
        "types": detected
    }


def redact_pii(text: str) -> str:
    """
    Replace detected PII with [REDACTED].
    """

    redacted_text = text

    for pattern in PII_PATTERNS.values():
        redacted_text = re.sub(
            pattern,
            "[REDACTED]",
            redacted_text,
            flags=re.IGNORECASE
        )

    return redacted_text