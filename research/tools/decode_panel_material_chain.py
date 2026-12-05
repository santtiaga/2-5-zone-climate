#!/usr/bin/env python3
"""Decode the exact RAMSES 27.0.140 panel mesh→material→effect→sampler→bitmap chain.

Uses Python stdlib plus lz4.block for compressed bitmap payloads. Each input
directory must contain scene.pbx, bitmaps.res/.ids and effects.res/.ids.
"""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path
try:
    import lz4.block
except ImportError:
    lz4 = None


def varint(d, p):
    value = shift = 0
    while True:
        if p >= len(d) or shift >= 70: raise ValueError("invalid protobuf varint")
        b = d[p]; p += 1; value |= (b & 0x7f) << shift
        if b < 0x80: return value, p
        shift += 7


def fields(d):
    p = 0
    while p < len(d):
        key, p = varint(d, p); number, wire = key >> 3, key & 7
        if number == 0: raise ValueError("protobuf field zero")
        if wire == 0: value, p = varint(d, p)
        elif wire == 1: value, p = d[p:p+8], p+8
        elif wire == 2:
            size, p = varint(d, p); value, p = d[p:p+size], p+size
        elif wire == 5: value, p = d[p:p+4], p+4
        else: raise ValueError(f"unsupported protobuf wire {wire}")
        if p > len(d): raise ValueError("truncated protobuf field")
        yield number, wire, value


def first(fs, number, wire=2):
    return next((v for n, w, v in fs if n == number and w == wire), None)


def text(value):
    if value is None: return None
    try: return value.decode("utf-8")
    except UnicodeDecodeError: return None


def digest(data): return hashlib.sha256(data).hexdigest()


def resource_header(data):
    marker = data.find(b"[GitHash:")
    if marker < 0: raise ValueError("missing RAMSES GitHash preamble")
    end = data.find(b"\n", marker)
    if end < 0: raise ValueError("bad RAMSES preamble")
    resource_type, index_offset, count = struct.unpack_from("<QQQ", data, end+1)
    toc = []
    for i in range(count):
        pos = end+25+i*24
        toc_hash = data[pos:pos+16]
        metadata_offset = struct.unpack_from("<Q", data, pos+16)[0]
        if len(toc_hash) != 16 or metadata_offset >= len(data): raise ValueError("bad TOC entry")
        toc.append((toc_hash, metadata_offset))
    return resource_type, index_offset, toc


def sidecar(path, toc):
    hash_to_index = {h.hex(): i for i, (h, _) in enumerate(toc)}
    names = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        m = re.fullmatch(r"0x([0-9a-fA-F]{32})\s+(.+?)\s*", line)
        if not m: raise ValueError(f"{path}:{line_no}: malformed ID line")
        raw_id = bytes.fromhex(m.group(1))
        toc_hash = (raw_id[:8][::-1] + raw_id[8:][::-1]).hex()
        if toc_hash not in hash_to_index: raise ValueError(f"{path}:{line_no}: ID has no TOC match")
        i = hash_to_index[toc_hash]
        if i in names: raise ValueError(f"{path}:{line_no}: duplicate TOC ID")
        names[i] = {"name": m.group(2), "toc_hash": toc_hash, "sidecar_id": m.group(1).lower()}
    if len(names) != len(toc): raise ValueError(f"{path}: sidecar covers {len(names)}/{len(toc)} TOC entries")
    return names


def decode_bitmaps(root):
    data = (root/"bitmaps.res").read_bytes()
    rtype, index_offset, toc = resource_header(data)
    if rtype != 57: raise ValueError(f"bitmap resource type {rtype}, expected 57")
    names = sidecar(root/"bitmaps.res.ids", toc); by_hash = {}
    for i, (toc_hash, offset) in enumerate(toc):
        record_size, resource_index, reserved = struct.unpack_from("<QQQ", data, offset)
        data_hash, stored_hash = data[offset+24:offset+40], data[offset+40:offset+56]
        width, height, fmt = struct.unpack_from("<III", data, offset+56)
        swizzle = list(data[offset+68:offset+72])
        if record_size != 48 or stored_hash != toc_hash: raise ValueError(f"bitmap TOC {i}: metadata self-check failed")
        if width <= 0 or height <= 0: raise ValueError(f"bitmap TOC {i}: invalid dimensions")
        by_hash[data_hash] = {"toc_index": i, **names[i], "data_hash": data_hash.hex(),
                              "width": width, "height": height, "format_code": fmt, "swizzle": swizzle}
    count = struct.unpack_from("<I", data, index_offset)[0]
    if count != len(toc): raise ValueError("bitmap payload count differs from TOC count")
    pos = index_offset+4; items = {}
    for data_index in range(count):
        kind = struct.unpack_from("<I", data, pos)[0]
        data_hash = data[pos+4:pos+20]
        raw_size, comp_size, payload_offset, record_size = struct.unpack_from("<IIII", data, pos+20)
        if data_hash not in by_hash: raise ValueError(f"bitmap data index {data_index}: orphan data hash")
        item = by_hash[data_hash].copy(); payload_size = comp_size if comp_size else raw_size
        if record_size != 49+payload_size or payload_offset+record_size > len(data):
            raise ValueError(f"bitmap {item['name']}: payload boundary mismatch")
        header = data[payload_offset:payload_offset+49]
        hk, reserved, mip_count, hc, hr = struct.unpack_from("<IIIII", header, 0)
        hw, hh = struct.unpack_from("<II", header, 24)
        if (hk, hc, hr, hw, hh) != (kind, comp_size, raw_size, item["width"], item["height"]):
            raise ValueError(f"bitmap {item['name']}: payload header disagrees with TOC metadata")
        encoded = data[payload_offset+49:payload_offset+49+payload_size]
        if comp_size:
            if lz4 is None: raise RuntimeError("install python lz4 to decode compressed bitmap payloads")
            raw = lz4.block.decompress(encoded, uncompressed_size=raw_size)
        else: raw = encoded
        if len(raw) != raw_size: raise ValueError(f"bitmap {item['name']}: decoded byte count mismatch")
        bpp, rem = divmod(raw_size, item["width"]*item["height"])
        if rem: raise ValueError(f"bitmap {item['name']}: bytes do not divide by pixel count")
        item.update(data_index=data_index, resource_kind=kind, raw_size=raw_size,
                    compressed_size=comp_size, payload_offset=payload_offset, record_size=record_size,
                    mip_count=mip_count, decoded_bytes_per_pixel=bpp, decoded_sha256=digest(raw))
        items[item["name"]] = item; pos += 36
    if pos != min(x["payload_offset"] for x in items.values()): raise ValueError("bitmap payload index boundary mismatch")
    return items, digest(data), digest((root/"bitmaps.res.ids").read_bytes())


def decode_effects(root):
    data = (root/"effects.res").read_bytes()
    rtype, index_offset, toc = resource_header(data)
    if rtype != 57: raise ValueError(f"effect resource type {rtype}, expected 57")
    names = sidecar(root/"effects.res.ids", toc); by_hash = {}
    for i, (toc_hash, offset) in enumerate(toc):
        # This effect metadata variant has three alignment bytes before data_hash.
        data_hash, stored_hash = data[offset+27:offset+43], data[offset+43:offset+59]
        if stored_hash != toc_hash: raise ValueError(f"effect TOC {i}: metadata self-hash mismatch")
        by_hash[data_hash] = {"toc_index": i, **names[i], "data_hash": data_hash.hex()}
    count = struct.unpack_from("<I", data, index_offset)[0]
    if count != len(toc): raise ValueError("effect payload count differs from TOC count")
    pos = index_offset+4; items = {}
    for data_index in range(count):
        kind = struct.unpack_from("<I", data, pos)[0]
        data_hash = data[pos+4:pos+20]
        raw_size, comp_size, payload_offset, record_size = struct.unpack_from("<IIII", data, pos+20)
        if data_hash not in by_hash: raise ValueError(f"effect data index {data_index}: orphan data hash")
        item = by_hash[data_hash].copy(); payload_size = comp_size if comp_size else raw_size
        header_size = record_size-payload_size
        if comp_size: raise ValueError("compressed effect payload not expected in this panel archive")
        if header_size < 59 or payload_offset+record_size > len(data):
            raise ValueError(f"effect {item['name']}: payload boundary mismatch")
        source = data[payload_offset+header_size:payload_offset+record_size]
        if len(source) != raw_size: raise ValueError(f"effect {item['name']}: source byte count mismatch")
        source_text = source.decode("utf-8", "replace")
        samplers = sorted(set(re.findall(r"uniform\s+sampler\w*\s+(\w+)\s*;", source_text)))
        if not source_text.lstrip().startswith("#version"): raise ValueError(f"effect {item['name']}: GLSL signature missing")
        item.update(data_index=data_index, resource_kind=kind, raw_size=raw_size,
                    compressed_size=comp_size, payload_offset=payload_offset, record_size=record_size,
                    header_size=header_size, samplers=samplers, shader_source_sha256=digest(source))
        items[item["name"]] = item; pos += 36
    if pos != min(x["payload_offset"] for x in items.values()): raise ValueError("effect payload index boundary mismatch")
    return items, digest(data), digest((root/"effects.res.ids").read_bytes())


def decode_scene(root):
    data = (root/"scene.pbx").read_bytes(); top = list(fields(data)); root_node = first(top, 1)
    meshes = []
    def walk(node, path=""):
        fs = list(fields(node)); name = text(first(fs, 1)) or "(unnamed)"; node_path = path+"/"+name
        for number, wire, raw in fs:
            if number == 11 and wire == 2:
                attachment = list(fields(raw)); mesh_msg = first(attachment, 1)
                mesh_path = text(first(list(fields(mesh_msg)), 1)) if mesh_msg else None
                material = text(first(attachment, 3))
                if mesh_path:
                    meshes.append({"draw_order": len(meshes), "mesh_name": mesh_path.rsplit("|",1)[-1],
                        "mesh_resource_path": mesh_path, "material": material, "node_path": node_path})
        for number, wire, raw in fs:
            if number == 10 and wire == 2: walk(raw, node_path)
    walk(root_node)
    resource_table = first(top, 3); materials = {}
    for number, wire, raw in fields(resource_table):
        if number != 1 or wire != 2: continue
        mf = list(fields(raw)); name = text(first(mf, 1)); effect = text(first(mf, 3)); bindings = []
        material_options = first(mf, 2)
        option_selector = next((v for n, w, v in fields(material_options) if n == 2 and w == 0), None) if material_options else None
        for fn, fw, binding_raw in mf:
            if fn == 4 and fw == 2:
                bf = list(fields(binding_raw))
                sampler_state = {}
                for state_field in (3, 4, 7, 8):
                    state_value = first(bf, state_field, 0)
                    if state_value is not None: sampler_state[f"field{state_field}"] = state_value
                anisotropy = first(bf, 6, 5)
                if anisotropy is not None: sampler_state["field6_float32"] = struct.unpack("<f", anisotropy)[0]
                bindings.append({"texture_alias": text(first(bf, 1)), "bitmap_name": text(first(bf, 2)),
                                 "sampler": text(first(bf, 9)), "serialized_sampler_state": sampler_state})
        if name in materials: raise ValueError(f"duplicate material definition {name}")
        materials[name] = {"effect": effect, "material_options_hex": material_options.hex() if material_options else None,
                           "material_option_selector": option_selector, "bindings": bindings}
    return meshes, materials, digest(data)


def decode_delivery(root):
    bitmaps, bitmap_sha, bitmap_ids_sha = decode_bitmaps(root)
    effects, effects_sha, effects_ids_sha = decode_effects(root)
    meshes, materials, scene_sha = decode_scene(root); rows = []; errors = []
    for mesh in meshes:
        material = materials.get(mesh["material"])
        if material is None: errors.append(f"missing material {mesh['material']}"); continue
        effect = effects.get(material["effect"])
        if effect is None: errors.append(f"missing effect {material['effect']}"); continue
        bound, declared = {b["sampler"] for b in material["bindings"]}, set(effect["samplers"])
        if bound != declared: errors.append(f"{mesh['mesh_name']}: sampler set mismatch {sorted(bound)} vs {sorted(declared)}")
        if not material["bindings"]: errors.append(f"{mesh['mesh_name']}: no texture bindings")
        for binding in material["bindings"]:
            bitmap = bitmaps.get(binding["bitmap_name"])
            if bitmap is None: errors.append(f"missing bitmap {binding['bitmap_name']}"); continue
            if binding["sampler"] not in declared:
                errors.append(f"{mesh['mesh_name']}: sampler {binding['sampler']} absent from {effect['name']}")
            rows.append({"draw_order": mesh["draw_order"], "mesh_name": mesh["mesh_name"],
                "mesh_resource_path": mesh["mesh_resource_path"], "node_path": mesh["node_path"],
                "material": mesh["material"], "material_option_selector": material["material_option_selector"],
                "material_options_hex": material["material_options_hex"], "serialized_sampler_state": binding["serialized_sampler_state"],
                "effect": effect["name"], "effect_toc_index": effect["toc_index"],
                "effect_toc_hash": effect["toc_hash"], "effect_data_index": effect["data_index"],
                "effect_shader_source_sha256": effect["shader_source_sha256"], "effect_declared_samplers": effect["samplers"],
                "texture_alias": binding["texture_alias"], "sampler": binding["sampler"],
                "bitmap": bitmap["name"], "bitmap_toc_index": bitmap["toc_index"], "bitmap_toc_hash": bitmap["toc_hash"],
                "bitmap_data_hash": bitmap["data_hash"], "bitmap_data_index": bitmap["data_index"],
                "bitmap_dimensions": [bitmap["width"], bitmap["height"]], "bitmap_format_code": bitmap["format_code"],
                "bitmap_swizzle": bitmap["swizzle"], "bitmap_decoded_bytes_per_pixel": bitmap["decoded_bytes_per_pixel"],
                "bitmap_raw_sha256": bitmap["decoded_sha256"]})
    if len(meshes) != 7: errors.append(f"expected 7 mesh attachments, found {len(meshes)}")
    return {"delivery": root.name, "source_files": {"scene.pbx_sha256": scene_sha,
        "effects.res_sha256": effects_sha, "effects.res.ids_sha256": effects_ids_sha,
        "bitmaps.res_sha256": bitmap_sha, "bitmaps.res.ids_sha256": bitmap_ids_sha},
        "mesh_count": len(meshes), "material_definition_count": len(materials),
        "effect_toc_count": len(effects), "bitmap_toc_count": len(bitmaps),
        "texture_binding_count": len(rows), "effect_resources": sorted(effects.values(), key=lambda x:x["toc_index"]),
        "bitmap_resources": sorted(bitmaps.values(), key=lambda x:x["toc_index"]), "mesh_bindings": rows, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deliveries", nargs="+", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = {"source_build": "RAMSES 27.0.140 / GitHash 30966",
        "method": "PBX field 11 mesh → field 3 material → material field 3 effect → exact effect .ids/main-TOC/data-hash join → GLSL sampler declarations; material field 4 binding field 9 sampler and field 2 bitmap → exact bitmap .ids/main-TOC/data-hash join → decoded pixels.",
        "deliveries": [decode_delivery(p) for p in args.deliveries]}
    errors = [f"{d['delivery']}: {e}" for d in result["deliveries"] for e in d["errors"]]
    result["summary"] = {"deliveries": len(result["deliveries"]),
        "meshes": sum(d["mesh_count"] for d in result["deliveries"]),
        "texture_bindings": sum(d["texture_binding_count"] for d in result["deliveries"]),
        "effect_sampler_set_checks": "all passed" if not errors else "failed"}
    result["errors"] = errors
    encoded = json.dumps(result, indent=2, ensure_ascii=False)+"\n"
    if args.out: args.out.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    if errors: raise SystemExit(1)


if __name__ == "__main__": main()
