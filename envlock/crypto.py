"""Encryption and decryption helpers for envlock."""

from __future__ import annotations

import base64
import os

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITERATIONS = 480_000
SALT_SIZE = 16


def derive_key(passphrase: str, salt: bytes) -> bytes:
    """Derive a Fernet key from a passphrase and salt."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    raw_key = kdf.derive(passphrase.encode("utf-8"))
    return base64.urlsafe_b64encode(raw_key)


def encrypt_text(plaintext: str, passphrase: str) -> str:
    """Encrypt plaintext and return a base64 payload containing salt + ciphertext."""
    salt = os.urandom(SALT_SIZE)
    key = derive_key(passphrase, salt)
    token = Fernet(key).encrypt(plaintext.encode("utf-8"))
    bundle = salt + token
    return base64.urlsafe_b64encode(bundle).decode("utf-8")


def decrypt_text(payload: str, passphrase: str) -> str:
    """Decrypt a base64 payload containing salt + ciphertext."""
    try:
        bundle = base64.urlsafe_b64decode(payload.encode("utf-8"))
    except Exception as exc:  # pragma: no cover - defensive path
        raise ValueError("Encrypted payload is malformed.") from exc
    if len(bundle) <= SALT_SIZE:
        raise ValueError("Encrypted payload is malformed.")
    salt = bundle[:SALT_SIZE]
    token = bundle[SALT_SIZE:]
    key = derive_key(passphrase, salt)
    try:
        decrypted = Fernet(key).decrypt(token)
    except InvalidToken as exc:
        raise ValueError("Invalid passphrase or encrypted data.") from exc
    return decrypted.decode("utf-8")

