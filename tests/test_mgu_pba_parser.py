#!/usr/bin/env python3
"""Standard-library tests for the structural PBA instance parser."""
import importlib.util
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "inspect_mgu_pba_instances.py"
SPEC = importlib.util.spec_from_file_location("inspect_mgu_pba_instances", TOOL)
parser = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(parser)


def varint(number):
    out = bytearray()
    while number > 0x7F:
        out.append((number & 0x7F) | 0x80)
        number >>= 7
    out.append(number)
    return bytes(out)


def field(number, wire, payload):
    tag = (number << 3) | wire
    if wire == 0:
        return varint(tag) + varint(payload)
    if wire == 1:
        return varint(tag) + payload
    if wire == 2:
        return varint(tag) + varint(len(payload)) + payload
    if wire == 5:
        return varint(tag) + payload
    raise ValueError(wire)


def string_wrapper(value):
    return field(2, 2, value.encode("utf-8"))


class PbaParserTests(unittest.TestCase):
    def test_wire_reader_varint_and_fixed64(self):
        raw = field(1, 0, 17) + field(2, 1, b"12345678")
        parsed = list(parser.fields(raw))
        self.assertEqual(parsed[0][0:3], (1, 0, 17))
        self.assertEqual(parsed[1][0:3], (2, 1, b"12345678"))

    def test_nested_string_wrapper(self):
        self.assertEqual(parser.wrapped_string(string_wrapper("Value")), "Value")

    def test_observed_icon_fid_wrapper(self):
        value = field(69, 1, (0x5000090E).to_bytes(8, "little"))
        record = field(1, 2, string_wrapper("IconLeft")) + field(2, 2, value)
        parsed = parser.parse_override(record)
        self.assertEqual(parsed["name"], "IconLeft")
        self.assertEqual(parsed["resource_fids"][0]["fid"], "0x5000090E")


    def test_fixed64_reference_preserves_full_value_and_nested_field_path(self):
        full_value = (0x12345678 << 32) | 0x5000090E
        value = field(69, 1, full_value.to_bytes(8, "little"))
        record = field(1, 2, string_wrapper("IconRight")) + field(2, 2, value)

        parsed = parser.parse_override(record)
        ref = parsed["resource_fids"][0]

        self.assertEqual(ref["uint64_le"], full_value)
        self.assertEqual(ref["high32"], 0x12345678)
        self.assertEqual(ref["low32_candidate"], "0x5000090E")
        self.assertEqual(ref["field_path"], [2, 69])
        self.assertEqual(ref["interpretation"],
                         "observed_fixed64_wrapper_low32_candidate")

    def test_text_override(self):
        value = field(9, 2, b"0")
        record = field(1, 2, string_wrapper("TextValue")) + field(2, 2, value)
        parsed = parser.parse_override(record)
        self.assertEqual(parsed["name"], "TextValue")
        self.assertEqual(parsed["strings"], ["0"])


if __name__ == "__main__":
    unittest.main()
