#!/usr/bin/env python3
"""Decode compact RAMSES 27 mesh resources used by small generated MGU widgets."""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path
from typing import Any
try:
    import lz4.block
except ImportError:
    lz4 = None

def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]

def u64(data: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]

def sidecar_to_toc_hash(text: str) -> str:
    raw = bytes.fromhex(text.removeprefix("0x"))
    if len(raw) != 16:
        raise ValueError(f"Expected 128-bit ID: {text}")
    return (raw[:8][::-1] + raw[8:][::-1]).hex()

def read_header(data: bytes):
    marker = data.find(b"[GitHash:")
    newline = data.find(b"\n", marker)
    if marker < 0 or newline < 0:
        raise ValueError("Missing RAMSES preamble")
    version = data[:data.find(b"]") + 1].decode("ascii", "replace")
    resource_type, index_offset, toc_count = struct.unpack_from("<QQQ", data, newline + 1)
    return version, resource_type, index_offset, toc_count, newline + 25

def read_toc(data: bytes, base: int, count: int):
    result = {}
    for i in range(count):
        pos = base + i * 24
        key, offset = data[pos:pos + 16].hex(), u64(data, pos + 16)
        if offset >= len(data):
            raise ValueError(f"TOC {i}: metadata offset out of range")
        if key in result:
            raise ValueError(f"Duplicate main TOC hash at entries {result[key][0]} and {i}: {key}")
        result[key] = (i, offset)
    return result

def parse_descriptors(data: bytes, index_offset: int):
    count, result, pos = u32(data, index_offset), [], index_offset + 4
    if count > 10000:
        raise ValueError(f"Implausible descriptor count {count}")
    for i in range(count):
        if pos + 36 > len(data):
            raise ValueError(f"Descriptor {i}: truncated table")
        kind, data_hash = u32(data, pos), data[pos + 4:pos + 20].hex()
        raw, comp, offset, serialized = struct.unpack_from("<IIII", data, pos + 20)
        payload_size = comp or raw
        if serialized < payload_size or offset + serialized > len(data):
            raise ValueError(f"Descriptor {i}: invalid payload range")
        result.append({"descriptor_index":i,"kind":kind,"data_hash":data_hash,
                       "raw_size":raw,"compressed_size":comp,"payload_offset":offset,
                       "serialized_size":serialized,"header_size":serialized-payload_size})
        pos += 36
    return result

def decode_descriptor(data: bytes, item: dict[str, Any]) -> bytes:
    size = item["compressed_size"] or item["raw_size"]
    start = item["payload_offset"] + item["header_size"]
    encoded = data[start:start + size]
    if len(encoded) != size:
        raise ValueError(f"Descriptor {item['descriptor_index']}: truncated")
    if item["compressed_size"]:
        if lz4 is None:
            raise RuntimeError("Compressed resources require Python package lz4")
        raw = lz4.block.decompress(encoded, uncompressed_size=item["raw_size"])
    else:
        raw = encoded
    if len(raw) != item["raw_size"]:
        raise ValueError(f"Descriptor {item['descriptor_index']}: decoded-size mismatch")
    return raw

def attribute_descriptor_hash(data: bytes, metadata_offset: int) -> str:
    record = data[metadata_offset:metadata_offset + 80]
    if len(record) < 61:
        raise ValueError("Truncated attribute metadata record")
    return (record[45:61] if b"GFXIDENTIFIER_INVALID" in record[:64]
            else record[24:40]).hex()

def expected_attribute_size(item: dict[str, Any]):
    count = int(item["count"])
    return {"Vector2fArray":count*8,"Vector3fArray":count*12,
            "Vector4fArray":count*16,"FloatArray":count*4,"UInt16Array":count*6}.get(item["type"])

def read_ids(path: Path):
    result = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"\s*(0x[0-9a-fA-F]{32})\s+(.+?)\s*", line)
        if not match:
            raise ValueError(f"{path}:{line_no}: malformed ID entry")
        key = sidecar_to_toc_hash(match.group(1))
        if key in result:
            raise ValueError(f"{path}:{line_no}: duplicate semantic resource ID {match.group(1)}")
        result[key] = match.group(2)
    return result

def split_shader(raw: bytes):
    source = raw.decode("utf-8", "replace")
    split = source.find("#version", 1)
    if split < 0:
        raise ValueError("Shader resource lacks second #version header")
    vertex = source[:split].replace("\x00", "").rstrip("\r\n ") + "\n"
    fragment = source[split:].replace("\x00", "").rstrip("\r\n ") + "\n"
    if "void main" not in vertex or "void main" not in fragment:
        raise ValueError("Could not validate vertex/fragment pair")
    return vertex, fragment

def read_effects(effects_res: Path, effects_ids: Path, descriptors_by_hash):
    data = effects_res.read_bytes()
    _, resource_type, _, count, toc_base = read_header(data)
    if resource_type != 57:
        raise ValueError(f"Expected effect resource type 57, got {resource_type}")
    names, effects = read_ids(effects_ids), []
    for i in range(count):
        entry = toc_base + i * 24
        toc_hash, offset = data[entry:entry + 16], u64(data, entry + 16)
        if offset + 59 > len(data):
            raise ValueError(f"Effect {i}: metadata out of bounds")
        if u32(data, offset) != 14 or data[offset + 16:offset + 20].rstrip(b"\0") != b"shd":
            raise ValueError(f"Effect {i}: unexpected metadata type")
        shader_hash = data[offset + 27:offset + 43].hex()
        if data[offset + 43:offset + 59] != toc_hash:
            raise ValueError(f"Effect {i}: TOC self-check failed")
        name, descriptor = names.get(toc_hash.hex()), descriptors_by_hash.get(shader_hash)
        if not name or descriptor is None or descriptor["kind"] != 6:
            raise ValueError(f"Effect {i}: missing semantic name or shader descriptor")
        effects.append({"toc_index":i,"name":name,"shader_resource_hash":shader_hash,
                        "descriptor":descriptor})
    return effects

def decode(meshes_res: Path, attributes_path: Path, out_dir: Path,
           effects_res: Path | None = None, effects_ids: Path | None = None):
    data = meshes_res.read_bytes()
    version, resource_type, index_offset, toc_count, toc_base = read_header(data)
    if resource_type != 57:
        raise ValueError(f"Expected resource type 57, got {resource_type}")
    toc = read_toc(data, toc_base, toc_count)
    descriptors = parse_descriptors(data, index_offset)
    by_hash = {x["data_hash"]:x for x in descriptors}
    attributes = json.loads(attributes_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    arrays = out_dir / "arrays"
    arrays.mkdir(exist_ok=True)
    unique, output_attributes = {}, []
    for attribute in attributes:
        toc_hash = sidecar_to_toc_hash(attribute["id"])
        if toc_hash not in toc:
            raise ValueError(f"Attribute {attribute['id']}: main TOC entry missing")
        toc_index, meta_offset = toc[toc_hash]
        data_hash = attribute_descriptor_hash(data, meta_offset)
        descriptor = by_hash.get(data_hash)
        if descriptor is None or descriptor["kind"] not in (1,2):
            raise ValueError(f"Attribute {attribute['name']}: array descriptor missing")
        raw = decode_descriptor(data, descriptor)
        expected = expected_attribute_size(attribute)
        if expected is not None and len(raw) != expected:
            raise ValueError(f"{attribute['mesh']} {attribute['name']}: size mismatch")
        if data_hash not in unique:
            safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", attribute["name"])
            filename = f"descriptor_{descriptor['descriptor_index']:02d}_{safe}.raw"
            (arrays / filename).write_bytes(raw)
            unique[data_hash] = {"descriptor_index":descriptor["descriptor_index"],
                "data_hash":data_hash,"kind":descriptor["kind"],"raw_size":len(raw),
                "sha256":hashlib.sha256(raw).hexdigest(),"raw_file":f"arrays/{filename}"}
        output_attributes.append({**attribute,"main_toc_index":toc_index,
                                  "descriptor_hash":data_hash,"decoded":unique[data_hash]})
    output_effects = []
    if (effects_res is None) != (effects_ids is None):
        raise ValueError("Pass both --effects-res and --effects-ids")
    if effects_res is not None:
        shader_dir = out_dir / "shaders"
        shader_dir.mkdir(exist_ok=True)
        for effect in read_effects(effects_res,effects_ids,by_hash):
            raw = decode_descriptor(data,effect["descriptor"])
            vertex, fragment = split_shader(raw)
            safe = re.sub(r"[^A-Za-z0-9_.-]+","_",effect["name"])
            vert, frag = safe+".vert", safe+".frag"
            (shader_dir/vert).write_text(vertex,encoding="utf-8")
            (shader_dir/frag).write_text(fragment,encoding="utf-8")
            output_effects.append({"toc_index":effect["toc_index"],"name":effect["name"],
                "shader_resource_hash":effect["shader_resource_hash"],
                "vertex_shader":f"shaders/{vert}","fragment_shader":f"shaders/{frag}",
                "sha256":hashlib.sha256(raw).hexdigest()})
    manifest = {"source":meshes_res.name,"version":version,"resource_type":resource_type,
        "descriptor_index_offset":index_offset,"main_toc_count":toc_count,
        "descriptor_count":len(descriptors),"attributes":output_attributes,
        "unique_decoded_attributes":list(unique.values()),"effects":output_effects}
    (out_dir/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("meshes_res",type=Path)
    parser.add_argument("--attributes",required=True,type=Path)
    parser.add_argument("--effects-res",type=Path)
    parser.add_argument("--effects-ids",type=Path)
    parser.add_argument("--out",type=Path,default=Path("compact_mesh_decoded"))
    args=parser.parse_args()
    result=decode(args.meshes_res,args.attributes,args.out,args.effects_res,args.effects_ids)
    print(f"Decoded {len(result['attributes'])} attribute declarations, "
          f"{len(result['unique_decoded_attributes'])} unique arrays and "
          f"{len(result['effects'])} named shader effects")

if __name__ == "__main__":
    main()
