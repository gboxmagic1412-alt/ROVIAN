import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rovian import create_message, encode_message, decode_message


class TestROVIAN(unittest.TestCase):
    def test_message_creation(self):
        message = create_message("AI_A", "AI_B", "TEXT", "Hello ROVIAN")
        self.assertEqual(message["protocol"], "ROVIAN")
        self.assertEqual(message["sender"], "AI_A")
        self.assertEqual(message["receiver"], "AI_B")

    def test_encode_decode(self):
        original = create_message("AI_A", "AI_B", "TEXT", "Hello ROVIAN")
        encoded = encode_message(original)
        decoded = decode_message(encoded)
        self.assertEqual(decoded, original)

    def test_invalid_protocol(self):
        message = create_message("AI_A", "AI_B", "TEXT", "Hello")
        message["protocol"] = "UNKNOWN"
        encoded = encode_message(message)
        with self.assertRaises(ValueError):
            decode_message(encoded)


if __name__ == "__main__":
    unittest.main()
