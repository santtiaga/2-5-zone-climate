#!/usr/bin/env python3
"""Synthetic protobuf fixtures for the structural MGU22 PBW logic parser."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "inspect_mgu_pbw_logic_graph.py"
SPEC = importlib.util.spec_from_file_location("inspect_mgu_pbw_logic_graph", TOOL)
parser = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(parser)


def varint(value):
    out = bytearray()
    while value > 0x7f:
        out.append((value & 0x7f) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def field(number, wire, value):
    tag = varint((number << 3) | wire)
    if wire == 0:
        return tag + varint(value)
    if wire == 2:
        return tag + varint(len(value)) + value
    if wire == 5:
        return tag + value
    raise ValueError(wire)


def wrapped_string(value):
    return field(2, 2, value.encode("ascii"))


def named_node(name, logic):
    payload = field(2, 2, field(5, 2, logic))
    return field(1, 2, wrapped_string(name)) + field(2, 2, payload)


def make_pbw(named_nodes):
    container = b"".join(field(5, 2, item) for item in named_nodes)
    return field(1, 2, container)


class PbWLogicGraphTests(unittest.TestCase):
    def test_named_node_and_source_reference(self):
        input_ref = field(1, 2, wrapped_string("Value"))
        logic = (
            field(1, 0, 17) + field(2, 0, 3) +
            field(3, 2, input_ref) + field(9, 0, 123)
        )
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "widget.pbw"
            path.write_bytes(make_pbw([named_node("Output", logic)]))
            result = parser.parse_pbw(path)

        self.assertEqual(result["node_count"], 1)
        node = result["nodes"][0]
        self.assertEqual(node["output_name"], "Output")
        self.assertEqual(node["node_type_id"], 17)
        self.assertEqual(node["port_type_ids"], [3])
        self.assertEqual(node["inputs"][0]["kind"], "reference")
        self.assertEqual(node["inputs"][0]["source"], "Value")
        self.assertTrue(node["raw_hex"])

    def test_inline_node_is_kept_structurally(self):
        inner = field(1, 0, 22) + field(2, 0, 5)
        inline_wrapper = field(5, 2, inner)
        input_record = field(2, 2, inline_wrapper)
        outer = field(1, 0, 11) + field(3, 2, input_record)
        parsed = parser.parse_logic_detail(outer)
        self.assertEqual(parsed["inputs"][0]["kind"], "inline_node")
        self.assertEqual(parsed["inputs"][0]["node"]["node_type_id"], 22)
        self.assertEqual(parsed["inputs"][0]["node"]["port_type_ids"], [5])

    def test_truncated_length_delimited_field_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Truncated length-delimited"):
            list(parser.fields(bytes([0x0a, 0x05, 0x41])))

    def test_invalid_top_level_container_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "not-a-pbw.bin"
            path.write_bytes(field(2, 0, 1))
            with self.assertRaisesRegex(ValueError, "top-level field-1"):
                parser.parse_pbw(path)


if __name__ == "__main__":
    unittest.main()
