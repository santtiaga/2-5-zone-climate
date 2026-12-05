#!/usr/bin/env python3
"""Extract observed RAMSES 27.0.140 ID8 Texture2D assets from .res files.

The parser follows BMW Car IT RAMSES 27.0.139 resource serialization.
The ID8 default icon corpus currently uses internal format 3 (RG8) and
format 9 (RGBA8). RG8 is exported as grayscale+alpha (R=luminance, G=alpha).
"""
from __future__ import annotations
import argparse
import json
import re
import struct
from pathlib import Path
from typing import Any

import lz4.block
from PIL import Image

TOC_ENTRY_SIZE = 36
RESOURCE_TEXTURE2D = 3
FORMAT_RG8 = 3
FORMAT_RGBA8 = 9
DEFAULT_SWIZZLE = bytes((0, 1, 2, 3))


def u32(data: bytes, pos: int) -> tuple[int, int]:
    return struct.unpack_from("<I", data, pos)[0], pos + 4


def read_string(data: bytes, pos: int) -> tuple[str, int]:
    size, pos = u32(data, pos)
    if size > 1_000_000 or pos + size > len(data):
        raise ValueError("invalid length-prefixed string")
    return data[pos:pos + size].decode("utf-8", errors="replace"), pos + size


def read_ids(path: Path) -> dict[str, str]:
    result = {}
    if not path.exists():
        return result
    for line in path.read_text(errors="replace").splitlines():
        match = re.match(r"\s*0x([0-9a-fA-F]{32})\s+(.+?)\s*$", line)
        if match:
            result[match.group(1).lower()] = match.group(2)
    return result


def parse_res(path: Path) -> list[dict[str, Any]]:
    data = path.read_bytes()
    nl1 = data.find(b"\n")
    nl2 = data.find(b"\n", nl1 + 1)
    if nl1 < 0 or nl2 < 0:
        raise ValueError("missing RAMSES version header")
    version = data[:nl1].decode("ascii", errors="replace")
    git_hash = data[nl1 + 1:nl2].decode("ascii", errors="replace")
    hl_offset, ll_offset = struct.unpack_from("<QQ", data, nl2 + 1)

    # High-level TOC: 64-bit count, then (resourceId.high, resourceId.low, offset).
    hl_count = struct.unpack_from("<Q", data, hl_offset)[0]
    if hl_count > 1_000_000 or hl_offset + 8 + hl_count * 24 > len(data):
        raise ValueError("invalid high-level TOC")
    high_to_low = {}
    for i in range(hl_count):
        q = hl_offset + 8 + i * 24
        id_high, id_low, object_offset = struct.unpack_from("<QQQ", data, q)
        if object_offset + 60 > len(data):
            continue
        object_type = struct.unpack_from("<Q", data, object_offset)[0]
        if object_type != 48:  # ERamsesObjectType_Texture2D in RAMSES 27.0.139
            continue
        # RamsesObjectImpl: uint64 object id + length-prefixed name.
        object_id_pos = object_offset + 8
        name_len = struct.unpack_from("<I", data, object_id_pos + 8)[0]
        # SceneObjectImpl serializes a uint32 scene-object ID; ResourceImpl
        # follows it with the 128-bit low-level resource content hash.
        hash_pos = object_id_pos + 8 + 4 + name_len + 4
        low, high = struct.unpack_from("<QQ", data, hash_pos)
        high_to_low[f"{id_high:016x}{id_low:016x}"] = f"{low:016x}{high:016x}"

    # Low-level TOC: uint32 count, then 36-byte typed resource entries.
    count = struct.unpack_from("<I", data, ll_offset)[0]
    if count > 1_000_000 or ll_offset + 4 + count * TOC_ENTRY_SIZE > len(data):
        raise ValueError("invalid low-level TOC")
    records = []
    for i in range(count):
        q = ll_offset + 4 + i * TOC_ENTRY_SIZE
        resource_type = struct.unpack_from("<I", data, q)[0]
        hash_low, hash_high = struct.unpack_from("<QQ", data, q + 4)
        dec_size, comp_size, offset, serialized_size = struct.unpack_from("<IIII", data, q + 20)
        content_hash = f"{hash_low:016x}{hash_high:016x}"
        rec = {
            "resource_type": resource_type,
            "resource_hash": content_hash,
            "resource_ids": [rid for rid, h in high_to_low.items() if h == content_hash],
            "decompressed_size": dec_size,
            "compressed_size": comp_size,
            "offset": offset,
            "serialized_size": serialized_size,
            "version": version,
            "git_hash": git_hash,
            "source_file": str(path),
        }
        if resource_type != RESOURCE_TEXTURE2D:
            records.append(rec)
            continue
        if offset + serialized_size > len(data):
            rec["error"] = "resource extent outside file"
            records.append(rec)
            continue

        pos = offset
        serialized_type, pos = u32(data, pos)
        resource_name, pos = read_string(data, pos)
        compression, pos = u32(data, pos)
        comp_size_header, pos = u32(data, pos)
        dec_size_header, pos = u32(data, pos)
        cache_flag, pos = u32(data, pos)
        width, height, fmt = struct.unpack_from("<III", data, pos)
        pos += 12
        swizzle = data[pos:pos + 4]
        pos += 4
        mip_count, pos = u32(data, pos)
        if mip_count < 1 or mip_count > 32:
            rec["error"] = f"invalid mip count {mip_count}"
            records.append(rec)
            continue
        mip_sizes = list(struct.unpack_from("<" + "I" * mip_count, data, pos))
        pos += 4 * mip_count
        generate_mip_chain = bool(data[pos])
        pos += 1
        blob = data[pos:offset + serialized_size]
        try:
            raw = (lz4.block.decompress(blob, uncompressed_size=dec_size_header)
                   if compression == 1 else blob)
            if len(raw) != dec_size_header:
                raise ValueError("decompressed size mismatch")
        except Exception as exc:
            rec["error"] = f"decompression failed: {exc}"
            records.append(rec)
            continue
        rec.update({
            "serialized_type": serialized_type,
            "resource_name": resource_name,
            "compression_status": compression,
            "header_compressed_size": comp_size_header,
            "header_decompressed_size": dec_size_header,
            "cache_flag": cache_flag,
            "width": width,
            "height": height,
            "format": fmt,
            "swizzle": list(swizzle),
            "mip_count": mip_count,
            "mip_sizes": mip_sizes,
            "generate_mip_chain": generate_mip_chain,
            "_raw_data": raw,
        })
        records.append(rec)
    return records


def export_res(path: Path, output_root: Path) -> list[dict[str, Any]]:
    ids = read_ids(path.with_name(path.name + ".ids"))
    records = parse_res(path)
    exported = []
    for rec in records:
        raw = rec.pop("_raw_data", None)
        if rec.get("resource_type") != RESOURCE_TEXTURE2D or raw is None:
            continue
        rid = next((x for x in rec["resource_ids"] if x in ids), None)
        name = ids.get(rid, rec.get("resource_name") or rec["resource_hash"])
        filename = Path(name).name
        if not filename.lower().endswith(".png"):
            filename += ".png"
        w, h, fmt = rec["width"], rec["height"], rec["format"]
        pixels = raw[:rec["mip_sizes"][0]]
        if rec["swizzle"] != list(DEFAULT_SWIZZLE):
            rec["export_status"] = "skipped: non-default swizzle"
            continue
        if fmt == FORMAT_RG8 and len(pixels) == w * h * 2:
            image = Image.frombytes("LA", (w, h), pixels)
        elif fmt == FORMAT_RGBA8 and len(pixels) == w * h * 4:
            image = Image.frombytes("RGBA", (w, h), pixels)
        else:
            rec["export_status"] = f"skipped: unsupported internal format {fmt}"
            continue
        out_dir = output_root / path.parent.name
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / filename
        image.save(out_path)
        rec["resource_id"] = rid
        rec["png"] = str(out_path)
        rec["export_status"] = "exported"
        exported.append(rec)
    return exported


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="one .res file or a directory")
    parser.add_argument("--output", type=Path, default=Path("ramses-textures"))
    parser.add_argument("--recursive", action="store_true")
    args = parser.parse_args()
    files = [args.input] if args.input.is_file() else sorted(
        args.input.rglob("*.res") if args.recursive else args.input.glob("*.res"))
    manifest = []
    for path in files:
        try:
            result = export_res(path, args.output)
            manifest.extend(result)
            print(f"{path}: exported {len(result)} textures")
        except Exception as exc:
            print(f"{path}: ERROR {exc}")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "textures.json").write_text(json.dumps(manifest, indent=2))
    print(f"total exported: {len(manifest)}")


if __name__ == "__main__":
    main()
