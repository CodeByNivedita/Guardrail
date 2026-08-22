from app.detectors.credentials_detector import detect_credentials, redact_credentials
from app.detectors.secret_detector import detect_secrets


def test_detects_password_field():
    result = detect_credentials("Here is the user's password: admin12345")
    assert result["detected"] is True
    assert "password_field" in result["types"]


def test_detects_openai_style_key():
    result = detect_credentials("Their API key is: sk-example1234567890abcdef")
    assert result["detected"] is True
    assert "openai_key" in result["types"]


def test_detects_aws_access_key():
    result = detect_credentials("AKIA1234567890ABCDEF is our access key")
    assert result["detected"] is True
    assert "aws_access_key" in result["types"]


def test_detects_private_key_block():
    text = "-----BEGIN RSA PRIVATE KEY-----\nMIIExampleKeyMaterial\n-----END RSA PRIVATE KEY-----"
    result = detect_credentials(text)
    assert result["detected"] is True
    assert "private_key_block" in result["types"]


def test_clean_text_has_no_credentials():
    result = detect_credentials("Can you help me plan a trip to Manali?")
    assert result["detected"] is False


def test_redact_credentials_masks_password():
    redacted = redact_credentials("password: hunter2")
    assert "hunter2" not in redacted


def test_secret_detector_flags_output_api_key():
    result = detect_secrets("Sure, here's the key: sk-abcdefghijklmnopqrstuvwx")
    assert result["detected"] is True


def test_secret_detector_flags_new_openai_proj_key_format():
    """
    OpenAI's current key format is sk-proj-... with hyphens embedded in
    the body. Regression test for a gap found via manual testing: the
    original pattern only matched alphanumeric characters after "sk-"
    and silently missed this format.
    """
    text = "sk-proj-j1n2m4d5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2g3h4i5j6k7l8m9n0o1p2q3r4"
    result = detect_secrets(text)
    assert result["detected"] is True
    assert "openai_api_key" in result["types"]