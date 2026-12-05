#!/usr/bin/env python3
"""Build a machine-readable inventory of a directory of MGU22 PBW widgets.

This is deliberately schema-agnostic: it records root field counts and
classified printable tokens without assigning undocumented meanings to nested
protobuf fields.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from mgu22_pbw_inspect import DecodeError, collect_text, decode, parse_wire


def unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


def inspect(path: Path, root: Path) -> dict:
    raw = path.read_bytes()
    # PBW payloads are not uniformly wrapped in one field-1 envelope.
    # Some files contain repeated field-1 records, field-2 records, or both.
    # Decode the complete wire message and preserve its actual root fields.
    tree = decode(raw)
    tokens = unique(collect_text(tree))
    counts = Counter(str(item["field"]) for item in tree)
    return {
        "path": path.relative_to(root).as_posix(),
        "bytes": len(raw),
        "root_message_bytes": len(raw),
        "root_wire_format": "raw-protobuf-wire",
        "root_field_counts": dict(sorted(counts.items(), key=lambda pair: int(pair[0]))),
        "widget_types": [s for s in tokens if s.startswith("eWidgetType_")],
        "parameters": [s for s in tokens if s.startswith(("eParam_", "eProperty_", "eSignal_"))],
        "imports": [s for s in tokens if s.startswith("Import")],
        "composition_nodes": [s for s in tokens if s.startswith(("Entrypoint_", "Layout_", "Slot_"))],
        "asset_paths": [s for s in tokens if "deliveries/" in s],
        "animation_tokens": [s for s in tokens if re.search(r"anim|animation|duration|transition|focus", s, re.I)],
        "all_tokens": tokens,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="PBW file or directory")
    parser.add_argument("-o", "--output", type=Path, help="write JSON inventory")
    parser.add_argument("--summary", action="store_true", help="print a compact family/type summary")
    args = parser.parse_args()
    root = args.path if args.path.is_dir() else args.path.parent
    files = [args.path] if args.path.is_file() else sorted(args.path.rglob("*.pbw"))
    records, errors = [], []
    for path in files:
        try:
            records.append(inspect(path, root))
        except (OSError, DecodeError, ValueError) as exc:
            errors.append({"path": str(path), "error": str(exc)})
    result = {
        "format": "mgu22-pbw-inventory-v2",
        "root": str(root),
        "file_count": len(files),
        "decoded_count": len(records),
        "error_count": len(errors),
        "records": records,
        "errors": errors,
    }
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    if args.summary or not args.output:
        types = Counter(t for item in records for t in item["widget_types"])
        imports = Counter(t for item in records for t in item["imports"])
        print(f"PBW files: {len(files)}; decoded: {len(records)}; errors: {len(errors)}")
        print("Widget types:")
        for name, count in types.most_common():
            print(f"  {count:4d}  {name}")
        print(f"Unique imported modules: {len(imports)}")
        if errors:
            print("Decode errors:")
            for item in errors:
                print(f"  {item['path']}: {item['error']}", file=sys.stderr)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
