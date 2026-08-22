from app.config import load_policies


POLICIES = load_policies()


def evaluate_input(detector_results: dict) -> dict:
    """
    Evaluate input detector results using configured policies.
    """

    input_policies = POLICIES.get("input", {})

    for detector_name, result in detector_results.items():

        if not result.get("detected", False):
            continue

        policy = input_policies.get(detector_name, {})
        action = policy.get("action", "allow")

        if action in ["block", "redact"]:
            return {
                "action": action,
                "reason": f"{detector_name} detected"
            }

    return {
        "action": "allow",
        "reason": None
    }

def evaluate_output(detector_results: dict) -> dict:
    """
    Evaluate output detector results using configured policies.
    """

    output_policies = POLICIES.get("output", {})

    # Check each detected output threat
    for detector_name, result in detector_results.items():

        if not result.get("detected", False):
            continue

        policy = output_policies.get(detector_name, {})
        action = policy.get("action", "allow")

        if action == "block":
            return {
                "action": "block",
                "reason": f"{detector_name} detected"
            }

    return {
        "action": "allow",
        "reason": None
    }