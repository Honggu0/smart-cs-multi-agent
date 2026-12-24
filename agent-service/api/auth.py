"""Local-demo bearer authentication and owner-bound opaque session IDs.

No client-supplied user ID becomes a principal. Tokens are provisioned out of
band; this is deliberately smaller than a password/account-management service.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, SecretStr, field_validator

ROOT = Path(__file__).resolve().parent.parent
bearer = HTTPBearer(auto_error=False)


class Principal(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    user_id: str


class AuthSettings(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    users: dict[str, str]  # user_id -> SHA256 of a high-entropy provisioned token
    session_signing_key: SecretStr

    @field_validator("users")
    @classmethod
    def valid_users(cls, users):
        if not users or len(set(users.values())) != len(users):
            raise ValueError("Unique credentials are required")
        for user_id, digest in users.items():
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", user_id) or user_id == "anonymous":
                raise ValueError("Invalid principal identifier")
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("Expected a SHA256 token digest")
        return users

    @field_validator("session_signing_key")
    @classmethod
    def valid_signing_key(cls, key):
        if not re.fullmatch(r"[0-9a-f]{64}", key.get_secret_value()):
            raise ValueError("Expected a 256-bit signing key encoded as hex")
        return key

    def authenticate(self, token: str) -> Principal:
        if not token or len(token) > 512:
            raise unauthenticated()
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        matched = None
        # Compare fixed-size hashes without logging or retaining the bearer token.
        for user_id, expected in self.users.items():
            if hmac.compare_digest(digest, expected):
                matched = user_id
        if matched is None:
            raise unauthenticated()
        return Principal(user_id=matched)

    def _signature(self, user_id: str, nonce: str) -> str:
        content = json.dumps([user_id, nonce], separators=(",", ":")).encode("utf-8")
        return hmac.new(
            bytes.fromhex(self.session_signing_key.get_secret_value()), content, hashlib.sha256
        ).hexdigest()

    def create_session(self, user_id: str) -> str:
        nonce = uuid.uuid4().hex
        return f"{nonce}.{self._signature(user_id, nonce)}"

    def validate_session(self, session_id: str, user_id: str) -> str:
        if not re.fullmatch(r"[0-9a-f]{32}\.[0-9a-f]{64}", session_id):
            raise forbidden_session()
        nonce, signature = session_id.split(".")
        if not hmac.compare_digest(signature, self._signature(user_id, nonce)):
            raise forbidden_session()
        return session_id


def unauthenticated() -> HTTPException:
    return HTTPException(
        status_code=401, detail="需要有效的访问凭据", headers={"WWW-Authenticate": "Bearer"}
    )


def forbidden_session() -> HTTPException:
    return HTTPException(status_code=403, detail="无权访问此会话，或会话标识无效")


@lru_cache(maxsize=1)
def get_auth_settings() -> AuthSettings:
    path = Path(os.getenv("SMARTCS_AUTH_FILE", str(ROOT / ".local/auth.json")))
    try:
        return AuthSettings.model_validate_json(path.read_text("utf-8"))
    except (OSError, ValueError):
        # Pydantic/file errors can contain sensitive configuration; never expose them.
        raise HTTPException(status_code=503, detail="本地认证尚未正确配置") from None


def authenticated_principal(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> Principal:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthenticated()
    return get_auth_settings().authenticate(credentials.credentials)


def session_for(
    principal: Principal, requested: str | None, claimed_user: str | None = None
) -> str:
    # Direct internal callers must also provide an actual principal, never Depends().
    if not isinstance(principal, Principal):
        raise unauthenticated()
    if claimed_user is not None and claimed_user != principal.user_id:
        raise HTTPException(status_code=403, detail="请求中的用户与认证身份不匹配")
    settings = get_auth_settings()
    return (
        settings.create_session(principal.user_id)
        if requested is None
        else settings.validate_session(requested, principal.user_id)
    )
