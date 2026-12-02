#!/usr/bin/env python3
"""PBKDF2 + Fernet + HMAC-SHA256 local vault encryption for Two-Room case isolation."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from typing import Any

from cryptography.fernet import Fernet


_DEFAULT_PASS = os.environ.get("COMMAND_CASE_VAULT_SECRET", "nalanda-command-case-studio-v4-two-room-seal")


def _derive_keys(passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, 100_000, dklen=64)
    fernet_key = base64.urlsafe_b64encode(dk[:32])
    hmac_key = dk[32:]
    return fernet_key, hmac_key


def seal_payload(payload: dict[str, Any], passphrase: str | None = None) -> dict[str, str]:
    """Encrypt and HMAC-seal a JSON-serializable Room 2 secret payload."""
    secret = passphrase or _DEFAULT_PASS
    salt = os.urandom(16)
    fernet_key, hmac_key = _derive_keys(secret, salt)
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    token = Fernet(fernet_key).encrypt(raw)
    sig = hmac.new(hmac_key, salt + token, hashlib.sha256).hexdigest()
    return {
        "salt_b64": base64.b64encode(salt).decode("ascii"),
        "ciphertext": token.decode("ascii"),
        "hmac_sha256": sig,
    }


def unseal_payload(envelope: dict[str, str], passphrase: str | None = None) -> dict[str, Any]:
    """Verify HMAC and decrypt a sealed Room 2 payload."""
    secret = passphrase or _DEFAULT_PASS
    salt = base64.b64decode(envelope["salt_b64"].encode("ascii"))
    token = envelope["ciphertext"].encode("ascii")
    fernet_key, hmac_key = _derive_keys(secret, salt)
    expected_sig = hmac.new(hmac_key, salt + token, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_sig, envelope.get("hmac_sha256", "")):
        raise ValueError("VAULT_HMAC_MISMATCH: Sealed case integrity check failed.")
    raw = Fernet(fernet_key).decrypt(token)
    return json.loads(raw.decode("utf-8"))
