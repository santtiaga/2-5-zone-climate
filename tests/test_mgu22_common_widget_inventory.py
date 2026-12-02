#!/usr/bin/env python3
"""Regression tests for multi-field MGU22 PBW envelopes."""
import importlib.util
import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts/research"))

SCRIPT = Path(__file__).parents[1] / "scripts/research/mgu22_common_widget_inventory.py"
SPEC = importlib.util.spec_from_file_location("mgu22_common_widget_inventory", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def varint(value):
    out = bytearray()
    while value > 0x7f:
        out.append((value & 0x7f) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def length_field(number, payload):
    return varint((number << 3) | 2) + varint(len(payload)) + payload


class PBWRootWireTests(unittest.TestCase):
    def test_single_field_one_root(self):
        payload = length_field(1, b"eWidgetType_Test")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "single.pbw"
            path.write_bytes(payload)
            record = MODULE.inspect(path, Path(tmp))
        self.assertEqual(record["root_wire_format"], "raw-protobuf-wire")
        self.assertEqual(record["root_field_counts"], {"1": 1})
        self.assertIn("eWidgetType_Test", record["widget_types"])

    def test_repeated_field_one_and_field_two_roots(self):
        payload = (length_field(1, b"eWidgetType_Test")
                   + length_field(1, b"ImportExample")
                   + length_field(2, b"eParam_Visible"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "multi.pbw"
            path.write_bytes(payload)
            record = MODULE.inspect(path, Path(tmp))
        self.assertEqual(record["root_field_counts"], {"1": 2, "2": 1})
        self.assertEqual(record["imports"], ["ImportExample"])
        self.assertEqual(record["parameters"], ["eParam_Visible"])


if __name__ == "__main__":
    unittest.main()
