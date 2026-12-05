#!/usr/bin/env python3
"""Extract serialized render-target metadata from RAMSES PBX scene resources.

The script intentionally preserves numeric PBX field IDs. It does not map
undocumented format/sampler enums to RGB/RGBA or filter names.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

import decode_panel_material_chain as chain


def decode_resource(raw: bytes) -> dict:
    fields = list(chain.fields(raw))
    name = chain.text(chain.first(fields, 1))
    result = {"name": name, "raw_fields": {}}
    for number, wire, value in fields:
        if wire == 0:
            decoded = value
        elif wire == 5:
            decoded = struct.unpack("<f", value)[0]
        elif wire == 2:
            decoded = chain.text(value)
            if decoded is None:
                decoded = value.hex()
        else:
            decoded = value.hex() if isinstance(value, bytes) else value
        result["raw_fields"].setdefault(str(number), []).append(decoded)
    # Convenience aliases retain the underlying PBX field numbers as evidence.
    for number in (3, 4, 5, 7, 8, 9, 12, 13, 15, 16, 18):
        values = result["raw_fields"].get(str(number))
        if values:
            result[f"field_{number}"] = values[0] if len(values) == 1 else values
    return result


def decode_scene(path: Path) -> dict:
    data = path.read_bytes()
    top = list(chain.fields(data))
    resource_table = chain.first(top, 3)
    resources = []
    if resource_table:
        for number, wire, raw in chain.fields(resource_table):
            if number == 3 and wire == 2:
                record = decode_resource(raw)
                if record["name"]:
                    resources.append(record)
    return {
        "path": str(path),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "resource_records": resources,
        "interpretation_note": (
            "field_4/field_5 are retained as serialized integer dimensions where present; "
            "field_15 is retained as a float size/scale candidate. Field_8 and field_16 "
            "are raw enum-like values only; no pixel-format mapping is asserted."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene_pbx", nargs="+", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = {
        "source_build": "RAMSES 27.0.140 / GitHash 30966",
        "method": "PBX top-level field 3 resource table → nested field 3 resource records; preserve raw numeric fields and decode field 15 as float32.",
        "scenes": [decode_scene(path) for path in args.scene_pbx],
    }
    encoded = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.write_text(encoded, encoding="utf-8")
    print(encoded, end="")


if __name__ == "__main__":
    main()
