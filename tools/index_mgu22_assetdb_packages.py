#!/usr/bin/env python3
"""Build a normalized package inventory for BMW MGU22 ID8 assetDB files.

Accepts either an extracted filesystem root (containing id8/assetDB) or a ZIP
archive, including the output of collect_mgu22_global_hmi_from_archives.py.
The tool inventories files byte-for-byte and reports only conservative,
same-directory basename matches for .res/.res.ids sidecar candidates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile


def assetdb_relative(path: str) -> str | None:
    normalized = path.replace("\\", "/").lstrip("/")
    parts = PurePosixPath(normalized).parts
    lowered = [part.lower() for part in parts]
    for i in range(len(parts) - 1):
        if lowered[i] == "assetdb" and lowered[i - 1] == "id8":
            return PurePosixPath(*parts[i + 1:]).as_posix()
    return None


def classify_family(relative_dir: str) -> str:
    low = relative_dir.lower().strip("/")
    if low.startswith("icons/class_default/"):
        return "icon_class_default"
    if low.startswith("00_baukasten/illustrations/"):
        return "baukasten_illustration"
    if low.startswith("widget/") or low == "widget":
        return "widget"
    if low.startswith("fonts/") or low == "fonts":
        return "font"
    if low.startswith("effects/") or low == "effects":
        return "effects"
    if low.startswith("meshes/") or low == "meshes":
        return "meshes"
    return "other_or_unclassified"


def make_record(origin: str, original_path: str, relative: str, data: bytes) -> dict:
    p = PurePosixPath(relative)
    return {
        "origin": origin,
        "source_path": original_path,
        "assetdb_path": relative,
        "package_dir": p.parent.as_posix() if p.parent.as_posix() != "." else "",
        "file_name": p.name,
        "suffix": "".join(p.suffixes).lower(),
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def collect_directory(root: Path) -> list[dict]:
    records = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        try:
            relative = path.relative_to(root).as_posix()
        except ValueError:
            continue
        # The supplied directory may be the assetDB itself or a filesystem root.
        if root.name.lower() == "assetdb":
            asset_relative = relative
        else:
            asset_relative = assetdb_relative(path.as_posix())
        if asset_relative is None:
            continue
        records.append(make_record("directory", path.as_posix(), asset_relative,
                                   path.read_bytes()))
    return records


def collect_zip(path: Path) -> list[dict]:
    records = []
    with zipfile.ZipFile(path, "r") as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"ZIP CRC error at member {bad}")
        for info in archive.infolist():
            if info.is_dir():
                continue
            relative = assetdb_relative(info.filename)
            if relative is None:
                continue
            parts = PurePosixPath(info.filename).parts
            origin = (parts[0] if parts and parts[0].lower().startswith("source_")
                      else path.name)
            records.append(make_record(origin, info.filename, relative,
                                       archive.read(info.filename)))
    return records


def build_inventory(records: list[dict]) -> dict:
    packages: dict[tuple[str, str], list[dict]] = {}
    for record in records:
        key = (record["origin"], record["package_dir"])
        packages.setdefault(key, []).append(record)

    output = []
    for (origin, package_dir), files in sorted(packages.items()):
        files.sort(key=lambda x: (x["file_name"].lower(), x["source_path"]))
        by_name: dict[str, list[dict]] = {}
        for item in files:
            by_name.setdefault(item["file_name"].lower(), []).append(item)

        pairs = []
        for item in files:
            if not item["file_name"].lower().endswith(".res.ids"):
                continue
            resource_name = item["file_name"][:-4]
            candidates = by_name.get(resource_name.lower(), [])
            pairs.append({
                "sidecar": item["file_name"],
                "resource_file_candidates": [x["file_name"] for x in candidates],
                "status": ("exact_same_directory_basename"
                           if len(candidates) == 1 else
                           "ambiguous" if len(candidates) > 1 else "unmatched"),
            })

        relative_dir = package_dir
        output.append({
            "origin": origin,
            "package_dir": package_dir,
            "family": classify_family(relative_dir),
            "file_count": len(files),
            "total_bytes": sum(x["size"] for x in files),
            "suffix_counts": {
                suffix: sum(1 for x in files if x["suffix"] == suffix)
                for suffix in sorted({x["suffix"] for x in files})
            },
            "sidecar_pair_candidates": pairs,
            "files": files,
        })

    return {
        "schema": "mgu22-id8-assetdb-package-inventory-v1",
        "record_count": len(records),
        "package_count": len(output),
        "packages": output,
        "notes": [
            "A package is grouped by its containing directory and source origin.",
            "A .res.ids pairing is only a same-directory, exact-basename candidate; it is not proof of compatible RAMSES format or semantic identity.",
            "No PBW-to-resource, FID-to-bitmap, or cross-namespace join is inferred.",
            "The family label is path-based classification, not a decoded resource type."
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path,
                        help="Extracted root/assetDB directory or ZIP archive")
    parser.add_argument("--out", type=Path, default=Path("assetdb-package-inventory.json"))
    args = parser.parse_args()
    if args.source.is_dir():
        records = collect_directory(args.source)
    elif args.source.is_file() and zipfile.is_zipfile(args.source):
        records = collect_zip(args.source)
    else:
        parser.error("source must be an existing directory or ZIP archive")
    result = build_inventory(records)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"Indexed {result['record_count']} files in {result['package_count']} packages -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
