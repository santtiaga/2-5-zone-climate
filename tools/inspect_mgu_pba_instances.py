#!/usr/bin/env python3
"""Inspect widget instances and authored parameter values in a BMW MGU22 PBA.

This is a structural protobuf-wire reader for the observed PBA subset, not a
complete reconstruction of BMW's private PBA schema. Unknown fields are kept
as raw hex. FIDs are decoded only for observed fixed64 wrapper fields 68/69.
"""
from __future__ import annotations
import argparse, json, struct
from pathlib import Path
from typing import Any


def varint(data: bytes, pos: int) -> tuple[int, int]:
    value = shift = 0
    while True:
        if pos >= len(data) or shift > 70:
            raise ValueError("Invalid protobuf varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7f) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def _read_group(data: bytes, pos: int, group_number: int) -> tuple[bytes, int]:
    """Read a protobuf group and return its inner wire bytes and end position."""
    start = pos
    while pos < len(data):
        tag_start = pos
        tag, pos = varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if wire == 4:
            if number != group_number:
                raise ValueError("Mismatched protobuf end-group")
            return data[start:tag_start], pos
        if wire == 0:
            _, pos = varint(data, pos)
        elif wire == 1:
            pos += 8
        elif wire == 2:
            size, pos = varint(data, pos)
            pos += size
        elif wire == 3:
            _, pos = _read_group(data, pos, number)
        elif wire == 5:
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire}")
        if pos > len(data):
            raise ValueError("Truncated protobuf group")
    raise ValueError("Unterminated protobuf group")


def fields(data: bytes):
    """Yield protobuf fields; expose legacy groups as nested wire-2 payloads."""
    pos = 0
    while pos < len(data):
        start = pos
        tag, pos = varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if not number:
            raise ValueError(f"Invalid protobuf field tag at {start}")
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
                raise ValueError("Truncated length-delimited field")
            pos += size
        elif wire == 3:
            value, pos = _read_group(data, pos, number)
            wire = 2
        elif wire == 5:
            value = data[pos:pos + 4]
            if len(value) != 4:
                raise ValueError("Truncated fixed32")
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire}")
        yield number, wire, value, start, pos


def text(data: bytes) -> str | None:
    try:
        value = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if value and all(ch.isprintable() or ch in "\r\n\t" for ch in value):
        return value
    return None


def wrapped_string(data: bytes) -> str | None:
    try:
        for number, wire, value, *_ in fields(data):
            if number == 2 and wire == 2:
                candidate = text(value)
                if candidate is not None:
                    return candidate
    except ValueError:
        pass
    return None


def collect_strings(data: bytes, depth: int = 0) -> list[str]:
    if depth > 12:
        return []
    out = []
    try:
        for _, wire, value, *_ in fields(data):
            if wire == 2:
                candidate = text(value)
                if candidate is not None:
                    out.append(candidate)
                else:
                    out.extend(collect_strings(value, depth + 1))
    except ValueError:
        pass
    return out


def collect_scalars(data: bytes, depth: int = 0) -> list[dict[str, Any]]:
    if depth > 12:
        return []
    out = []
    try:
        for number, wire, value, *_ in fields(data):
            if wire == 0:
                out.append({"field": number, "wire": 0, "value": value})
            elif wire == 5:
                out.append({"field": number, "wire": 5,
                            "float32": struct.unpack("<f", value)[0],
                            "raw_hex": value.hex()})
            elif wire == 1:
                out.append({"field": number, "wire": 1,
                            "uint64_le": int.from_bytes(value, "little"),
                            "raw_hex": value.hex()})
            elif wire == 2:
                out.extend(collect_scalars(value, depth + 1))
    except ValueError:
        pass
    return out


def collect_fids(
    data: bytes, depth: int = 0, field_path: tuple[int, ...] = ()
) -> list[dict[str, Any]]:
    """Collect observed fixed64 fields 68/69 without assuming their full semantics."""
    if depth > 12:
        return []
    out = []
    try:
        for number, wire, value, *_ in fields(data):
            current_path = field_path + (number,)
            if number in (68, 69) and wire == 1:
                raw = int.from_bytes(value, "little")
                low32 = raw & 0xffffffff
                out.append({
                    "wrapper_field": number,
                    "field_path": list(current_path),
                    "raw_hex": value.hex(),
                    "uint64_le": raw,
                    "high32": (raw >> 32) & 0xffffffff,
                    "low32_candidate": f"0x{low32:08X}",
                    # Backward-compatible alias; this is an observed low-32 projection,
                    # not a proven global resource identifier.
                    "fid": f"0x{low32:08X}",
                    "interpretation": "observed_fixed64_wrapper_low32_candidate",
                })
            elif wire == 2:
                out.extend(collect_fids(value, depth + 1, current_path))
    except ValueError:
        pass
    return out


def parse_override(record: bytes) -> dict[str, Any] | None:
    name = value = None
    for number, wire, payload, *_ in fields(record):
        if number == 1 and wire == 2:
            name = wrapped_string(payload)
        elif number == 2 and wire == 2:
            value = payload
    if not name or value is None:
        return None
    result: dict[str, Any] = {"name": name, "raw_hex": value.hex()}
    fids = collect_fids(value, field_path=(2,))
    strings = collect_strings(value)
    scalars = collect_scalars(value)
    if fids:
        result["resource_fids"] = fids
    if strings:
        result["strings"] = strings
    if scalars:
        result["scalar_candidates"] = scalars
    return result


def parse_child(record: bytes) -> dict[str, Any]:
    out: dict[str, Any] = {"raw_field_lengths": {}}
    name = None
    mappings, overrides = [], []
    for number, wire, value, *_ in fields(record):
        if wire == 2:
            out["raw_field_lengths"][str(number)] = len(value)
        if number == 1 and wire == 2:
            name = wrapped_string(value)
        elif number == 10 and wire == 2:
            try:
                for map_number, map_wire, map_value, *_ in fields(value):
                    if map_number != 2 or map_wire != 2:
                        continue
                    left = right = None
                    for prop_number, prop_wire, prop_value, *_ in fields(map_value):
                        if prop_number == 1 and prop_wire == 2:
                            left = wrapped_string(prop_value)
                        elif prop_number == 2 and prop_wire == 2:
                            right = wrapped_string(prop_value)
                    if left or right:
                        mappings.append({
                            "child_parameter": left,
                            "instance_parameter": right,
                        })
            except ValueError:
                pass
        elif number == 11 and wire == 2:
            try:
                for group_number, group_wire, group_value, *_ in fields(value):
                    if group_number != 1 or group_wire != 2:
                        continue
                    for item_number, item_wire, item_value, *_ in fields(group_value):
                        if item_number == 3 and item_wire == 2:
                            parsed = parse_override(item_value)
                            if parsed:
                                overrides.append(parsed)
            except ValueError:
                pass
    if name:
        out["widget_name"] = name
    if mappings:
        out["parameter_mappings"] = mappings
    if overrides:
        out["authored_overrides"] = overrides
    return out


def parse_pba(path: Path) -> dict[str, Any]:
    """Parse every top-level PBA record; files may concatenate many field-1 records."""
    root_inputs: list[Any] = []
    components: list[dict[str, Any]] = []
    records: list[dict[str, Any]] = []
    for top_number, top_wire, outer, *_ in fields(path.read_bytes()):
        if top_number != 1 or top_wire != 2:
            continue
        pba_name = None
        record_inputs: list[Any] = []
        record_components: list[dict[str, Any]] = []
        for number, wire, value, *_ in fields(outer):
            if number == 1 and wire == 2 and pba_name is None:
                pba_name = wrapped_string(value)
            elif number == 7 and wire == 2:
                for input_number, input_wire, input_value, *_ in fields(value):
                    if input_number != 1 or input_wire != 2:
                        continue
                    names = []
                    for item_number, item_wire, item_value, *_ in fields(input_value):
                        if item_wire == 2:
                            candidate = wrapped_string(item_value)
                            if candidate:
                                names.append(candidate)
                    if names:
                        record_inputs.append(names)
            elif number == 9 and wire == 2:
                component_name = None
                children = []
                for item_number, item_wire, item_value, *_ in fields(value):
                    if item_number == 1 and item_wire == 2:
                        component_name = wrapped_string(item_value)
                    elif item_number == 6 and item_wire == 2:
                        children.append(parse_child(item_value))
                record_components.append({
                    "instance_name": component_name,
                    "children": children,
                })
        root_inputs.extend(record_inputs)
        components.extend(record_components)
        records.append({
            "pba_name": pba_name,
            "root_inputs": record_inputs,
            "components": record_components,
        })
    return {
        "source": path.name,
        "bytes": path.stat().st_size,
        "pba_name": records[0]["pba_name"] if records else None,
        "record_count": len(records),
        "records": records,
        "root_inputs": root_inputs,
        "components": components,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pba", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    data = parse_pba(args.pba)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    if args.summary or not args.json:
        print(f"PBA {data['pba_name']} ({data['bytes']} bytes)")
        print("Root inputs:", data["root_inputs"])
        for component in data["components"]:
            print(f"\n{component['instance_name']}")
            for child in component["children"]:
                print("  ", child.get("widget_name"))
                for item in child.get("parameter_mappings", []):
                    print("     map", item)
                for item in child.get("authored_overrides", []):
                    value = (item.get("strings") or item.get("resource_fids")
                             or item.get("scalar_candidates"))
                    print("     set", item["name"], value)


if __name__ == "__main__":
    main()
