import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "decode_ramses_27_bitmaps.py"
SPEC = importlib.util.spec_from_file_location("decode_ramses_27_bitmaps", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Argb1555Tests(unittest.TestCase):
    def test_argb1555_channel_order_and_alpha(self):
        # Little-endian words: opaque white/black, then transparent red/green/blue.
        raw = bytes.fromhex("ffff 0080 007c e003 1f00 0000")
        decoded = MODULE.decode_argb1555(raw, 6, 1)
        pixels = [tuple(decoded[i:i + 4]) for i in range(0, len(decoded), 4)]
        self.assertEqual(pixels, [
            (255, 255, 255, 255),
            (0, 0, 0, 255),
            (255, 0, 0, 0),
            (0, 255, 0, 0),
            (0, 0, 255, 0),
            (0, 0, 0, 0),
        ])

    def test_argb1555_rejects_wrong_payload_size(self):
        with self.assertRaises(ValueError):
            MODULE.decode_argb1555(b"\\x00", 1, 1)


if __name__ == "__main__":
    unittest.main()
