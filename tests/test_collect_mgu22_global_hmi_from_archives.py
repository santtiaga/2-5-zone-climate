#!/usr/bin/env python3
"""Regression tests for the archive-based global MGU22 HMI collector."""
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

TOOL = Path(__file__).resolve().parents[1] / "tools" / "collect_mgu22_global_hmi_from_archives.py"
SPEC = importlib.util.spec_from_file_location("collect_mgu22_global_hmi_from_archives", TOOL)
collector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(collector)


class ClassificationTests(unittest.TestCase):
    def test_matches_hmi_tree_with_nested_image_prefix(self):
        path = "ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/menu.pbw"
        self.assertIn("complete shared /usr/share/hmi tree", collector.classify(path))

    def test_matches_id8_assetdb_case_insensitively(self):
        path = "ext_fs/rootfs/ID8/AssetDB/icons/class_default/widget.pbw"
        self.assertIn("complete ID8 assetDB", collector.classify(path))

    def test_keeps_global_service_elf_candidate(self):
        path = "ROOT_rootfs/usr/lib/libde.bmw.infotainment.uitheme.stub.someip.so"
        self.assertIn("global theme/color/context/font infrastructure",
                      collector.classify(path))

    def test_keeps_package_and_someip_deployment_metadata(self):
        self.assertIn("package/service metadata",
                      collector.classify("rootfs/var/lib/opkg/info/hmi.control"))
        self.assertIn("service/deployment metadata",
                      collector.classify("rootfs/etc/someip/services.json"))


class ArchiveCollectionTests(unittest.TestCase):
    def run_collector(self, archives, output):
        argv = ["collector", *map(str, archives), "--out", str(output)]
        with patch.object(sys, "argv", argv):
            collector.main()

    def test_collects_nested_paths_and_manifest_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "ivi_fs.zip"
            output = root / "global.zip"
            payloads = {
                "ivi_fs/rootfs/usr/share/hmi/common/menu.pbw": b"menu-widget",
                "ivi_fs/rootfs/usr/lib/libde.bmw.infotainment.uitheme.stub.so": b"elf-payload",
                "ivi_fs/rootfs/usr/share/other/unrelated.dat": b"ignore-me",
            }
            with zipfile.ZipFile(source, "w", zipfile.ZIP_DEFLATED) as zf:
                for name, data in payloads.items():
                    zf.writestr(name, data)

            self.run_collector([source], output)

            with zipfile.ZipFile(output, "r") as zf:
                names = zf.namelist()
                self.assertIn("source_0/" + next(iter(payloads)), names)
                self.assertIn("source_0/" + list(payloads)[1], names)
                self.assertNotIn("source_0/" + list(payloads)[2], names)
                manifest = json.loads(zf.read("manifest.json"))
                self.assertEqual(manifest["member_count"], 2)
                for item in manifest["members"]:
                    raw = zf.read(item["output_path"])
                    self.assertEqual(item["sha256"], hashlib.sha256(raw).hexdigest())
                    self.assertEqual(item["size"], len(raw))

    def test_same_member_path_in_two_archives_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first, second, output = root / "a.zip", root / "b.zip", root / "out.zip"
            member = "rootfs/usr/share/hmi/shared/widget.pbw"
            with zipfile.ZipFile(first, "w") as zf:
                zf.writestr(member, b"from-a")
            with zipfile.ZipFile(second, "w") as zf:
                zf.writestr(member, b"from-b")

            self.run_collector([first, second], output)

            with zipfile.ZipFile(output, "r") as zf:
                self.assertEqual(zf.read("source_0/" + member), b"from-a")
                self.assertEqual(zf.read("source_1/" + member), b"from-b")
                manifest = json.loads(zf.read("manifest.json"))
                self.assertEqual(manifest["member_count"], 2)

    def test_reports_corrupt_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bad, output = root / "bad.zip", root / "out.zip"
            bad.write_bytes(b"not-a-zip")
            argv = ["collector", str(bad), "--out", str(output)]
            with patch.object(sys, "argv", argv):
                with self.assertRaises(SystemExit):
                    collector.main()


if __name__ == "__main__":
    unittest.main()
