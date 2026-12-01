#!/usr/bin/env python3
"""Regression tests for structural MGU22 PBA diffing."""
import importlib.util
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "diff_mgu_pba.py"
SPEC = importlib.util.spec_from_file_location("diff_mgu_pba", TOOL)
diffmod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diffmod)


def sample(name="sample", text="Hello", mappings=None, children=None):
    if children is None:
        children = [{
            "widget_name": "Button",
            "parameter_mappings": mappings or [
                {"child_parameter": "Text", "instance_parameter": "Label"}
            ],
            "authored_overrides": [
                {"name": "Enabled", "strings": ["true"]}
            ],
        }]
    return {
        "source": name + ".pba",
        "pba_name": name,
        "root_inputs": [],
        "components": [{"instance_name": "Main", "children": children}],
    }


def wire_varint(number):
    out = bytearray()
    while number > 0x7F:
        out.append((number & 0x7F) | 0x80)
        number >>= 7
    out.append(number)
    return bytes(out)


def wire_field(number, wire, payload):
    tag = (number << 3) | wire
    if wire == 0:
        return wire_varint(tag) + wire_varint(payload)
    if wire == 2:
        return wire_varint(tag) + wire_varint(len(payload)) + payload
    raise ValueError(wire)


def wrapped(value):
    return wire_field(2, 2, value.encode("utf-8"))


def encode_pba(mapping_target="Label", override_value="Old"):
    """Build the observed PBA subset consumed by the production parser."""
    override_value_wire = wire_field(9, 2, override_value.encode("utf-8"))
    override = (
        wire_field(1, 2, wrapped("Text")) +
        wire_field(2, 2, override_value_wire)
    )
    override_item = wire_field(3, 2, override)
    override_group = wire_field(1, 2, override_item)
    child_override_container = wire_field(11, 2, override_group)

    mapping = (
        wire_field(1, 2, wrapped("Text")) +
        wire_field(2, 2, wrapped(mapping_target))
    )
    mapping_entry = wire_field(2, 2, mapping)
    child_mapping_container = wire_field(10, 2, mapping_entry)

    child = (
        wire_field(1, 2, wrapped("Button")) +
        child_mapping_container +
        child_override_container
    )
    component = (
        wire_field(1, 2, wrapped("Main")) +
        wire_field(6, 2, child)
    )
    pba_body = (
        wire_field(1, 2, wrapped("FixturePba")) +
        wire_field(9, 2, component)
    )
    return wire_field(1, 2, pba_body)


class PbaDiffTests(unittest.TestCase):

    def test_binary_pba_parser_output_flows_into_structural_diff(self):
        import tempfile

        parser = diffmod.PARSER
        with tempfile.TemporaryDirectory() as directory:
            left_path = Path(directory) / "baseline.pba"
            right_path = Path(directory) / "candidate.pba"
            left_path.write_bytes(encode_pba("Label", "Old"))
            right_path.write_bytes(encode_pba("Caption", "New"))

            left = parser.parse_pba(left_path)
            right = parser.parse_pba(right_path)
            result = diffmod.diff_pba(left, right)

        self.assertEqual(left["pba_name"], "FixturePba")
        self.assertEqual(left["components"][0]["instance_name"], "Main")
        self.assertEqual(left["components"][0]["children"][0]["widget_name"], "Button")
        self.assertEqual(result["summary"]["changed_children"], 1)
        self.assertEqual(result["summary"]["added_parameter_mappings"], 1)
        self.assertEqual(result["summary"]["removed_parameter_mappings"], 1)
        self.assertEqual(result["summary"]["added_overrides"], 1)
        self.assertEqual(result["summary"]["removed_overrides"], 1)


    def test_reports_component_instance_order_changes(self):
        left = sample()
        right = sample()
        left["components"].append({"instance_name": "Footer", "children": []})
        right["components"].append({"instance_name": "Footer", "children": []})
        right["components"].reverse()

        result = diffmod.diff_pba(left, right)

        self.assertTrue(result["ordering"]["component_instances"]["changed"])
        self.assertEqual(result["summary"]["component_order_changed"], True)
        self.assertEqual(result["ordering"]["component_instances"]["before"],
                         ["Main#0", "Footer#0"])
        self.assertEqual(result["ordering"]["component_instances"]["after"],
                         ["Footer#0", "Main#0"])

    def test_reports_child_widget_order_changes(self):
        left = sample(children=[
            {"widget_name": "First", "parameter_mappings": [], "authored_overrides": []},
            {"widget_name": "Second", "parameter_mappings": [], "authored_overrides": []},
        ])
        right = sample(children=list(reversed(left["components"][0]["children"])))

        result = diffmod.diff_pba(left, right)

        self.assertEqual(result["summary"]["child_order_changes"], 1)
        self.assertEqual(result["ordering"]["child_widgets"][0]["before"],
                         ["First#0", "Second#0"])
        self.assertEqual(result["ordering"]["child_widgets"][0]["after"],
                         ["Second#0", "First#0"])

    def test_identical_structures_have_empty_delta(self):
        result = diffmod.diff_pba(sample(), sample())
        self.assertEqual(result["summary"]["modified_components"], 0)
        self.assertEqual(result["summary"]["added_components"], 0)

    def test_detects_added_removed_components(self):
        left = sample()
        right = sample()
        right["components"].append({"instance_name": "Footer", "children": []})
        result = diffmod.diff_pba(left, right)
        self.assertEqual(result["summary"]["added_components"], 1)
        self.assertEqual(result["component_instances"]["added"][0]["identity"], "Footer#0")

    def test_detects_widget_child_addition(self):
        left = sample()
        right = sample(children=[
            {"widget_name": "Button", "parameter_mappings": [], "authored_overrides": []},
            {"widget_name": "Icon", "parameter_mappings": [], "authored_overrides": []},
        ])
        result = diffmod.diff_pba(left, right)
        self.assertEqual(result["summary"]["added_children"], 1)
        self.assertEqual(result["component_instances"]["modified"][0]["added_children"][0]["identity"], "Icon#0")

    def test_detects_parameter_mapping_and_override_changes(self):
        left = sample()
        right = sample()
        right["components"][0]["children"][0]["parameter_mappings"] = [
            {"child_parameter": "Text", "instance_parameter": "Caption"}
        ]
        right["components"][0]["children"][0]["authored_overrides"] = [
            {"name": "Enabled", "strings": ["false"]}
        ]
        result = diffmod.diff_pba(left, right)
        self.assertEqual(result["summary"]["added_parameter_mappings"], 1)
        self.assertEqual(result["summary"]["removed_parameter_mappings"], 1)
        self.assertEqual(result["summary"]["added_overrides"], 1)
        self.assertEqual(result["summary"]["removed_overrides"], 1)

    def test_duplicate_widget_names_are_not_collapsed(self):
        left = sample(children=[
            {"widget_name": "Item", "parameter_mappings": [], "authored_overrides": []},
            {"widget_name": "Item", "parameter_mappings": [], "authored_overrides": []},
        ])
        right = sample(children=[
            {"widget_name": "Item", "parameter_mappings": [], "authored_overrides": []},
        ])
        result = diffmod.diff_pba(left, right)
        self.assertEqual(result["summary"]["removed_children"], 1)
        self.assertEqual(result["component_instances"]["modified"][0]["removed_children"][0]["identity"], "Item#1")

    def test_root_input_multiset_changes(self):
        left = sample()
        right = sample()
        right["root_inputs"] = [["Theme", "Mode"]]
        result = diffmod.diff_pba(left, right)
        self.assertEqual(result["root_inputs"]["added"], [["Theme", "Mode"]])


if __name__ == "__main__":
    unittest.main()
