#!/usr/bin/env python3
"""Tests for the MGU22 HMI FID registry occurrence scanner."""
import importlib.util
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "scan_mgu22_hmi_fid_registry.py"
SPEC = importlib.util.spec_from_file_location("scan_mgu22_hmi_fid_registry", TOOL)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class HmiFidRegistryScannerTests(unittest.TestCase):
    def test_patterns_cover_endian_and_text_forms(self):
        labels = {label for label, _ in mod.make_patterns(0x5000090E)}
        self.assertIn("uint32_le", labels)
        self.assertIn("uint32_be", labels)
        self.assertIn("hex_0x_upper", labels)
        self.assertIn("decimal_ascii", labels)

    def test_scanner_reports_offset_and_context(self):
        needle = (0x5000090E).to_bytes(4, "little")
        hits = mod.scan_many(io.BytesIO(b"prefix" + needle + b"suffix"),
                             "fixture.bin", [("0x5000090E", "uint32_le", needle)])
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["offset"], 6)
        self.assertEqual(hits[0]["fid"], "0x5000090E")
        self.assertIn("prefix", hits[0]["context_ascii"])

    def test_scanner_does_not_duplicate_chunk_boundary_match(self):
        needle = (0x5000090E).to_bytes(4, "little")
        hits = mod.scan_many(io.BytesIO(b"xx" + needle + b"yy"),
                             "fixture.bin", [("0x5000090E", "uint32_le", needle)],
                             chunk_size=4)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["offset"], 2)

    def test_zip_scan_preserves_member_path(self):
        fid = 0x20033340
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "fixture.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("registry/text_ids.bin", b"xx" + fid.to_bytes(4, "big"))
            hits = mod.scan_zip(archive, {"0x20033340": mod.make_patterns(fid)})
        self.assertTrue(any("registry/text_ids.bin" in h["source"] for h in hits))
        self.assertTrue(any(h["offset"] == 2 and h["match_type"] == "uint32_be" for h in hits))

    def test_root_scan_finds_known_fids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.txt"
            path.write_text("Icon=0x50000137\n", encoding="ascii")
            result = mod.scan([Path(directory)], [], [0x50000137])
        self.assertTrue(any(h["match_type"] == "hex_0x_upper" for h in result["hits"]))


if __name__ == "__main__":
    unittest.main()
