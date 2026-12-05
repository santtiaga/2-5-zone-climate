#!/usr/bin/env python3
"""Structurally decode logic nodes in a BMW MGU22 ID8 widget.pbw.

This does not assume a complete private BMW protobuf schema. It extracts
top-level field-5 nodes, node-type IDs, input-port type IDs, source references,
scalar/string literals and nested inline nodes. Unknowns retain raw hex.

Usage:
  python3 tools/inspect_mgu_pbw_logic_graph.py widget.pbw --summary
  python3 tools/inspect_mgu_pbw_logic_graph.py widget.pbw --json graph.json
"""
from __future__ import annotations
import argparse
import json
import struct
from pathlib import Path


def varint(data: bytes, pos: int):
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


def fields(data: bytes):
    pos = 0
    while pos < len(data):
        start = pos
        tag, pos = varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if not number:
            raise ValueError(f"Invalid protobuf field tag at offset {start}")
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
        elif wire == 5:
            value = data[pos:pos + 4]
            if len(value) != 4:
                raise ValueError("Truncated fixed32")
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire} at {start}")
        yield number, wire, value, start, pos


def ascii_text(data: bytes):
    try:
        value = data.decode("ascii")
    except UnicodeDecodeError:
        return None
    if value and all(ch.isprintable() or ch in "\r\n\t" for ch in value):
        return value
    return None


def nested_string(data: bytes):
    try:
        for number, wire, value, _, _ in fields(data):
            if number == 2 and wire == 2:
                return ascii_text(value)
    except ValueError:
        pass
    return None


def scalar_candidates(data: bytes, depth=0):
    if depth > 8:
        return []
    out = []
    try:
        for number, wire, value, _, _ in fields(data):
            if wire == 5:
                out.append({"field": number, "fixed32_hex": value.hex(),
                            "float32": struct.unpack("<f", value)[0]})
            elif wire == 1:
                out.append({"field": number, "fixed64_hex": value.hex()})
            elif wire == 0:
                out.append({"field": number, "varint": value})
            elif wire == 2:
                out.extend(scalar_candidates(value, depth + 1))
    except ValueError:
        pass
    return out


def collect_strings(data: bytes, depth=0):
    if depth > 8:
        return []
    out = []
    try:
        for _, wire, value, _, _ in fields(data):
            if wire == 2:
                text = ascii_text(value)
                if text and len(text) > 1:
                    out.append(text)
                else:
                    out.extend(collect_strings(value, depth + 1))
    except ValueError:
        pass
    return out


def parse_logic_detail(data: bytes, depth=0):
    if depth > 12:
        return {"truncated": True, "raw_hex": data.hex()}
    parsed = list(fields(data))
    node_type = next((v for n, w, v, _, _ in parsed if n == 1 and w == 0), None)
    port_types = [v for n, w, v, _, _ in parsed if n == 2 and w == 0]
    inputs = []
    for number, wire, value, _, _ in parsed:
        if number != 3 or wire != 2:
            continue
        input_fields = list(fields(value))
        desc = {"raw_hex": value.hex()}
        source_name = None
        inline_node = None
        for n, w, v, _, _ in input_fields:
            if n == 1 and w == 2:
                source_name = nested_string(v)
            elif n == 2 and w == 2:
                try:
                    for sn, sw, sv, _, _ in fields(v):
                        if sn == 5 and sw == 2:
                            inline_node = parse_logic_detail(sv, depth + 1)
                except ValueError:
                    pass
        if source_name:
            desc.update({"kind": "reference", "source": source_name})
            flags = []
            for n, w, v, _, _ in input_fields:
                if n == 2 and w == 2:
                    try:
                        flags.extend(x for _, ww, x, _, _ in fields(v) if ww == 0)
                    except ValueError:
                        pass
            if flags:
                desc["link_flags"] = flags
        elif inline_node is not None:
            desc.update({"kind": "inline_node", "node": inline_node})
        else:
            scalars = scalar_candidates(value)
            strings = collect_strings(value)
            desc["kind"] = "constant_or_literal"
            if scalars:
                desc["scalar_fields"] = scalars
            if strings:
                desc["strings"] = strings
        inputs.append(desc)
    return {"node_type_id": node_type, "port_type_ids": port_types,
            "inputs": inputs, "raw_hex": data.hex()}


def parse_named_node(data: bytes, index: int):
    name = payload = None
    for number, wire, value, _, _ in fields(data):
        if number == 1 and wire == 2:
            name = nested_string(value)
        elif number == 2 and wire == 2:
            payload = value
    if payload is None:
        return None
    for number, wire, value, _, _ in fields(payload):
        if number != 2 or wire != 2:
            continue
        for inner_number, inner_wire, inner_value, _, _ in fields(value):
            if inner_number == 5 and inner_wire == 2:
                return {"index": index, "output_name": name,
                        **parse_logic_detail(inner_value)}
    return None


def parse_pbw(path: Path):
    raw = path.read_bytes()
    containers = [v for n, w, v, _, _ in fields(raw) if n == 1 and w == 2]
    if not containers:
        raise ValueError("Could not find PBW top-level field-1 container")
    nodes = []
    for container in containers:
        for index, (number, wire, value, _, _) in enumerate(fields(container)):
            if number == 5 and wire == 2:
                item = parse_named_node(value, index)
                if item:
                    nodes.append(item)
    return {"source": path.name, "bytes": len(raw), "node_count": len(nodes),
            "nodes": nodes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbw", type=Path)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    result = parse_pbw(args.pbw)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.summary or not args.json:
        for node in result["nodes"]:
            print(f"#{node['index']:03d} {node.get('output_name') or '(inline)'} "
                  f"type={node['node_type_id']} ports={node['port_type_ids']}")
            for i, inp in enumerate(node["inputs"]):
                if inp["kind"] == "reference":
                    label = f"ref:{inp['source']}"
                elif inp["kind"] == "inline_node":
                    sub = inp["node"]
                    label = f"inline:type{sub['node_type_id']} ports={sub['port_type_ids']}"
                else:
                    label = f"literal:{inp.get('strings') or inp.get('scalar_fields') or '?'}"
                print(f"    input[{i}] {label}")
        print(f"Decoded {result['node_count']} named logic nodes")


if __name__ == "__main__":
    main()
