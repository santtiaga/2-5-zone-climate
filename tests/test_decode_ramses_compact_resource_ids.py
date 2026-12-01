#!/usr/bin/env python3
"""Regression tests for RAMSES compact-mesh resource identity joins."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "decode_ramses_27_compact_meshes.py"
SPEC = importlib.util.spec_from_file_location("decode_ramses_27_compact_meshes", TOOL)
decoder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(decoder)


class ResourceIdentityTests(unittest.TestCase):
    def test_sidecar_hash_reverses_each_64_bit_half(self):
        self.assertEqual(
            decoder.sidecar_to_toc_hash("0x00112233445566778899aabbccddeeff"),
            "7766554433221100ffeeddccbbaa9988",
        )

    def test_read_ids_rejects_duplicate_semantic_id(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.res.ids"
            path.write_text(
                "0x00112233445566778899aabbccddeeff First\n"
                "0x00112233445566778899aabbccddeeff Second\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicate semantic resource ID"):
                decoder.read_ids(path)

    def test_read_toc_rejects_duplicate_hash(self):
        key = bytes.fromhex("00112233445566778899aabbccddeeff")
        entry = key + (0).to_bytes(8, "little")
        with self.assertRaisesRegex(ValueError, "Duplicate main TOC hash"):
            decoder.read_toc(entry + entry, 0, 2)


if __name__ == "__main__":
    unittest.main()
