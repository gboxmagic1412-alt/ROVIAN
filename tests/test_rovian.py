

import unittest
import sys
import base64
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from rovian import (
    create_message,
    encode_message,
    decode_message,
    generate_key,
    encrypt_message,
    decrypt_message,
)


class TestROVIAN(unittest.TestCase):

    def setUp(self):
        self.message = create_message(
            "AI_A",
            "AI_B",
            "TEXT",
            "Hello ROVIAN"
        )
        self.key = generate_key()

    def test_message_creation(self):
        self.assertEqual(
            self.message["protocol"], "ROVIAN"
        )
        self.assertEqual(
            self.message["sender"], "AI_A"
        )
        self.assertEqual(
            self.message["receiver"], "AI_B"
        )

    def test_encode_decode(self):
        encoded = encode_message(self.message)
        decoded = decode_message(encoded)

        self.assertEqual(decoded, self.message)

    def test_invalid_protocol(self):
        message = self.message.copy()
        message["protocol"] = "UNKNOWN"

        encoded = encode_message(message)

        with self.assertRaises(ValueError):
            decode_message(encoded)

    def test_key_generation(self):
        key_bytes = base64.urlsafe_b64decode(
            self.key
        )

        self.assertEqual(len(key_bytes), 32)

    def test_encryption_decryption(self):
        encrypted = encrypt_message(
            self.message, self.key
        )

        decrypted = decrypt_message(
            encrypted, self.key
        )

        self.assertEqual(
            decrypted, self.message
        )

    def test_wrong_key_rejected(self):
        encrypted = encrypt_message(
            self.message, self.key
        )

        wrong_key = generate_key()

        with self.assertRaises(ValueError):
            decrypt_message(
                encrypted, wrong_key
            )

    def test_tampered_message_rejected(self):
        encrypted = encrypt_message(
            self.message, self.key
        )

        raw = bytearray(
            base64.urlsafe_b64decode(encrypted)
        )

        raw[-1] ^= 1

        tampered = base64.urlsafe_b64encode(
            raw
        ).decode("ascii")

        with self.assertRaises(ValueError):
            decrypt_message(
                tampered, self.key
            )


if __name__ == "__main__":
    unittest.main()
