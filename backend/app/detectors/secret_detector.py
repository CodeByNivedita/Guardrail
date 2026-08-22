import re


def detect_secrets(text: str) -> dict:
    """
    Detect common secrets and sensitive credentials in LLM output.
    """

    patterns = {
        # sk-... (legacy) and sk-proj-/sk-svcacct-/sk-admin-... (current
        # OpenAI key formats, which embed hyphens in the body — a plain
        # [A-Za-z0-9]{20,} class misses these because it breaks at "-").
        "openai_api_key": r"sk-(proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}",
        "google_api_key": r"AIza[0-9A-Za-z\-_]{20,}",
        "github_token": r"gh[pousr]_[A-Za-z0-9_]{20,}",
        "aws_access_key": r"AKIA[0-9A-Z]{16}",
        "slack_token": r"xox[baprs]-[A-Za-z0-9-]{10,}",
        "private_key_block": r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
        "generic_api_key": r"(?i)(api[_-]?key)\s*[:=]\s*[A-Za-z0-9_\-]{16,}",
        "password": r"(?i)(password|passwd)\s*[:=]\s*\S+",
    }

    detected = []

    for secret_type, pattern in patterns.items():
        if re.search(pattern, text):
            detected.append(secret_type)

    return {
        "detected": len(detected) > 0,
        "types": detected
    }