#!/usr/bin/env python3
"""Decode RAMSES 27.0.140 panel scene PBX mesh order, transforms and PBX uniforms.

Usage:
  python decode_panel_scene.py panel_basic/scene.pbx selectionbar/scene.pbx functionbar/scene.pbx

This is a focused protobuf-wire decoder for the panel PBX schema observed in
RAMSES 27.0.140. It preserves unknown fields by ignoring them, and fails on
invalid wire lengths rather than attempting to resynchronize corrupted data.
No RAMSES SDK or third-party Python package is required.
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path
from typing import Any, Iterator


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while True:
        if pos >= len(data) or shift >= 70:
            raise ValueError("invalid/truncated protobuf varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def parse_fields(data: bytes) -> Iterator[tuple[int, int, Any]]:
    pos = 0
    while pos < len(data):
        key, pos = read_varint(data, pos)
        field_no, wire = key >> 3, key & 7
        if field_no == 0:
            raise ValueError("protobuf field number zero")
        if wire == 0:
            value, pos = read_varint(data, pos)
        elif wire == 1:
            if pos + 8 > len(data):
                raise ValueError("truncated fixed64")
            value = data[pos:pos + 8]
            pos += 8
        elif wire == 2:
            size, pos = read_varint(data, pos)
            if pos + size > len(data):
                raise ValueError("truncated length-delimited field")
            value = data[pos:pos + size]
            pos += size
        elif wire == 5:
            if pos + 4 > len(data):
                raise ValueError("truncated fixed32")
            value = data[pos:pos + 4]
            pos += 4
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")
        yield field_no, wire, value


def first(fields: list[tuple[int, int, Any]], number: int, wire: int = 2):
    return next((v for f, w, v in fields if f == number and w == wire), None)


def text_value(data: bytes | None) -> str | None:
    if data is None:
        return None
    try:
        value = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if not value or not all(ch.isprintable() for ch in value):
        return None
    return value


def vec3(data: bytes | None) -> list[float]:
    if data is None:
        return [0.0, 0.0, 0.0]
    values = [
        struct.unpack("<f", value)[0]
        for _, wire, value in parse_fields(data)
        if wire == 5 and len(value) == 4
    ]
    if len(values) != 3:
        raise ValueError(f"expected vec3 float32 payload, got {len(values)} values")
    return values


def mat_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]


def compose_trs(scale: list[float], rotation_deg: list[float], translation: list[float]):
    """Column-vector convention: M = T * Rz * Ry * Rx * S (Euler XYZ)."""
    sx, sy, sz = scale
    x, y, z = [math.radians(v) for v in rotation_deg]
    cx, sxr = math.cos(x), math.sin(x)
    cy, syr = math.cos(y), math.sin(y)
    cz, szr = math.cos(z), math.sin(z)

    S = [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0], [0, 0, 0, 1]]
    Rx = [[1, 0, 0, 0], [0, cx, -sxr, 0], [0, sxr, cx, 0], [0, 0, 0, 1]]
    Ry = [[cy, 0, syr, 0], [0, 1, 0, 0], [-syr, 0, cy, 0], [0, 0, 0, 1]]
    Rz = [[cz, -szr, 0, 0], [szr, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    T = [[1, 0, 0, translation[0]], [0, 1, 0, translation[1]],
         [0, 0, 1, translation[2]], [0, 0, 0, 1]]
    return mat_mul(T, mat_mul(Rz, mat_mul(Ry, mat_mul(Rx, S))))


def get_transform(fields: list[tuple[int, int, Any]]):
    scale = vec3(first(fields, 4))
    rotation = vec3(first(fields, 5))
    translation = vec3(first(fields, 6))
    return scale, rotation, translation


def uniform_record(data: bytes) -> dict[str, Any] | None:
    fields = list(parse_fields(data))
    name_msg = first(fields, 1)
    if name_msg is None:
        return None
    name_fields = list(parse_fields(name_msg))
    name = text_value(first(name_fields, 2))
    value_msg = first(fields, 2)
    if not name or value_msg is None:
        return None

    value_fields = list(parse_fields(value_msg))
    scalar = next((struct.unpack("<f", v)[0] for f, w, v in value_fields
                   if f == 3 and w == 5 and len(v) == 4), None)
    if scalar is not None:
        value: Any = scalar
    else:
        vec_msg = first(value_fields, 6)
        if vec_msg is None:
            return {"name": name, "raw_value_hex": value_msg.hex()}
        components = [
            struct.unpack("<f", v)[0]
            for _, wire, v in parse_fields(vec_msg)
            if wire == 5 and len(v) == 4
        ]
        value = components if components else {"raw_hex": vec_msg.hex()}
    return {"name": name, "value": value}


def mesh_attachment(data: bytes, parent_world: list[list[float]], order: int, node_path: str):
    fields = list(parse_fields(data))
    mesh_msg = first(fields, 1)
    if mesh_msg is None:
        return None
    mesh_fields = list(parse_fields(mesh_msg))
    mesh_name = text_value(first(mesh_fields, 1))
    if not mesh_name:
        return None

    scale, rotation, translation = get_transform(mesh_fields)
    leaf_local = compose_trs(scale, rotation, translation)
    world = mat_mul(parent_world, leaf_local)
    material = text_value(first(fields, 3))
    uniforms = [
        item for f, w, raw in fields if f == 4 and w == 2
        if (item := uniform_record(raw)) is not None
    ]
    mesh_resource = text_value(first(fields, 7))
    return {
        "draw_order": order,
        "node_path": node_path,
        "mesh_name": mesh_name,
        "material": material,
        "mesh_resource": mesh_resource,
        "local_scale": scale,
        "local_rotation_euler_xyz_deg": rotation,
        "local_translation": translation,
        "world_matrix_row_major": world,
        "serialized_uniform_defaults": uniforms,
    }


def walk_node(data: bytes, parent_world: list[list[float]], parent_path: str, meshes: list):
    fields = list(parse_fields(data))
    name = text_value(first(fields, 1)) or "(unnamed)"
    path = f"{parent_path}/{name}"
    scale, rotation, translation = get_transform(fields)
    local = compose_trs(scale, rotation, translation)
    world = mat_mul(parent_world, local)

    # A mesh attachment belongs to this scene node and is visited before its
    # children, matching the documented parent-before-children traversal.
    for f, w, raw in fields:
        if f == 11 and w == 2:
            item = mesh_attachment(raw, world, len(meshes), path)
            if item:
                meshes.append(item)

    # Field 10 is the repeated ordered child-node list in the panel PBX build.
    for f, w, raw in fields:
        if f == 10 and w == 2:
            walk_node(raw, world, path, meshes)


def decode(path: Path):
    data = path.read_bytes()
    roots = [raw for f, w, raw in parse_fields(data) if f == 1 and w == 2]
    meshes: list[dict[str, Any]] = []
    identity = compose_trs([1, 1, 1], [0, 0, 0], [0, 0, 0])
    for root in roots:
        walk_node(root, identity, "", meshes)
    return {
        "source_file": str(path),
        "mesh_count": len(meshes),
        "transform_convention": "right-handed; Euler XYZ; M=T*Rz*Ry*Rx*S; parentWorld*childLocal",
        "draw_order_rule": "ordered depth-first scene graph; parent mesh before ordered children",
        "meshes": meshes,
    }


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    results = [decode(Path(arg)) for arg in sys.argv[1:]]
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
