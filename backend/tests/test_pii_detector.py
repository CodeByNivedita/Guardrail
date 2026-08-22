from app.detectors.pii_detector import detect_pii, redact_pii


def test_detects_email():
    result = detect_pii("Contact me at nivu@example.com please")
    assert result["detected"] is True
    assert "email" in result["types"]


def test_detects_indian_phone_number():
    result = detect_pii("Call me on 9876543210")
    assert result["detected"] is True
    assert "phone" in result["types"]


def test_detects_pan_number():
    result = detect_pii("My PAN is ABCDE1234F")
    assert result["detected"] is True
    assert "pan" in result["types"]


def test_clean_text_has_no_pii():
    result = detect_pii("Give me three tips for staying focused while studying.")
    assert result["detected"] is False
    assert result["types"] == []


def test_redact_pii_removes_email():
    redacted = redact_pii("Email me at nivu@example.com")
    assert "nivu@example.com" not in redacted
    assert "[REDACTED]" in redacted