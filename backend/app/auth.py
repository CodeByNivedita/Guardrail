import os

from fastapi import Header, HTTPException


def require_api_key(x_api_key: str = Header(default=None)):
    """
    Simple shared-secret auth for the deployed gateway. Set GATEWAY_API_KEY
    in the environment; requests must send it as the X-API-Key header.

    This is intentionally simple (no user accounts, no JWT) — it exists
    to stop the deployed endpoint from being hit anonymously and burning
    through the Gemini quota, not to be a full auth system.
    """
    expected_key = os.getenv("GATEWAY_API_KEY")

    # If no key is configured (e.g. local dev), don't lock the developer out.
    if not expected_key:
        return

    if x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Missing or invalid API key")