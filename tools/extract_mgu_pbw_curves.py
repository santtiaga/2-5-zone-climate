#!/usr/bin/env python3
"""Extract source curve records from a BMW MGU22 PBW without a private schema.

Usage:
  python3 tools/extract_mgu_pbw_curves.py widget.pbw --json curves.json

The parser preserves tangent-type IDs and raw point/handle values. It does not
assign interpolation semantics to tangent type 1 or 2.
"""
from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path
from typing import Any, Iterator


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = shift = 0
    while True:
        if pos >= len(data) or shift > 70:
            raise ValueError(f"Invalid protobuf varint at offset {pos}")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def iter_fields(data: bytes) -> Iterator[tuple[int, int, Any, int, int]]:
    pos = 0
    while pos < len(data):
        start = pos
        tag, pos = read_varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if number == 0:
            raise ValueError(f"Invalid field number at offset {start}")
        if wire == 0:
            value, pos = read_varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            if len(value) != 8:
                raise ValueError(f"Truncated fixed64 at offset {start}")
            pos += 8
        elif wire == 2:
            size, pos = read_varint(data, pos)
            value = data[pos:pos + size]
            if len(value) != size:
                raise ValueError(f"Truncated length-delimited field at offset {start}")
            pos += size
        elif wire == 5:
            value = data[pos:pos + 4]
            if len(value) != 4:
                raise ValueError(f"Truncated fixed32 at offset {start}")
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire} at offset {start}")
        yield number, wire, value, start, pos


def first_field(data: bytes, number: int, wire: int = 2):
    return next((value for n, w, value, _, _ in iter_fields(data)
                 if n == number and w == wire), None)


def text_field(data: bytes, number: int) -> str | None:
    value = first_field(data, number, 2)
    if value is None:
        return None
    try:
        return value.decode("utf-8")
    except UnicodeDecodeError:
        return None


def float_field(data: bytes, number: int) -> float | None:
    value = first_field(data, number, 5)
    return struct.unpack("<f", value)[0] if value is not None else None


def collect_strings(data: bytes, depth: int = 0) -> list[str]:
    if depth > 16:
        return []
    found: list[str] = []
    try:
        current = list(iter_fields(data))
    except ValueError:
        return found
    for _, wire, value, _, _ in current:
        if wire != 2:
            continue
        try:
            candidate = value.decode("ascii")
        except UnicodeDecodeError:
            candidate = ""
        if candidate and all(32 <= ord(ch) < 127 for ch in candidate):
            found.append(candidate)
        else:
            found.extend(collect_strings(value, depth + 1))
    return found


def parse_name(wrapper: bytes) -> str | None:
    return text_field(wrapper, 2)


def parse_input_source(wrapper: bytes) -> str | None:
    # Direct parameter inputs and node-output references use different nesting.
    candidates = list(dict.fromkeys(collect_strings(wrapper)))
    if len(candidates) > 1:
        raise ValueError(f"Ambiguous curve input reference: {candidates}")
    return candidates[0] if candidates else None


def parse_point(wrapper: bytes) -> list[float]:
    # Point message: field 1 embeds float32 field 3 (output); field 2 is input.
    value_payload = first_field(wrapper, 1, 2)
    output = float_field(value_payload, 3) if value_payload is not None else None
    input_value = float_field(wrapper, 2)
    if output is None or input_value is None:
        raise ValueError("Malformed point: expected output and input float32")
    if not math.isfinite(output) or not math.isfinite(input_value):
        raise ValueError("Non-finite point value")
    return [output, input_value]


def parse_tangent(wrapper: bytes) -> tuple[int, list[float] | None]:
    tangent_type = first_field(wrapper, 1, 0)
    if tangent_type is None:
        raise ValueError("Tangent is missing type ID")
    vector_wrapper = first_field(wrapper, 2, 2)
    if vector_wrapper is None:
        return tangent_type, None
    first_component = first_field(vector_wrapper, 1, 2)
    delta_output = float_field(first_component, 3) if first_component is not None else None
    delta_input = float_field(vector_wrapper, 2)
    if delta_output is None or delta_input is None:
        raise ValueError("Malformed tangent vector")
    if not math.isfinite(delta_output) or not math.isfinite(delta_input):
        raise ValueError("Non-finite tangent component")
    return tangent_type, [delta_output, delta_input]


def parse_key(data: bytes) -> dict[str, Any]:
    point = None
    incoming = outgoing = None
    for number, wire, value, _, _ in iter_fields(data):
        if number == 1 and wire == 2:
            point = parse_point(value)
        elif number == 2 and wire == 2:
            incoming = parse_tangent(value)
        elif number == 3 and wire == 2:
            outgoing = parse_tangent(value)
    if point is None or incoming is None or outgoing is None:
        raise ValueError("Curve key must contain a point and both tangent records")
    return {
        "point": point,
        "in_tangent_type": incoming[0],
        "in_handle": incoming[1],
        "out_tangent_type": outgoing[0],
        "out_handle": outgoing[1],
    }


def parse_curve(record: bytes) -> tuple[str, dict[str, Any]]:
    name = input_source = payload = None
    for number, wire, value, _, _ in iter_fields(record):
        if number == 1 and wire == 2:
            name = parse_name(value)
        elif number == 2 and wire == 2:
            input_source = parse_input_source(value)
        elif number == 3 and wire == 2:
            payload = value
    if not name or not payload:
        raise ValueError("Curve record is missing name or payload")
    curve_fields = list(iter_fields(payload))
    payload_type = next((v for n, w, v, _, _ in curve_fields
                         if n == 1 and w == 0), None)
    keys = [parse_key(v) for n, w, v, _, _ in curve_fields
            if n == 2 and w == 2]
    if not keys:
        raise ValueError(f"Curve {name} has no keys")
    tangent_types = {k["in_tangent_type"] for k in keys} | {
        k["out_tangent_type"] for k in keys
    }
    if len(tangent_types) != 1:
        raise ValueError(f"Curve {name} mixes tangent type IDs: {sorted(tangent_types)}")
    tangent_type = next(iter(tangent_types))
    for key in keys:
        if tangent_type == 2 and (
            key["in_handle"] is None or key["out_handle"] is None
        ):
            raise ValueError(f"Curve {name} has type-2 tangent without vector")
        if tangent_type == 1 and (
            key["in_handle"] is not None or key["out_handle"] is not None
        ):
            raise ValueError(f"Curve {name} has type-1 tangent with vector")
    return name, {
        "input": input_source,
        "curve_payload_type": payload_type,
        "tangent_type_id": tangent_type,
        "keys": keys,
    }


def extract(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    containers = [v for n, w, v, _, _ in iter_fields(data)
                  if n == 1 and w == 2]
    curves: dict[str, Any] = {}
    for container in containers:
        for number, wire, value, _, _ in iter_fields(container):
            if number != 19 or wire != 2:
                continue
            name, item = parse_curve(value)
            if name in curves:
                raise ValueError(f"Duplicate curve name {name}")
            curves[name] = item
    tangent_counts: dict[str, int] = {}
    total_keys = 0
    for curve in curves.values():
        key = str(curve["tangent_type_id"])
        tangent_counts[key] = tangent_counts.get(key, 0) + 1
        total_keys += len(curve["keys"])
    return {
        "source": path.name,
        "coordinate_order": "[output_value, input_coordinate]",
        "curve_count": len(curves),
        "key_count": total_keys,
        "tangent_curve_counts": tangent_counts,
        "curves": curves,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbw", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    result = extract(args.pbw)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Extracted {result['curve_count']} curves / {result['key_count']} keys "
          f"from {args.pbw.name}")
    print(f"Tangent-type curve counts: {result['tangent_curve_counts']}")


if __name__ == "__main__":
    main()
