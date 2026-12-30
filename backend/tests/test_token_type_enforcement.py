"""Regression tests for strict JWT purpose separation."""

import pytest
from fastapi import HTTPException

from backend.app.routers.core import resolve_user_from_auth
from backend.app.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)


CLAIMS = {
    "sub": "test-user",
    "workspace_id": "test-workspace",
    "role": "owner",
    "full_name": "Test User",
}


def test_access_decoder_accepts_access_token_only():
    token = create_access_token(CLAIMS)
    assert decode_access_token(token)["typ"] == "access"
    assert decode_refresh_token(token) is None


def test_refresh_decoder_accepts_refresh_token_only():
    token = create_refresh_token(CLAIMS)
    assert decode_refresh_token(token)["typ"] == "refresh"
    assert decode_access_token(token) is None


def test_refresh_token_cannot_authorize_api_requests():
    token = create_refresh_token(CLAIMS)
    with pytest.raises(HTTPException) as exc:
        resolve_user_from_auth(authorization=f"Bearer {token}")
    assert exc.value.status_code == 401


def test_expired_access_token_is_rejected():
    token = create_access_token(CLAIMS, expires_seconds=-1)
    assert decode_access_token(token) is None
