#!/usr/bin/env python3
"""Join ID8 PBR 128-bit resource keys to RAMSES .res.ids sidecars.

The PBR's resource-key pair is stored as two uint64 varints. It is reassembled
as the same 128-bit identifier printed by the RAMSES .res.ids sidecar. This
script intentionally does not interpret 32-bit HMI PBA FIDs.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


IDS_LINE = re.compile(r"^0x([0-9a-fA-F]{32})\s+(.+?)\s*$")


def load_ids(path: Path) -> dict[str, str]:
    mapping = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = IDS_LINE.match(line)
        if match:
            mapping["0x" + match.group(1).lower()] = match.group(2)
    return mapping


def package_directory(bundle_path: str, asset_root: Path) -> Path | None:
    marker = "bmw/id8/"
    if not bundle_path.startswith(marker):
        return None
    relative = bundle_path[len(marker):]
    return asset_root / relative.rsplit("/", 1)[0]


def join(pbr_index: dict[str, Any], asset_root: Path) -> dict[str, Any]:
    rows = []
    sidecar_cache: dict[Path, dict[str, str]] = {}
    for bundle in pbr_index.get("entries", []):
        bundle_path = bundle.get("path", "")
        package_dir = package_directory(bundle_path, asset_root)
        for resource in bundle.get("resources", []):
            resource_hash = resource.get("resource_hash_128")
            if not resource_hash:
                continue
            ids_match = None
            sidecar_match = None
            if package_dir and package_dir.is_dir():
                for sidecar in (package_dir / "wbitmaps.res.ids",
                                package_dir / "bitmaps.res.ids"):
                    if not sidecar.is_file():
                        continue
                    if sidecar not in sidecar_cache:
                        sidecar_cache[sidecar] = load_ids(sidecar)
                    ids_match = sidecar_cache[sidecar].get(resource_hash.lower())
                    if ids_match is not None:
                        sidecar_match = sidecar
                        break
            rows.append({
                "bundle_path": bundle_path,
                "bundle_name": bundle.get("name"),
                "resource_path": resource.get("path"),
                "resource_hash_128": resource_hash.lower(),
                "ids_sidecar": str(sidecar_match.relative_to(asset_root)) if sidecar_match else None,
                "ids_name": ids_match,
                "status": "matched" if ids_match is not None else "unmatched",
            })
    matched = sum(row["status"] == "matched" for row in rows)
    return {
        "schema": "mgu22-pbr-to-ramses-ids-join-v1",
        "pbr_source": pbr_index.get("source"),
        "resource_count": len(rows),
        "matched_count": matched,
        "unmatched_count": len(rows) - matched,
        "rows": rows,
        "notes": [
            "A match is an exact 128-bit equality between the PBR resource key and a .res.ids key.",
            "The ids_name is the RAMSES TOC name for that hash, not a decoded PBA FID.",
            "No guessed FID-to-icon assignment is made.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbr_index", type=Path)
    parser.add_argument("--asset-root", type=Path, required=True,
                        help="Directory containing the exported id8/assetDB and id8/widgetasset trees")
    parser.add_argument("--out", type=Path, default=Path("pbr-ramses-join.json"))
    args = parser.parse_args()
    result = join(json.loads(args.pbr_index.read_text(encoding="utf-8")), args.asset_root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Joined {result['matched_count']}/{result['resource_count']} PBR resources to .res.ids; wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
