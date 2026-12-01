#!/usr/bin/env python3
"""Decode BMW MGU22 ID8 constregistry.pbconst protobuf records to JSON.

The file is a protobuf wire stream with one top-level field-1 container and
repeated field-2 records. Each record stores its constant name in field 1 and
its typed value in field 2. Float values are nested fixed32 values; boolean
and integer values are varints.
"""
from __future__ import annotations

import argparse
import json
import struct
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


def decode_name(data: bytes) -> str:
    for number, wire, value in parse_fields(data):
        if number == 2 and wire == 2:
            return value.decode("utf-8")
    raise ValueError("Constant record has no name string")


def decode_value(data: bytes) -> tuple[Any, str]:
    fields = parse_fields(data)
    for number, wire, value in fields:
        if number == 1 and wire == 0:
            return (bool(value), "bool") if value in (0, 1) else (value, "int")
    for number, wire, value in fields:
        if number != 5 or wire != 2:
            continue
        for inner_number, inner_wire, inner_value in parse_fields(value):
            if inner_wire == 5 and len(inner_value) == 4:
                return struct.unpack("<f", inner_value)[0], "float"
            if inner_wire == 0:
                return inner_value, "int"
            if inner_wire == 2:
                try:
                    return inner_value.decode("utf-8"), "string"
                except UnicodeDecodeError:
                    return inner_value.hex(), "bytes"
    raise ValueError("Unknown constregistry value encoding")


def decode(path: Path, contains: str | None = None) -> dict[str, Any]:
    top = parse_fields(path.read_bytes())
    containers = [value for number, wire, value in top
                  if number == 1 and wire == 2]
    if len(containers) != 1:
        raise ValueError(f"Expected one field-1 container, found {len(containers)}")

    entries = []
    values: dict[str, Any] = {}
    types: dict[str, str] = {}
    for number, wire, message in parse_fields(containers[0]):
        if number != 2 or wire != 2:
            continue
        record = parse_fields(message)
        name_payload = next((value for field, wt, value in record
                             if field == 1 and wt == 2), None)
        value_payload = next((value for field, wt, value in record
                              if field == 2 and wt == 2), None)
        if name_payload is None or value_payload is None:
            raise ValueError("Malformed constant record")
        name = decode_name(name_payload)
        value, value_type = decode_value(value_payload)
        if name in values:
            raise ValueError(f"Duplicate constant name: {name}")
        values[name] = value
        types[name] = value_type
        if contains is None or contains.casefold() in name.casefold():
            entries.append({"name": name, "value": value, "type": value_type})

    return {
        "schema": "mgu22-id8-constregistry-v1",
        "source": path.name,
        "entry_count": len(values),
        "filtered_count": len(entries),
        "contains": contains,
        "entries": entries,
        "notes": [
            "Float values are decoded from nested little-endian protobuf fixed32 fields.",
            "Boolean and integer values are decoded from protobuf varints.",
            "Constant names and values are source data; this decoder does not infer UI meaning.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=Path("constregistry.json"))
    parser.add_argument("--contains", default=None,
                        help="Optionally retain only names containing this text")
    args = parser.parse_args()
    result = decode(args.source, args.contains)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Decoded {result['entry_count']} constants; wrote {result['filtered_count']} entries to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
