"""Synthetic auth configuration for offline engineering tests; never used at runtime."""

import hashlib

from api.auth import AuthSettings


def settings():
    return AuthSettings(
        users={
            user_id: hashlib.sha256(f"{user_id}-token".encode("utf-8")).hexdigest()
            for user_id in ("synthetic-a", "synthetic-b", "fixture-user-a")
        },
        session_signing_key="ab" * 32,
    )
