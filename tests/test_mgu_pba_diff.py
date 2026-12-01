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


class PbaDiffTests(unittest.TestCase):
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
