#!/usr/bin/env python3
"""Tests for fixed64 resource-reference byte occurrence scanning."""
import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "scan_mgu22_fixed64_reference_occurrences.py"
SPEC = importlib.util.spec_from_file_location("scan_mgu22_fixed64_reference_occurrences", TOOL)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class Fixed64OccurrenceScanTests(unittest.TestCase):
    def test_patterns_include_full_and_split_values(self):
        value = (0x12345678 << 32) | 0x5000090E
        labels = {label for label, _ in mod.patterns(value)}
        self.assertIn("uint64_le", labels)
        self.assertIn("uint64_be", labels)
        self.assertIn("low32_le", labels)
        self.assertIn("high32_le", labels)

    def test_scan_stream_finds_cross_chunk_occurrence(self):
        value = 0x5000090E
        needle = value.to_bytes(8, "little")
        class TinyStream:
            def __init__(self, data):
                self.data = data
            def read(self, size):
                part, self.data = self.data[:3], self.data[3:]
                return part
        hits = mod.scan_stream(TinyStream(b"abc" + needle + b"xyz"),
                               [("uint64_le", needle)], "fixture")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["offset"], 3)


    def test_scan_stream_does_not_duplicate_match_in_carry(self):
        value = 0x5000090E
        needle = value.to_bytes(8, "little")
        class TinyStream:
            def __init__(self, data):
                self.data = data
            def read(self, size):
                part, self.data = self.data[:5], self.data[5:]
                return part
        hits = mod.scan_stream(TinyStream(needle + b"tail"),
                               [("uint64_le", needle)], "fixture")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["offset"], 0)

    def test_scan_zip_reports_member_and_offset(self):
        value = 0x5000090E
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "fixture.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("resources/metadata.bin", b"xx" + value.to_bytes(4, "little"))
            hits = mod.scan_zip(archive, mod.patterns(value))
        self.assertTrue(any("resources/metadata.bin" in x["source"] for x in hits))
        self.assertTrue(any(x["offset"] == 2 for x in hits))

    def test_scan_directory_finds_ascii_hex(self):
        value = 0x5000090E
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ids.txt"
            path.write_text("0x5000090E icon_name\n", encoding="ascii")
            result = mod.scan(value, [Path(directory)], [])
        self.assertTrue(any(x["match_type"] == "hex_upper" for x in result["hits"]))


if __name__ == "__main__":
    unittest.main()
