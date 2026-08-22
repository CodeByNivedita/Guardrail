from app.policy import evaluate_input, evaluate_output


def test_pii_detection_maps_to_redact_action():
    detector_results = {"pii": {"detected": True}, "jailbreak": {"detected": False}}
    result = evaluate_input(detector_results)
    assert result["action"] == "redact"


def test_jailbreak_detection_maps_to_block_action():
    detector_results = {"pii": {"detected": False}, "jailbreak": {"detected": True}}
    result = evaluate_input(detector_results)
    assert result["action"] == "block"


def test_no_detections_means_allow():
    detector_results = {"pii": {"detected": False}, "jailbreak": {"detected": False}}
    result = evaluate_input(detector_results)
    assert result["action"] == "allow"


def test_output_secrets_detection_blocks():
    detector_results = {"secrets": {"detected": True}}
    result = evaluate_output(detector_results)
    assert result["action"] == "block"


def test_output_clean_allows():
    detector_results = {"secrets": {"detected": False}}
    result = evaluate_output(detector_results)
    assert result["action"] == "allow"