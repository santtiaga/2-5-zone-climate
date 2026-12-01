#!/usr/bin/env python3
"""Inspect RAMSES .res.ids sidecars without assuming their IDs are PBA FIDs.

Observed record grammar: 0x + 32 hex digits + whitespace + resource name.
The output preserves printed bytes and the independently derived RAMSES TOC
hash (reverse each 8-byte half). This is an observed RAMSES-sidecar mapping,
not a cross-namespace PBA FID resolver.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path


def sidecar_to_toc_hash(text: str) -> str:
    raw = bytes.fromhex(text.removeprefix("0x").removeprefix("0X"))
    if len(raw) != 16:
        raise ValueError(f"Expected 128-bit ID: {text}")
    return (raw[:8][::-1] + raw[8:][::-1]).hex()


def inspect_ids(path: Path) -> dict:
    entries = []
    seen_ids: dict[str, int] = {}
    seen_hashes: dict[str, int] = {}
    names: dict[str, list[int]] = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"\s*(0[xX][0-9a-fA-F]{32})\s+(.+?)\s*", line)
        if not match:
            raise ValueError(f"{path}:{line_no}: malformed ID entry")
        printed = match.group(1)[2:].lower()
        name = match.group(2)
        if printed in seen_ids:
            raise ValueError(
                f"{path}:{line_no}: duplicate sidecar ID {printed} "
                f"(first at line {seen_ids[printed]})")
        toc_hash = sidecar_to_toc_hash(printed)
        if toc_hash in seen_hashes:
            raise ValueError(
                f"{path}:{line_no}: duplicate derived TOC hash {toc_hash} "
                f"(first at line {seen_hashes[toc_hash]})")
        seen_ids[printed] = line_no
        seen_hashes[toc_hash] = line_no
        names.setdefault(name, []).append(line_no)
        entries.append({
            "line": line_no,
            "sidecar_id": printed,
            "sidecar_bytes_hex": printed,
            "toc_hash": toc_hash,
            "resource_name": name,
        })
    duplicate_names = [
        {"resource_name": name, "lines": lines}
        for name, lines in sorted(names.items()) if len(lines) > 1
    ]
    return {
        "source": path.name,
        "record_count": len(entries),
        "unique_resource_name_count": len(names),
        "duplicate_resource_names": duplicate_names,
        "entries": entries,
        "identity_notes": [
            "sidecar_id is the 128-bit identifier printed in the .res.ids file",
            "toc_hash is derived by reversing each 8-byte half independently",
            "the transform is only used to join this sidecar to the matching RAMSES main TOC",
            "no PBA fixed64/FID relationship is inferred",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids_file", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = inspect_ids(args.ids_file)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
