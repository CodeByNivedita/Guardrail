from app.detectors.loaders import run_output_detectors
from app.policy import evaluate_output


def check_output(llm_output: str) -> dict:
    """
    Run output security detectors and evaluate the policy.
    """

    if not llm_output or not llm_output.strip():
        return {
            "allowed": False,
            "reason": "LLM returned an empty response",
            "detectors": {}
        }

    detector_results = run_output_detectors(llm_output)

    policy_result = evaluate_output(detector_results)

    return {
        "allowed": policy_result["action"] == "allow",
        "reason": policy_result["reason"],
        "detectors": detector_results
    }