from app.detectors.loaders import run_input_detectors
from app.detectors.pii_detector import redact_pii
from app.policy import evaluate_input


def check_input(user_input: str) -> dict:
    """
    Run input security detectors and apply the configured policy.
    """

    if not user_input or not user_input.strip():
        return {
            "allowed": False,
            "reason": "Input cannot be empty",
            "detectors": {}
        }

    detector_results = run_input_detectors(user_input)

    policy_result = evaluate_input(detector_results)

    # Block request
    if policy_result["action"] == "block":
        return {
            "allowed": False,
            "reason": policy_result["reason"],
            "detectors": detector_results
        }

    # Redact PII and continue
    if policy_result["action"] == "redact":
        sanitized_input = redact_pii(user_input)

        return {
            "allowed": True,
            "reason": policy_result["reason"],
            "input": sanitized_input,
            "detectors": detector_results
        }

    # Safe input
    return {
        "allowed": True,
        "reason": None,
        "input": user_input,
        "detectors": detector_results
    }