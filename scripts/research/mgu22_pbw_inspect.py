#!/usr/bin/env python3
"""Inspect BMW MGU22 PBW protobuf-wire messages without an assumed .proto schema.

The tool preserves field numbers/wire types and recursively decodes nested
length-delimited messages when their wire structure is valid. Printable UTF-8
payloads are retained as strings; fixed32 values are also shown as float32.
It is an inspection aid, not a complete semantic PBW schema.
"""
from __future__ import annotations
import argparse
import json
import struct
from pathlib import Path
from typing import Any


class DecodeError(ValueError):
    pass


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while pos < len(data) and shift <= 63:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7
    raise DecodeError("invalid or truncated varint")


def parse_wire(data: bytes) -> list[tuple[int, int, Any]]:
    pos = 0
    fields = []
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if number == 0:
            raise DecodeError("field number zero")
        if wire == 0:
            value, pos = read_varint(data, pos)
        elif wire == 1:
            if pos + 8 > len(data):
                raise DecodeError("truncated fixed64")
            value = data[pos:pos + 8]
            pos += 8
        elif wire == 2:
            size, pos = read_varint(data, pos)
            if size > len(data) - pos:
                raise DecodeError("length-delimited field exceeds message")
            value = data[pos:pos + size]
            pos += size
        elif wire == 5:
            if pos + 4 > len(data):
                raise DecodeError("truncated fixed32")
            value = data[pos:pos + 4]
            pos += 4
        else:
            raise DecodeError(f"unsupported wire type {wire}")
        fields.append((number, wire, value))
    return fields


def printable_utf8(value: bytes) -> str | None:
    try:
        text = value.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if all(ch.isprintable() or ch in "\r\n\t" for ch in text):
        return text
    return None


def decode(data: bytes, depth: int = 0, max_depth: int = 12) -> list[dict[str, Any]]:
    result = []
    for number, wire, value in parse_wire(data):
        item: dict[str, Any] = {"field": number, "wire": wire}
        if wire == 0:
            item["varint"] = value
        elif wire == 5:
            item["hex"] = value.hex()
            item["float32"] = struct.unpack("<f", value)[0]
        elif wire == 1:
            item["hex"] = value.hex()
        else:
            text = printable_utf8(value)
            if text is not None:
                item["text"] = text
            elif depth < max_depth:
                try:
                    item["message"] = decode(value, depth + 1, max_depth)
                except DecodeError:
                    item["hex"] = value.hex()
            else:
                item["hex"] = value.hex()
        result.append(item)
    return result


def unwrap_pbw(data: bytes) -> bytes:
    fields = parse_wire(data)
    if len(fields) == 1 and fields[0][0:2] == (1, 2):
        return fields[0][2]
    raise DecodeError("expected PBW outer wrapper: one length-delimited field 1")


def collect_text(node: Any) -> list[str]:
    found = []
    if isinstance(node, dict):
        if isinstance(node.get("text"), str):
            found.append(node["text"])
        for value in node.values():
            found.extend(collect_text(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(collect_text(value))
    return found


def inspect(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    inner = unwrap_pbw(raw)
    tree = decode(inner)
    return {
        "file": str(path),
        "bytes": len(raw),
        "root_message_bytes": len(inner),
        "top_level_field_counts": {
            str(n): sum(1 for item in tree if item["field"] == n)
            for n in sorted({item["field"] for item in tree})
        },
        "printable_tokens": collect_text(tree),
        "tree": tree,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="PBW file or directory")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--compact", action="store_true")
    args = parser.parse_args()
    files = [args.path] if args.path.is_file() else sorted(args.path.rglob("*.pbw"))
    results = []
    for path in files:
        try:
            results.append(inspect(path))
        except Exception as exc:
            results.append({"file": str(path), "error": str(exc)})
    output = json.dumps(results, ensure_ascii=False,
                        separators=(",", ":") if args.compact else None,
                        indent=None if args.compact else 2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n")
    else:
        print(output)


if __name__ == "__main__":
    main()
