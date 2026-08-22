import time
import uuid

from app.gateway.input_guard import check_input
from app.gateway.output_guard import check_output
from app.llm.gemini import generate_response
from app.observability.audit import log_security_event
from app.observability.metrics import metrics


def run_pipeline(user_input: str) -> dict:
    """
    Main LLM Security Gateway pipeline.

    Flow:
    User Input
        ↓
    Input Guard
        ↓
    Gemini
        ↓
    Output Guard
        ↓
    Final Response

    Every request is tracked using:
    - request_id
    - detector
    - action
    - latency
    - status
    """

    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    # 1. INPUT GUARD
    input_result = check_input(user_input)

    if not input_result["allowed"]:
        latency_ms = (time.perf_counter() - start_time) * 1000
        detector = get_triggered_detector(input_result.get("detectors", {}))

        log_security_event(
            request_id=request_id,
            detector=detector,
            action="block",
            latency_ms=latency_ms,
            status="blocked",
        )
        metrics.record_event(
            detector=detector,
            action="block",
            latency_ms=latency_ms,
            status="blocked",
        )

        return {
            "status": "blocked",
            "stage": "input_guard",
            "reason": input_result["reason"],
            "request_id": request_id,
        }

    # Use sanitized/redacted input when provided
    safe_input = input_result.get("input", user_input)

    # 2. LLM
    try:
        llm_response = generate_response(safe_input)
    except Exception as e:
        latency_ms = (time.perf_counter() - start_time) * 1000

        log_security_event(
            request_id=request_id,
            detector="llm",
            action="error",
            latency_ms=latency_ms,
            status="error",
        )
        metrics.record_event(
            detector="llm",
            action="error",
            latency_ms=latency_ms,
            status="error",
        )

        return {
            "status": "error",
            "stage": "llm",
            "reason": str(e),
            "request_id": request_id,
        }

    # 3. OUTPUT GUARD
    output_result = check_output(llm_response)

    if not output_result["allowed"]:
        latency_ms = (time.perf_counter() - start_time) * 1000
        detector = get_triggered_detector(output_result.get("detectors", {}))

        log_security_event(
            request_id=request_id,
            detector=detector,
            action="block",
            latency_ms=latency_ms,
            status="blocked",
        )
        metrics.record_event(
            detector=detector,
            action="block",
            latency_ms=latency_ms,
            status="blocked",
        )

        return {
            "status": "blocked",
            "stage": "output_guard",
            "reason": output_result["reason"],
            "request_id": request_id,
        }

    # 4. SUCCESS
    latency_ms = (time.perf_counter() - start_time) * 1000

    log_security_event(
        request_id=request_id,
        detector="none",
        action="allow",
        latency_ms=latency_ms,
        status="success",
    )
    metrics.record_event(
        detector="none",
        action="allow",
        latency_ms=latency_ms,
        status="success",
    )

    return {
        "status": "success",
        "stage": "output_guard",
        "reason": input_result.get("reason"),  # e.g. "pii detected" if redaction happened
        "response": llm_response,
        "request_id": request_id,
    }


def get_triggered_detector(detectors: dict) -> str:
    """
    Return the name of the first detector that was triggered.
    """
    for detector_name, result in detectors.items():
        if isinstance(result, dict) and result.get("detected"):
            return detector_name

    return "input_guard"
