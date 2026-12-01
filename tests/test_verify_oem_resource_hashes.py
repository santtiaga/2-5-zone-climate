#!/usr/bin/env python3
"""Tests for the BMW MGU resource inventory hash verifier."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

TOOL=Path(__file__).resolve().parents[1]/"tools"/"verify_oem_resource_hashes.py"
SPEC=importlib.util.spec_from_file_location("verify_oem_resource_hashes",TOOL)
verifier=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)


class ResourceHashVerifierTests(unittest.TestCase):
    def make_fixture(self, root):
        data=b"BMW MGU resource"
        path=Path("id8/widgetasset/example/widget.pbw")
        full=root/path
        full.parent.mkdir(parents=True,exist_ok=True)
        full.write_bytes(data)
        import hashlib
        manifest={
            "source_swfk":"test",
            "files":[{"path":path.as_posix(),"size":len(data),
                      "sha256":hashlib.sha256(data).hexdigest()}]
        }
        manifest_path=root/"inventory.json"
        manifest_path.write_text(json.dumps(manifest),encoding="utf-8")
        return path,full,manifest_path,manifest

    def test_hash_and_size_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            _,_,manifest_path,_=self.make_fixture(root)
            result=verifier.verify(root,manifest_path)
            self.assertEqual(result["passed"],1)
            self.assertEqual(result["failed"],0)

    def test_hash_mismatch_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            _,asset,manifest_path,_=self.make_fixture(root)
            asset.write_bytes(b"modified")
            result=verifier.verify(root,manifest_path)
            self.assertEqual(result["failed"],1)
            self.assertIn("mismatch",result["results"][0]["status"])

    def test_missing_resource_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            _,asset,manifest_path,_=self.make_fixture(root)
            asset.unlink()
            result=verifier.verify(root,manifest_path)
            self.assertEqual(result["results"][0]["status"],"missing")


if __name__=="__main__":
    unittest.main()
