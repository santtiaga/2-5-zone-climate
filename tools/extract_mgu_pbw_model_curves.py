#!/usr/bin/env python3
"""Extract generated-model output curves from observed PBW field-19 records.

The tool preserves raw key records, input references, output/input coordinate
pairs and incoming/outgoing control vectors. It intentionally does not evaluate
interpolation because the curve tangent semantics for this PBW build have not
been independently identified.
"""
from __future__ import annotations
import argparse
import json
import struct
from pathlib import Path


def varint(data, pos):
    value = shift = 0
    while True:
        if pos >= len(data) or shift > 70:
            raise ValueError("Invalid protobuf varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def fields(data):
    pos = 0
    while pos < len(data):
        start = pos
        tag, pos = varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if not number:
            raise ValueError(f"Invalid protobuf tag at {start}")
        if wire == 0:
            value, pos = varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            if len(value) != 8:
                raise ValueError("Truncated fixed64")
            pos += 8
        elif wire == 2:
            size, pos = varint(data, pos)
            value = data[pos:pos + size]
            if len(value) != size:
                raise ValueError("Truncated protobuf field")
            pos += size
        elif wire == 5:
            value = data[pos:pos + 4]
            if len(value) != 4:
                raise ValueError("Truncated fixed32")
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire}")
        yield number, wire, value, start, pos


def ascii_text(data):
    try:
        value = data.decode("ascii")
    except UnicodeDecodeError:
        return None
    if value and all(char.isprintable() or char in "\r\n\t" for char in value):
        return value
    return None


def nested_string(data):
    try:
        for number, wire, value, *_ in fields(data):
            if number == 2 and wire == 2:
                candidate = ascii_text(value)
                if candidate:
                    return candidate
                for _, inner_wire, inner_value, *_ in fields(value):
                    if inner_wire == 2:
                        candidate = ascii_text(inner_value)
                        if candidate:
                            return candidate
    except ValueError:
        pass
    return None


def deep_strings(data, depth=0):
    if depth > 12:
        return []
    out = []
    try:
        for _, wire, value, *_ in fields(data):
            if wire == 2:
                candidate = ascii_text(value)
                if candidate:
                    out.append(candidate)
                else:
                    out.extend(deep_strings(value, depth + 1))
    except ValueError:
        pass
    return out


def recursive_float32(data, depth=0):
    if depth > 12:
        return []
    out = []
    try:
        for _, wire, value, *_ in fields(data):
            if wire == 5:
                out.append(struct.unpack("<f", value)[0])
            elif wire == 2:
                out.extend(recursive_float32(value, depth + 1))
    except ValueError:
        pass
    return out


def key_vector(payload):
    values = recursive_float32(payload)
    if len(values) < 2:
        raise ValueError(f"Expected 2D key/tangent vector, found {values}")
    return [values[0], values[1]]


def parse_key(record):
    result = {"raw_hex": record.hex()}
    for number, wire, value, *_ in fields(record):
        if number == 1 and wire == 2:
            result["coordinate_output_input"] = key_vector(value)
        elif number in (2, 3) and wire == 2:
            values = recursive_float32(value)
            name = "incoming_control_vector" if number == 2 else "outgoing_control_vector"
            result[name] = values[:2]
    if "coordinate_output_input" not in result:
        raise ValueError("Keyframe has no coordinate vector")
    return result


def parse_pbw(path: Path):
    raw = path.read_bytes()
    container = next(
        (value for number, wire, value, *_ in fields(raw) if number == 1 and wire == 2),
        None,
    )
    if container is None:
        raise ValueError("No PBW field-1 container")
    curves = []
    for index, (number, wire, record, *_) in enumerate(fields(container)):
        if number != 19 or wire != 2:
            continue
        parts = list(fields(record))
        name_record = next((value for n, w, value, *_ in parts if n == 1 and w == 2), None)
        input_record = next((value for n, w, value, *_ in parts if n == 2 and w == 2), None)
        curve_record = next((value for n, w, value, *_ in parts if n == 3 and w == 2), None)
        if name_record is None or input_record is None or curve_record is None:
            continue
        name = nested_string(name_record) or (deep_strings(name_record) or [None])[0]
        inputs = deep_strings(input_record)
        curve_fields = list(fields(curve_record))
        curve_type = next((value for n, w, value, *_ in curve_fields if n == 1 and w == 0), None)
        keys = [
            parse_key(value)
            for n, w, value, *_ in curve_fields
            if n == 2 and w == 2
        ]
        curves.append({
            "record_index": index,
            "output_name": name,
            "input_references": inputs,
            "curve_node_type": curve_type,
            "key_count": len(keys),
            "keys": keys,
            "raw_hex": curve_record.hex(),
        })
    return {"source": path.name, "bytes": len(raw), "curve_count": len(curves), "curves": curves}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbw", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    result = parse_pbw(args.pbw)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for curve in result["curves"]:
        points = [key["coordinate_output_input"] for key in curve["keys"]]
        print(
            f"{curve['output_name']} <- {', '.join(curve['input_references'])}: "
            f"type={curve['curve_node_type']} keys={curve['key_count']} {points}"
        )


if __name__ == "__main__":
    main()
