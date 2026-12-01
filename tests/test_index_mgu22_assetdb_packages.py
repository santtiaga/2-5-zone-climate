#!/usr/bin/env python3
"""Synthetic tests for the ID8 assetDB package inventory."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
import zipfile

import importlib.util

TOOL = Path(__file__).resolve().parents[1] / "tools" / "index_mgu22_assetdb_packages.py"
SPEC = importlib.util.spec_from_file_location("index_mgu22_assetdb_packages", TOOL)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)
assetdb_relative = module.assetdb_relative
build_inventory = module.build_inventory
collect_directory = module.collect_directory
collect_zip = module.collect_zip


class AssetDbPackageInventoryTests(unittest.TestCase):
    def test_assetdb_relative_requires_id8_parent(self):
        self.assertEqual(
            assetdb_relative("root/id8/assetDB/icons/a/widget.pbw"),
            "icons/a/widget.pbw",
        )
        self.assertIsNone(assetdb_relative("root/id7/assetDB/icons/a/widget.pbw"))
        self.assertIsNone(assetdb_relative("root/other/file.pbw"))

    def test_directory_inventory_and_exact_sidecar_candidate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "assetDB"
            package = root / "icons" / "class_default" / "icon_SelfTimer"
            package.mkdir(parents=True)
            (package / "widget.pbw").write_bytes(b"pbw")
            (package / "bitmaps.res").write_bytes(b"res")
            (package / "bitmaps.res.ids").write_text(
                "0x" + "11" * 16 + " timer\n", encoding="utf-8"
            )
            result = build_inventory(collect_directory(root))
            self.assertEqual(result["record_count"], 3)
            self.assertEqual(result["package_count"], 1)
            item = result["packages"][0]
            self.assertEqual(item["family"], "icon_class_default")
            self.assertEqual(item["sidecar_pair_candidates"], [{
                "sidecar": "bitmaps.res.ids",
                "resource_file_candidates": ["bitmaps.res"],
                "status": "exact_same_directory_basename",
            }])
            self.assertEqual(len(item["files"][0]["sha256"]), 64)

    def test_zip_inventory_preserves_distinct_origins(self):
        with tempfile.TemporaryDirectory() as temp:
            archive_path = Path(temp) / "collected.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "source_0/ivi_fs/rootfs/id8/assetDB/icons/class_default/icon_A/widget.pbw",
                    b"one",
                )
                archive.writestr(
                    "source_1/ext_fs/rootfs/id8/assetDB/icons/class_default/icon_A/widget.pbw",
                    b"two",
                )
                archive.writestr(
                    "source_0/ivi_fs/rootfs/id7/assetDB/icons/class_default/icon_X/widget.pbw",
                    b"ignored",
                )
            records = collect_zip(archive_path)
            self.assertEqual(len(records), 2)
            result = build_inventory(records)
            self.assertEqual(result["package_count"], 2)
            self.assertEqual(
                {x["origin"] for x in result["packages"]}, {"source_0", "source_1"}
            )
            self.assertEqual(
                {x["files"][0]["sha256"] for x in result["packages"]}, {
                    __import__("hashlib").sha256(b"one").hexdigest(),
                    __import__("hashlib").sha256(b"two").hexdigest(),
                }
            )

    def test_unmatched_and_ambiguous_sidecars_are_not_claimed_as_pairs(self):
        records = [
            {"origin":"x.zip","package_dir":"icons/class_default/icon_A",
             "file_name":"orphan.res.ids","suffix":".res.ids","size":1,
             "sha256":"a","source_path":"a"},
            {"origin":"x.zip","package_dir":"icons/class_default/icon_B",
             "file_name":"dup.res.ids","suffix":".res.ids","size":1,
             "sha256":"b","source_path":"b"},
            {"origin":"x.zip","package_dir":"icons/class_default/icon_B",
             "file_name":"dup.res","suffix":".res","size":1,
             "sha256":"c","source_path":"c"},
            {"origin":"x.zip","package_dir":"icons/class_default/icon_B",
             "file_name":"dup.res","suffix":".res","size":1,
             "sha256":"d","source_path":"d"},
        ]
        packages = build_inventory(records)["packages"]
        statuses = sorted(pair["status"] for p in packages
                          for pair in p["sidecar_pair_candidates"])
        self.assertEqual(statuses, ["ambiguous", "unmatched"])

    def test_illustration_family_is_separate(self):
        records = [{
            "origin":"x.zip",
            "package_dir":"00_Baukasten/Illustrations/Static/CID_Example",
            "file_name":"widget.pbw","suffix":".pbw","size":1,
            "sha256":"a","source_path":"x",
        }]
        result = build_inventory(records)
        self.assertEqual(result["packages"][0]["family"], "baukasten_illustration")
        self.assertIn("not proof", result["notes"][1])


if __name__ == "__main__":
    unittest.main()
