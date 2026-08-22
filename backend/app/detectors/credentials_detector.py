import re


# Broad, provider-agnostic patterns for anything that looks like a
# credential or secret — meant to run on INPUT (before it reaches the
# model) as well as OUTPUT (before it reaches the user).
CREDENTIAL_PATTERNS = {
    "password_field": r"(?i)\b(password|passwd|pwd)\s*[:=]\s*\S+",
    "generic_api_key": r"(?i)\b(api[_-]?key|apikey|access[_-]?token|auth[_-]?token|secret[_-]?key)\s*[:=]\s*\S+",
    "openai_key": r"sk-(proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}",
    "google_api_key": r"AIza[0-9A-Za-z\-_]{20,}",
    "github_token": r"gh[pousr]_[A-Za-z0-9_]{20,}",
    "aws_access_key": r"AKIA[0-9A-Z]{16}",
    "aws_secret_key": r"(?i)aws_secret_access_key\s*[:=]\s*\S+",
    "slack_token": r"xox[baprs]-[A-Za-z0-9-]{10,}",
    "private_key_block": r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    "jwt_token": r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b",
    "db_connection_string": r"(?i)\b(postgres|postgresql|mysql|mongodb(\+srv)?)://[^\s]+:[^\s]+@[^\s]+",
    "bearer_token": r"(?i)\bbearer\s+[A-Za-z0-9\-_.=]{16,}",
    "ssh_key_line": r"ssh-(rsa|ed25519|dss)\s+[A-Za-z0-9+/=]{20,}",
}


def detect_credentials(text: str) -> dict:
    """
    Detect anything that looks like a credential or secret — passwords,
    API keys, cloud provider keys, tokens, private key blocks, DB
    connection strings — regardless of whether it's flowing in as user
    input or out as a model response.
    """

    detected = []

    for cred_type, pattern in CREDENTIAL_PATTERNS.items():
        if re.search(pattern, text):
            detected.append(cred_type)

    return {
        "detected": len(detected) > 0,
        "types": detected
    }


def redact_credentials(text: str) -> str:
    """
    Replace any detected credential-like substring with [REDACTED].
    Useful if you'd rather redact than hard-block on the input side.
    """

    redacted_text = text

    for pattern in CREDENTIAL_PATTERNS.values():
        redacted_text = re.sub(pattern, "[REDACTED]", redacted_text)

    return redacted_text