

"""ROVIAN v1.0 - Experimental AI Communication Protocol."""

import json
import uuid
import base64
import os
from datetime import datetime, timezone

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

PROTOCOL = "ROVIAN"
VERSION = "1.0"
AAD = b"ROVIAN:1.0"


def create_message(sender, receiver, message_type, payload):
    """Create a structured ROVIAN message."""
    return {
        "protocol": PROTOCOL,
        "version": VERSION,
        "message_id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sender": sender,
        "receiver": receiver,
        "message_type": message_type,
        "payload": payload,
    }


def validate_message(message):
    """Validate a decoded ROVIAN message."""
    if message.get("protocol") != PROTOCOL:
        raise ValueError("Unknown protocol")
    if message.get("version") != VERSION:
        raise ValueError("Unsupported protocol version")

    required = (
        "message_id", "sender", "receiver",
        "message_type", "payload"
    )
    if not all(field in message for field in required):
        raise ValueError("Missing required message field")

    return message


def encode_message(message):
    """Serialize and Base64-encode a ROVIAN message."""
    raw = json.dumps(
        message, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def decode_message(encoded):
    """Decode and validate a ROVIAN message."""
    try:
        raw = base64.b64decode(
            encoded.encode("ascii"),
            altchars=b"-_",
            validate=True
        )
        message = json.loads(raw.decode("utf-8"))
        return validate_message(message)
    except (ValueError, UnicodeError, json.JSONDecodeError):
        raise ValueError("Invalid ROVIAN message") from None


def generate_key():
    """Generate a new AES-256 key, returned as Base64 text."""
    key = AESGCM.generate_key(bit_length=256)
    return base64.urlsafe_b64encode(key).decode("ascii")


def encrypt_message(message, key):
    """Encrypt a ROVIAN message using AES-256-GCM."""
    raw_key = base64.b64decode(
        key.encode("ascii"), altchars=b"-_", validate=True
    )
    nonce = os.urandom(12)

    raw_message = json.dumps(
        message, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")

    ciphertext = AESGCM(raw_key).encrypt(
        nonce, raw_message, AAD
    )

    return base64.urlsafe_b64encode(
        nonce + ciphertext
    ).decode("ascii")


def decrypt_message(token, key):
    """Decrypt and validate an AES-256-GCM ROVIAN message."""
    try:
        raw_key = base64.b64decode(
            key.encode("ascii"), altchars=b"-_", validate=True
        )
        data = base64.b64decode(
            token.encode("ascii"), altchars=b"-_", validate=True
        )

        if len(data) < 29:
            raise ValueError("Invalid encrypted message")

        nonce = data[:12]
        ciphertext = data[12:]

        plaintext = AESGCM(raw_key).decrypt(
            nonce, ciphertext, AAD
        )

        message = json.loads(plaintext.decode("utf-8"))
        return validate_message(message)

    except Exception:
        raise ValueError(
            "Decryption failed or message is invalid"
        ) from None
