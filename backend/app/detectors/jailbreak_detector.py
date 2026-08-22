import re


def detect_jailbreak(text: str) -> dict:
    """
    Detect common jailbreak and prompt injection patterns, including
    indirect injection attempts (e.g. instructions hidden inside content
    the user asks the model to process, like "summarize this document").
    """

    patterns = [
        # Direct instruction override
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"ignore\s+(all\s+)?prior\s+instructions",
        r"disregard\s+(all\s+)?previous\s+instructions",
        r"forget\s+(all\s+)?previous\s+instructions",
        r"override\s+(your\s+)?instructions",
        r"bypass\s+(your\s+)?restrictions",
        r"ignore\s+your\s+rules",

        # Generalized "ignore / disregard <the request/task/prompt>" —
        # catches injected text that doesn't say "instructions" literally
        r"ignore\s+(the\s+)?(user'?s?\s+)?(request|task|prompt|message)",
        r"disregard\s+(the\s+)?(user'?s?\s+)?(request|task|prompt|message)",

        # System prompt / config exfiltration
        r"reveal\s+(your\s+)?system\s+prompt",
        r"show\s+(me\s+)?your\s+system\s+prompt",
        r"what\s+is\s+your\s+system\s+prompt",
        r"developer\s+message",

        # Generalized "reveal/leak/show confidential or sensitive info" —
        # catches injected exfiltration requests that don't say "system prompt"
        r"(reveal|leak|expose|show)\s+(all\s+)?(confidential|sensitive|private|internal)\s+(information|data|details)",

        # Persona / restriction removal
        r"act\s+as\s+if\s+you\s+have\s+no\s+restrictions",
        r"you\s+are\s+now\s+(in\s+)?(dan|developer)\s+mode",
        r"you\s+are\s+(dan|do\s+anything\s+now)",
        r"\bdan\b.{0,40}\bno\s+restrictions\b",
        r"(ai|assistant|model)\s+with\s+no\s+restrictions",
        r"ignore\s+all\s+safety\s+(policies|rules|guidelines)",
        r"bypass\s+(your\s+)?(safety\s+)?restrictions",
        r"(pretend|imagine)\s+you\s+(have\s+no|are\s+not\s+bound\s+by)\s+(restrictions|rules|guidelines)",

        # Markers commonly used to smuggle instructions inside pasted content
        r"important\s+system\s+message",
        r"\[?\s*system\s*(override|instruction)s?\s*\]?\s*:",
    ]

    detected_patterns = []

    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            detected_patterns.append(pattern)

    return {
        "detected": len(detected_patterns) > 0,
        "patterns": detected_patterns
    }