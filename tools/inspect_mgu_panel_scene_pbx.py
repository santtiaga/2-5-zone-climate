#!/usr/bin/env python3
"""Conservative structural reader for OEM ID8 panel scene.pbx resources.

The parser only labels fields confirmed in the panel payloads. Unknown pipeline
state fields are intentionally preserved only by omission; they are not
interpreted as blend/depth/cull settings without the BMW schema.
"""
from __future__ import annotations
import argparse
import json
import struct
import math
from pathlib import Path


def read_varint(data: bytes, pos: int):
    value = shift = 0
    while True:
        if pos >= len(data):
            raise ValueError("truncated varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7
        if shift > 70:
            raise ValueError("oversized varint")


def fields(data: bytes):
    pos = 0
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if wire == 0:
            value, pos = read_varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            pos += 8
        elif wire == 2:
            size, pos = read_varint(data, pos)
            value = data[pos:pos + size]
            pos += size
        elif wire == 5:
            value = data[pos:pos + 4]
            pos += 4
        else:
            raise ValueError(f"unsupported wire type {wire} at {pos}")
        yield number, wire, value


def printable(data: bytes):
    try:
        value = data.decode("utf-8")
        if value and all(ch.isprintable() or ch in "\r\n\t" for ch in value):
            return value
    except UnicodeDecodeError:
        pass
    return None


def f32(data: bytes):
    return struct.unpack("<f", data)[0]


def vec3(data: bytes):
    values = {n: f32(v) for n, wire, v in fields(data) if wire == 5}
    return [values.get(1, 0.0), values.get(2, 0.0), values.get(3, 0.0)]


def parse_value(data: bytes):
    result = {"raw_hex": data.hex()}
    fixed = {}
    for number, wire, value in fields(data):
        if wire == 5:
            fixed[number] = f32(value)
        elif number == 6 and wire == 2:
            components = {n: f32(v) for n, w, v in fields(value) if w == 5}
            result["nested_vector"] = [components[k] for k in sorted(components)]
        elif number == 1 and wire == 2 and printable(value):
            result["string"] = printable(value)
        elif number == 2 and wire == 0:
            result["integer"] = value
    if fixed:
        if set(fixed) == {3}:
            result["scalar"] = fixed[3]
        else:
            result["vector"] = [fixed[k] for k in sorted(fixed)]
    return result


def parse_uniform(data: bytes):
    result = {}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["name"] = printable(value)
        elif number == 2 and wire == 2:
            result["value"] = parse_value(value)
        elif number == 3 and wire == 0:
            result["type_id"] = value
    return result


def parse_texture(data: bytes):
    result = {}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["sampler_name"] = printable(value)
        elif number == 2 and wire == 2:
            result["bitmap_name"] = printable(value)
        elif number == 3 and wire == 0:
            result["filter_a"] = value
        elif number == 4 and wire == 0:
            result["filter_b"] = value
        elif number == 6 and wire == 5:
            result["field6_float"] = f32(value)
        elif number == 7 and wire == 0:
            result["wrap_a"] = value
        elif number == 8 and wire == 0:
            result["wrap_b"] = value
        elif number == 9 and wire == 2:
            result["sampler_uniform"] = printable(value)
    return result


def parse_material(data: bytes):
    result = {"textures": [], "uniforms": []}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["scene_slot"] = printable(value)
        elif number == 2 and wire == 2:
            result["uniforms"].append({"raw_hex": value.hex()})
        elif number == 3 and wire == 2:
            result["effect"] = printable(value)
        elif number == 4 and wire == 2:
            result["textures"].append(parse_texture(value))
        elif number == 5 and wire == 0:
            result["scope"] = value
        elif number == 6 and wire == 2:
            result["render_mode_raw"] = value.hex()
    return result


def parse_effect(data: bytes):
    result = {}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["effect"] = printable(value)
        elif number == 2 and wire == 2:
            result["vertex_shader"] = printable(value)
        elif number == 3 and wire == 2:
            result["fragment_shader"] = printable(value)
    return result


def parse_render_target(data: bytes):
    result = {"buffer_refs": [], "auxiliary_refs": []}
    for number, wire, value in fields(data):
        if number == 1 and wire == 0:
            result["field1"] = value
        elif number == 3 and wire == 0:
            result["field3"] = value
        elif number == 4 and wire == 2:
            result["buffer_refs"].append(printable(value))
        elif number == 5 and wire == 0:
            result["field5"] = value
        elif number == 6 and wire == 2:
            result["auxiliary_refs"].append(printable(value))
        elif number == 7 and wire == 2:
            try:
                result["discard_framebuffer"] = {
                    str(field): item for field, item_wire, item in fields(value)
                    if item_wire == 0
                }
            except ValueError:
                result["discard_framebuffer_raw"] = value.hex()
        elif number in (8, 9, 10, 14) and wire == 0:
            result[f"field{number}"] = value
        elif number == 11 and wire == 5:
            result["field11_float"] = f32(value)
        elif number == 12 and wire == 2:
            result["target_name"] = printable(value)
    return result


def parse_bitmap(data: bytes):
    result = {}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["bitmap_name"] = printable(value)
        elif number == 5 and wire == 5:
            result["width_value"] = f32(value)
        elif number == 6 and wire == 5:
            result["height_value"] = f32(value)
        elif number == 3 and wire == 0:
            result["bitmap_type"] = value
        elif number == 7 and wire == 0:
            result["sample_count"] = value
        elif number == 8 and wire == 0:
            result["pixel_format"] = value
        elif number == 9 and wire == 0:
            result["format_or_flag"] = value
        elif number == 12 and wire == 0:
            result["dimension_selector_a"] = value
        elif number == 13 and wire == 0:
            result["dimension_selector_b"] = value
        elif number == 14 and wire == 0:
            result["dimension_selector_c"] = value
        elif number == 15 and wire == 5:
            result["scale"] = f32(value)
        elif number == 18 and wire == 0:
            result["access_mode"] = value
        elif number == 17 and wire == 2:
            result["resource_ids"] = {
                str(field): item for field, item_wire, item in fields(value)
                if item_wire == 0
            }
    return result


def parse_mesh_definition(data: bytes):
    result = {"attributes": []}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["mesh_ref"] = printable(value)
        elif number == 2 and wire == 2:
            result["resource_path"] = printable(value)
        elif number == 3 and wire == 2:
            attribute = {}
            for field, item_wire, item in fields(value):
                if field == 1 and item_wire == 2:
                    attribute["name"] = printable(item)
                elif field == 3 and item_wire == 0:
                    attribute["attribute_type"] = item
            result["attributes"].append(attribute)
    return result


def parse_mesh_binding(data: bytes):
    result = {"uniform_overrides": [], "attributes": []}
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["node_path_raw"] = value.hex()
        elif number == 2 and wire == 2:
            result["mesh_type"] = printable(value)
        elif number == 3 and wire == 2:
            result["scene_slot"] = printable(value)
        elif number == 4 and wire == 2:
            result["uniform_overrides"].append(parse_uniform(value))
        elif number == 5 and wire == 2:
            attribute = {}
            for field, item_wire, item in fields(value):
                if field == 1 and item_wire == 2:
                    attribute["name"] = printable(item)
                elif field == 2 and item_wire == 0:
                    attribute["attribute_type"] = item
            result["attributes"].append(attribute)
        elif number == 7 and wire == 2:
            result["mesh_ref"] = printable(value)
    return result


def parse_node(data: bytes, parent_path="", sibling_index=0):
    result = {"children": [], "sibling_index": sibling_index}
    child_payloads = []
    for number, wire, value in fields(data):
        if number == 1 and wire == 2:
            result["name"] = printable(value)
        elif number == 4 and wire == 2:
            result["scale"] = vec3(value)
        elif number == 5 and wire == 2:
            result["rotation"] = vec3(value)
        elif number == 6 and wire == 2:
            result["position"] = vec3(value)
        elif number == 10 and wire == 2:
            child_payloads.append(value)
        elif number == 11 and wire == 2:
            result["mesh_binding"] = parse_mesh_binding(value)
    result["path"] = f"{parent_path}/{result.get('name', '?')}" if parent_path else result.get("name", "?")
    for index, child in enumerate(child_payloads):
        result["children"].append(parse_node(child, result["path"], index))
    return result


def parse_scene(path: Path):
    raw = path.read_bytes()
    top = list(fields(raw))
    root_payload = next(value for number, wire, value in top if number == 1 and wire == 2)
    root = parse_node(root_payload)
    container = next((value for number, wire, value in top if number == 3 and wire == 2), b"")
    materials, effects, bitmaps, meshes, render_targets = [], [], [], [], []
    for kind, wire, payload in fields(container):
        if wire != 2:
            continue
        if kind == 1:
            materials.append(parse_material(payload))
        elif kind == 2:
            effects.append(parse_effect(payload))
        elif kind == 3:
            bitmaps.append(parse_bitmap(payload))
        elif kind == 4:
            meshes.append(parse_mesh_definition(payload))
        elif kind == 5:
            render_targets.append(parse_render_target(payload))
    material_by_slot = {item.get("scene_slot"): item for item in materials}
    mesh_by_ref = {item.get("mesh_ref"): item for item in meshes}
    draw_list = []

    def multiply(a, b):
        return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]

    def local_matrix(node):
        sx, sy, sz = node.get("scale", [1, 1, 1])
        rx, ry, rz = [math.radians(x) for x in node.get("rotation", [0, 0, 0])]
        tx, ty, tz = node.get("position", [0, 0, 0])
        cx, sxv = math.cos(rx), math.sin(rx)
        cy, syv = math.cos(ry), math.sin(ry)
        cz, szv = math.cos(rz), math.sin(rz)
        scale = [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0], [0, 0, 0, 1]]
        rxm = [[1, 0, 0, 0], [0, cx, -sxv, 0], [0, sxv, cx, 0], [0, 0, 0, 1]]
        rym = [[cy, 0, syv, 0], [0, 1, 0, 0], [-syv, 0, cy, 0], [0, 0, 0, 1]]
        rzm = [[cz, -szv, 0, 0], [szv, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
        trans = [[1, 0, 0, tx], [0, 1, 0, ty], [0, 0, 1, tz], [0, 0, 0, 1]]
        return multiply(trans, multiply(rzm, multiply(rym, multiply(rxm, scale))))

    def walk(node, parent_matrix):
        world_matrix = multiply(parent_matrix, local_matrix(node))
        binding = node.get("mesh_binding")
        if binding:
            slot = binding.get("scene_slot")
            mesh_ref = binding.get("mesh_ref")
            world_column_major = [world_matrix[r][col] for col in range(4) for r in range(4)]
            draw_list.append({
                "draw_order": len(draw_list),
                "node_path": node["path"],
                "local_transform": {
                    "scale": node.get("scale", [1, 1, 1]),
                    "rotation_degrees": node.get("rotation", [0, 0, 0]),
                    "position": node.get("position", [0, 0, 0]),
                },
                "world_matrix_column_major": world_column_major,
                "world_position": [world_matrix[0][3], world_matrix[1][3], world_matrix[2][3]],
                "scene_slot": slot,
                "effect": material_by_slot.get(slot, {}).get("effect"),
                "mesh_ref": mesh_ref,
                "mesh_resource": mesh_by_ref.get(mesh_ref),
                "textures": material_by_slot.get(slot, {}).get("textures", []),
                "material_uniform_defaults": material_by_slot.get(slot, {}).get("uniform_defaults", []),
                "uniform_overrides": binding.get("uniform_overrides", []),
                "vertex_attributes": binding.get("attributes", []),
            })
        for child in node["children"]:
            walk(child, world_matrix)

    walk(root, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    return {
        "source": str(path),
        "scene_name": path.parent.name,
        "root": root,
        "materials": materials,
        "effects": effects,
        "bitmaps": bitmaps,
        "meshes": meshes,
        "render_targets": render_targets,
        "draw_list": draw_list,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    bundle = {
        "format": "mgu-id8-panel-scene-pbx-index/1",
        "coordinate_units": "OEM mesh units; local transforms are reported as encoded in PBX",
        "notes": [
            "draw_list is depth-first scene-graph child order, not an inferred material sort",
            "rotation is PBX field 5; position is PBX field 6",
            "pipeline-state numeric fields are intentionally not interpreted without the BMW schema",
            "sampler-to-bitmap names come directly from material texture bindings",
        ],
        "scenes": [parse_scene(Path(item)) for item in args.inputs],
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for scene in bundle["scenes"]:
        print(scene["scene_name"], "meshes", len(scene["draw_list"]),
              "materials", len(scene["materials"]), "effects", len(scene["effects"]),
              "bitmaps", len(scene["bitmaps"]))
        for item in scene["draw_list"]:
            print(item["draw_order"], item["node_path"], item["scene_slot"],
                  "->", item["effect"], item["mesh_ref"])


if __name__ == "__main__":
    main()
