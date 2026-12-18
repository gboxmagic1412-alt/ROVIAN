"""ROVIAN v1.0 - Experimental AI Communication Protocol."""

import json
import uuid
import base64
from datetime import datetime, timezone

PROTOCOL = "ROVIAN"
VERSION = "1.0"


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


def encode_message(message):
    """Serialize and Base64-encode a ROVIAN message."""
    raw = json.dumps(
        message, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def decode_message(encoded):
    """Decode and validate a ROVIAN message."""
    raw = base64.b64decode(
        encoded.encode("ascii"), altchars=b"-_", validate=True
    )
    message = json.loads(raw.decode("utf-8"))
    if message.get("protocol") != PROTOCOL:
        raise ValueError("Unknown protocol")
    if message.get("version") != VERSION:
        raise ValueError("Unsupported protocol version")
    required = ("message_id", "sender", "receiver", "message_type", "payload")
    if not all(key in message for key in required):
        raise ValueError("Missing required message field")
    return message
