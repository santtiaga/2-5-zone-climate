#!/usr/bin/env python3
"""Decode BMW MGU22 ID8 .pbr bundle/resource registries to JSON.

The registry is a protobuf stream of field-1 bundle records. Each record has a
field-1 metadata message (type, bundle path, logical name) and repeated field-2
resource messages (type, relative path, opaque resource-key fields).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while True:
        if pos >= len(data) or shift >= 70:
            raise ValueError("Malformed protobuf varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7


def parse_fields(data: bytes) -> list[tuple[int, int, Any]]:
    fields = []
    pos = 0
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if number == 0:
            raise ValueError("Invalid protobuf field number 0")
        if wire == 0:
            value, pos = read_varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            if len(value) != 8:
                raise ValueError("Truncated fixed64")
            pos += 8
        elif wire == 2:
            size, pos = read_varint(data, pos)
            value = data[pos:pos + size]
            if len(value) != size:
                raise ValueError("Truncated length-delimited field")
            pos += size
        elif wire == 5:
            value = data[pos:pos + 4]
            if len(value) != 4:
                raise ValueError("Truncated fixed32")
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire}")
        fields.append((number, wire, value))
    return fields


def decode_record(data: bytes) -> dict[str, Any] | None:
    fields = parse_fields(data)
    metadata = next((value for number, wire, value in fields
                     if number == 1 and wire == 2), None)
    if metadata is None:
        return None
    meta = {}
    for number, wire, value in parse_fields(metadata):
        if number == 1 and wire == 0:
            meta["type"] = value
        elif number == 2 and wire == 2:
            meta["path"] = value.decode("utf-8", "replace")
        elif number == 5 and wire == 2:
            meta["name"] = value.decode("utf-8", "replace")

    resources = []
    for number, wire, payload in fields:
        if number != 2 or wire != 2:
            continue
        resource = {}
        for rn, rw, rv in parse_fields(payload):
            if rn == 1 and rw == 0:
                resource["type"] = rv
            elif rn == 5 and rw == 2:
                resource["path"] = rv.decode("utf-8", "replace")
            elif rn == 6 and rw == 2:
                key_fields = parse_fields(rv)
                resource["opaque_key_fields"] = [
                    {"field": kn, "wire": kw,
                     "value": (kv if kw == 0 else kv.hex() if isinstance(kv, bytes) else kv)}
                    for kn, kw, kv in key_fields
                ]
                key_values = {kn: kv for kn, kw, kv in key_fields if kw == 0}
                if 1 in key_values and 2 in key_values:
                    # PBR stores the 128-bit RAMSES ID as two uint64 varints.
                    # Field 2 is the printed high half; field 1 is the low half.
                    resource["resource_hash_128"] = (
                        f"0x{key_values[2]:016x}{key_values[1]:016x}"
                    )
        resources.append(resource)
    return {**meta, "resources": resources}


def decode(path: Path, contains: list[str] | None = None) -> dict[str, Any]:
    entries = []
    for number, wire, payload in parse_fields(path.read_bytes()):
        if number != 1 or wire != 2:
            continue
        item = decode_record(payload)
        if item is None:
            continue
        haystack = " ".join([
            item.get("path", ""), item.get("name", ""),
            *(resource.get("path", "") for resource in item["resources"]),
        ])
        if not contains or any(term.casefold() in haystack.casefold() for term in contains):
            entries.append(item)
    return {
        "schema": "mgu22-id8-pbr-resource-index-v1",
        "source": path.name,
        "record_count": len(entries),
        "contains": contains,
        "entries": entries,
        "notes": [
            "The bundle path/name and relative resource paths are decoded from protobuf fields.",
            "opaque_key_fields are retained as opaque values; they are not interpreted as PBA FIDs.",
            "Relative resource paths are not rewritten or resolved against a guessed root.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=Path("pbr-index.json"))
    parser.add_argument("--contains", action="append", default=None,\n                        help="Include records matching any of these substrings; repeat to add terms")
    args = parser.parse_args()
    result = decode(args.source, args.contains)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Decoded {result['record_count']} matching PBR records to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
