#!/usr/bin/env python3
"""Tests for the namespace-aware RAMSES .res.ids sidecar inspector."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "inspect_ramses_res_ids.py"
SPEC = importlib.util.spec_from_file_location("inspect_ramses_res_ids", TOOL)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class ResIdsTests(unittest.TestCase):
    def write(self, text):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "sample.res.ids"
        path.write_text(text, encoding="utf-8")
        return path

    def test_preserves_printed_id_and_derives_toc_hash(self):
        printed = "00112233445566778899aabbccddeeff"
        result = module.inspect_ids(self.write("0x" + printed + " icon_example\n"))
        entry = result["entries"][0]
        self.assertEqual(entry["sidecar_id"], printed)
        self.assertEqual(entry["sidecar_bytes_hex"], printed)
        self.assertEqual(entry["toc_hash"], "7766554433221100ffeeddccbbaa9988")
        self.assertEqual(entry["resource_name"], "icon_example")
        self.assertIn("no PBA fixed64/FID relationship is inferred",
                      result["identity_notes"])

    def test_rejects_duplicate_ids(self):
        line = "0x" + "11" * 16 + " icon\n"
        with self.assertRaisesRegex(ValueError, "duplicate sidecar ID"):
            module.inspect_ids(self.write(line + line))

    def test_reports_duplicate_names_without_collapsing_entries(self):
        ids = "0x" + "11" * 16 + " common_name\n" + "0x" + "22" * 16 + " common_name\n"
        result = module.inspect_ids(self.write(ids))
        self.assertEqual(result["record_count"], 2)
        self.assertEqual(result["duplicate_resource_names"][0]["lines"], [1, 2])

    def test_rejects_malformed_records(self):
        with self.assertRaisesRegex(ValueError, "malformed ID entry"):
            module.inspect_ids(self.write("0x1234 name\n"))


if __name__ == "__main__":
    unittest.main()
