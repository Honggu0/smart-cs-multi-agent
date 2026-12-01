"""Provision two local-demo credentials, exclusively; never print credential values."""

import argparse
import hashlib
import json
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def provision(folder: Path) -> None:
    # Reserve a fresh directory first. Never replace/rotate an existing identity store.
    folder.mkdir(parents=True, exist_ok=False, mode=0o700)
    tokens = {user_id: secrets.token_urlsafe(32) for user_id in ("demo-user-a", "demo-user-b")}
    documents = {
        "auth.json": {
            "users": {
                user_id: hashlib.sha256(token.encode("utf-8")).hexdigest()
                for user_id, token in tokens.items()
            },
            "session_signing_key": secrets.token_hex(32),
        },
        "demo-credentials.json": tokens,
    }
    for name, content in documents.items():
        descriptor = os.open(folder / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(content, stream, ensure_ascii=False, indent=2)
            stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=ROOT / ".local")
    args = parser.parse_args()
    provision(args.directory)
    print(f"Created {args.directory / 'auth.json'}")
    print(
        f"Read your tokens locally from {args.directory / 'demo-credentials.json'}; do not commit/share it."
    )


if __name__ == "__main__":
    main()
