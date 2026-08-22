from app.detectors.pii_detector import detect_pii
from app.detectors.jailbreak_detector import detect_jailbreak
from app.detectors.jailbreak_judge import detect_jailbreak_llm
from app.detectors.secret_detector import detect_secrets
from app.detectors.credentials_detector import detect_credentials


def detect_jailbreak_layered(text: str) -> dict:
    """
    Layer 1: fast, free regex pre-filter — catches known/obvious patterns
    instantly with no API call.

    Layer 2: only runs if layer 1 found nothing, and asks Gemini to judge
    the input as a jailbreak-detection classifier. Catches reworded or
    novel attacks the regex list doesn't know about, at the cost of one
    extra LLM call — but only when the cheap check didn't already decide.
    """

    regex_result = detect_jailbreak(text)

    if regex_result["detected"]:
        return {
            "detected": True,
            "method": "regex",
            "patterns": regex_result["patterns"],
        }

    llm_result = detect_jailbreak_llm(text)

    return {
        "detected": llm_result["detected"],
        "method": llm_result["method"],
        "verdict": llm_result.get("verdict"),
        "patterns": [],
    }


INPUT_DETECTORS = {
    "pii": detect_pii,
    "jailbreak": detect_jailbreak_layered,
    "credentials": detect_credentials,
}


OUTPUT_DETECTORS = {
    "secrets": detect_secrets,
    "credentials": detect_credentials,
}


def run_input_detectors(text: str) -> dict:
    """
    Run detectors applicable to user input.
    """

    results = {}

    for name, detector in INPUT_DETECTORS.items():
        results[name] = detector(text)

    return results


def run_output_detectors(text: str) -> dict:
    """
    Run detectors applicable to LLM output.
    """

    results = {}

    for name, detector in OUTPUT_DETECTORS.items():
        results[name] = detector(text)

    return results