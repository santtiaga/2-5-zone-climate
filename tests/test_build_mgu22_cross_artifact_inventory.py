#!/usr/bin/env python3
"""Tests for the cautious MGU22 cross-artifact inventory builder."""
import importlib.util
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "build_mgu22_cross_artifact_inventory.py"
SPEC = importlib.util.spec_from_file_location("build_mgu22_cross_artifact_inventory", TOOL)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class CrossArtifactInventoryTests(unittest.TestCase):
    def pba(self, widget="LT_Button", fid="0x12345678"):
        return {
            "source": "screen.pba",
            "pba_name": "Screen",
            "components": [{
                "instance_name": "Main",
                "children": [{
                    "widget_name": widget,
                    "parameter_mappings": [{"child_parameter": "Text", "instance_parameter": "Title"}],
                    "authored_overrides": [{
                        "name": "Icon",
                        "resource_fids": [{
                            "fid": fid, "wrapper_field": 68, "raw_hex": "7856341200000000"
                        }],
                    }],
                }],
            }],
        }

    def pbw(self, source="LT_Button.pbw"):
        return {
            "source": source,
            "node_count": 1,
            "nodes": [{
                "index": 0, "output_name": "ButtonVisible", "node_type_id": 7,
                "port_type_ids": [2],
                "inputs": [{"kind": "reference", "source": "ThemeEnabled", "link_flags": [1]}],
            }],
        }

    def test_exact_name_match_is_candidate_not_confirmed_edge(self):
        result = mod.build_inventory([self.pba()], [self.pbw()])
        self.assertEqual(result["counts"]["candidate_pba_to_pbw_edges"], 1)
        edge = result["candidate_edges"][0]
        self.assertEqual(edge["confidence"], "candidate_only")
        self.assertIn("not proof", edge["caveat"])

    def test_name_normalization_is_case_and_punctuation_insensitive(self):
        result = mod.build_inventory([self.pba("lt-button")], [self.pbw("LT_Button.pbw")])
        self.assertEqual(result["counts"]["candidate_pba_to_pbw_edges"], 1)

    def test_no_substring_match(self):
        result = mod.build_inventory([self.pba("Button")], [self.pbw("BigButton.pbw")])
        self.assertEqual(result["counts"]["candidate_pba_to_pbw_edges"], 0)
        self.assertEqual(result["unmatched_or_ambiguous_widgets"][0]["status"], "no_pbw_name_match")

    def test_duplicate_pbw_stems_are_ambiguous(self):
        result = mod.build_inventory([self.pba()], [self.pbw("LT_Button.pbw"), self.pbw("lt-button.pbw")])
        self.assertEqual(result["counts"]["candidate_pba_to_pbw_edges"], 0)
        self.assertEqual(result["unmatched_or_ambiguous_widgets"][0]["status"], "ambiguous_pbw_name_match")

    def test_fid_kept_in_own_namespace_without_ramses_join(self):
        result = mod.build_inventory([self.pba()], [self.pbw()], [{
            "version": "[RamsesVersion:27.0.140]",
            "resource_type": 57,
            "source": "icons.res",
            "bitmaps": [{
                "name": "icon_button", "sidecar_id": "00112233445566778899aabbccddeeff",
                "toc_hash": "ffeeddccbbaa99887766554433221100",
                "data_hash": "11223344556677889900aabbccddeeff",
                "toc_index": 0, "data_index": 3, "width": 24, "height": 24,
            }],
        }])
        self.assertEqual(result["pba_fid_references"][0]["fid_low32_candidate"], "0x12345678")
        self.assertEqual(result["pba_fid_references"][0]["namespace"], "pba_observed_fixed64_reference")
        self.assertEqual(result["ramses_bitmaps"][0]["namespace"], "ramses_bitmap_128bit_identity")
        self.assertEqual(result["counts"]["ramses_bitmap_resources"], 1)
        self.assertEqual(result["candidate_edges"][0]["kind"], "exact_normalized_name_candidate")

    def test_pbw_references_keep_logic_name_namespace(self):
        result = mod.build_inventory([], [self.pbw()])
        ref = result["pbw_graphs"][0]["references"][0]
        self.assertEqual(ref["source_node_name"], "ThemeEnabled")
        self.assertEqual(ref["namespace"], "pbw_logic_output_name")

    def test_empty_inputs_produce_empty_inventory(self):
        result = mod.build_inventory([], [])
        self.assertEqual(result["counts"]["pba_widget_instances"], 0)
        self.assertEqual(result["candidate_edges"], [])


if __name__ == "__main__":
    unittest.main()
