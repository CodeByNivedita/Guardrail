import pytest


@pytest.fixture(autouse=True)
def no_real_gemini_calls(monkeypatch):
    """
    Every test runs with Gemini calls mocked out — no network, no API
    cost, no flakiness from model non-determinism. Individual tests can
    still override these with their own monkeypatch calls if they need
    a specific response.
    """

    def fake_generate_response(user_input: str) -> str:
        return f"[mock response] {user_input[:50]}"

    def fake_judge(text: str) -> dict:
        return {"detected": False, "verdict": "NO", "method": "llm_judge"}

    # Patch the source module...
    monkeypatch.setattr("app.llm.gemini.generate_response", fake_generate_response)
    monkeypatch.setattr("app.detectors.jailbreak_judge.detect_jailbreak_llm", fake_judge)

    # ...and every place that did `from x import y` and holds its own
    # reference, since patching the source alone won't affect those.
    monkeypatch.setattr(
        "app.gateway.pipeline.generate_response", fake_generate_response, raising=False
    )
    monkeypatch.setattr(
        "app.detectors.loaders.detect_jailbreak_llm", fake_judge, raising=False
    )