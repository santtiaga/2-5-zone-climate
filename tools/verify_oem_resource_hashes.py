#!/usr/bin/env python3
"""Verify extracted BMW MGU resource files against an inventory JSON."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def verify(root: Path, manifest_path: Path) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    results = []
    for item in manifest.get("files", []):
        path = root / item["path"]
        if not path.is_file():
            results.append({"path":item["path"],"status":"missing"})
            continue
        data = path.read_bytes()
        actual_size = len(data)
        actual_hash = hashlib.sha256(data).hexdigest()
        status = "ok"
        if actual_size != item["size"]:
            status = "size_mismatch"
        if actual_hash != item["sha256"]:
            status = "sha256_mismatch" if status == "ok" else "size_and_sha256_mismatch"
        results.append({
            "path":item["path"],"status":status,
            "expected_size":item["size"],"actual_size":actual_size,
            "expected_sha256":item["sha256"],"actual_sha256":actual_hash
        })
    return {
        "source_swfk":manifest.get("source_swfk"),
        "checked":len(results),
        "passed":sum(x["status"]=="ok" for x in results),
        "failed":sum(x["status"]!="ok" for x in results),
        "results":results
    }


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,help="Extracted SWFK rootfs directory")
    parser.add_argument("--manifest",type=Path,
        default=Path("research/oem_buttonbarslider_inventory.json"))
    args=parser.parse_args()
    result=verify(args.root,args.manifest)
    print(json.dumps(result,indent=2))
    return 1 if result["failed"] else 0


if __name__=="__main__":
    raise SystemExit(main())
