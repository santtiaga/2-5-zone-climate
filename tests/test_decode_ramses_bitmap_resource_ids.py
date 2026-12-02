#!/usr/bin/env python3
"""Regression tests for RAMSES 27 bitmap TOC and semantic sidecar joins."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "decode_ramses_27_bitmaps.py"
SPEC = importlib.util.spec_from_file_location("decode_ramses_27_bitmaps", TOOL)
decoder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(decoder)


class BitmapIdentityTests(unittest.TestCase):
    def test_toc_hash_registration_rejects_duplicate(self):
        key = bytes.fromhex("00112233445566778899aabbccddeeff")
        table = {}
        decoder.register_toc_hash(table, key, 0)
        with self.assertRaisesRegex(ValueError, "Duplicate main TOC hash"):
            decoder.register_toc_hash(table, key, 1)

    def test_semantic_ids_joins_exact_hash_transform(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "icons.res.ids"
            printed = bytes.fromhex("00112233445566778899aabbccddeeff")
            canonical = (printed[:8][::-1] + printed[8:][::-1]).hex()
            path.write_text("0x" + printed.hex() + " icon_example\n", encoding="utf-8")
            result = decoder.semantic_ids(path, {canonical: 4})
        self.assertEqual(result[4]["name"], "icon_example")
        self.assertEqual(result[4]["sidecar_id"], printed.hex())

    def test_semantic_ids_preserves_multiple_names_for_one_toc(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "aliases.res.ids"
            first = bytes.fromhex("00112233445566778899aabbccddeeff")
            second = bytes.fromhex("00112233445566778899aabbccddeefe")
            first_hash = (first[:8][::-1] + first[8:][::-1]).hex()
            second_hash = (second[:8][::-1] + second[8:][::-1]).hex()
            path.write_text(
                "0x" + first.hex() + " primary_name\n"
                + "0x" + second.hex() + " alternate_name\n",
                encoding="utf-8",
            )
            # Two distinct semantic IDs may resolve to the same TOC resource.
            result = decoder.semantic_ids(path, {first_hash: 4, second_hash: 4})
        self.assertEqual(result[4]["name"], "primary_name")
        self.assertEqual(result[4]["aliases"][0]["name"], "alternate_name")

    def test_semantic_ids_rejects_repeated_alias_identifier(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.res.ids"
            printed = bytes.fromhex("00112233445566778899aabbccddeeff")
            canonical = (printed[:8][::-1] + printed[8:][::-1]).hex()
            record = "0x" + printed.hex() + " first_name\n"
            path.write_text(record + record.replace("first_name", "second_name"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate sidecar id"):
                decoder.semantic_ids(path, {canonical: 4})

    def test_semantic_ids_requires_full_main_toc_coverage(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "partial.res.ids"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not cover every main TOC"):
                decoder.semantic_ids(path, {"00" * 16: 0})


if __name__ == "__main__":
    unittest.main()
