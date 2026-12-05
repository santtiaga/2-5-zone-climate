#!/usr/bin/env python3
"""Inspect the alternate top-level field-2 import-widget PBW structure.

The ordinary widget logic reader handles field-1 PBWs. Import PBWs observed in
MGU22 use a field-2 container and contain widget declarations (20), parameter
defaults (21), logic (22), render passes (24), and entrypoints (26). This reader
preserves unknown fields and decodes only protobuf wire structure; it does not
claim a complete BMW schema.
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
            raise ValueError("invalid protobuf varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7f) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def fields(data: bytes):
    pos = 0
    while pos < len(data):
        start = pos
        tag, pos = varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if number == 0:
            raise ValueError(f"invalid field tag at {start}")
        if wire == 0:
            value, pos = varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            if len(value) != 8:
                raise ValueError("truncated fixed64")
            pos += 8
        elif wire == 2:
            size, pos = varint(data, pos)
            value = data[pos:pos + size]
            if len(value) != size:
                raise ValueError("truncated length-delimited field")
            pos += size
        elif wire == 5:
            value = data[pos:pos + 4]
            if len(value) != 4:
                raise ValueError("truncated fixed32")
            pos += 4
        else:
            raise ValueError(f"unsupported wire type {wire} at {start}")
        yield number, wire, value


def printable(data: bytes):
    try:
        value = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if value and all(ch.isprintable() or ch in "\r\n\t" for ch in value):
        return value
    return None


def decode(data: bytes, depth=0):
    if depth > 12:
        return {"truncated": True, "raw_hex": data.hex()}
    out = []
    try:
        items = list(fields(data))
    except ValueError:
        return {"raw_hex": data.hex()}
    for number, wire, value in items:
        item = {"field": number, "wire": wire}
        if wire == 0:
            item["varint"] = value
        elif wire == 5:
            item["raw_hex"] = value.hex()
            item["float32_le"] = struct.unpack("<f", value)[0]
        elif wire == 1:
            item["raw_hex"] = value.hex()
            item["uint64_le"] = int.from_bytes(value, "little")
        elif wire == 2:
            text = printable(value)
            if text is not None:
                item["text"] = text
            else:
                item["message"] = decode(value, depth + 1)
                item["raw_hex"] = value.hex()
        out.append(item)
    return out


def wrapper_text(data: bytes):
    try:
        for number, wire, value in fields(data):
            if number == 2 and wire == 2:
                text = printable(value)
                if text is not None:
                    return text
    except ValueError:
        pass
    return None


def summarize(container: bytes):
    records = []
    for number, wire, payload in fields(container):
        if wire != 2:
            continue
        name = None
        if number == 1:
            name = wrapper_text(payload)
        records.append({
            "field": number,
            "name": name,
            "decoded": decode(payload),
            "raw_hex": payload.hex(),
        })
    return records


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pbw", type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    raw = args.pbw.read_bytes()
    top = list(fields(raw))
    containers = [value for number, wire, value in top
                  if number == 2 and wire == 2]
    if not containers:
        raise SystemExit("No top-level field-2 import container found")
    result = {
        "source": args.pbw.name,
        "bytes": len(raw),
        "top_level_fields": [
            {"field": n, "wire": w, "length": len(v)}
            for n, w, v in top
        ],
        "containers": [summarize(value) for value in containers],
        "schema_note": (
            "Wire-level decode only. Field numbers 20/21/22/24/26 are "
            "observed import-widget sections; values and references remain "
            "uninterpreted unless represented as printable strings/scalars."
        ),
    }
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(rendered, encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
