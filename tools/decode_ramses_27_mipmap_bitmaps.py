#!/usr/bin/env python3
"""Decode RAMSES 27 bitmap payloads with variable headers and RGBA mip chains.

The payload header length is derived per record from record_size minus the
compressed/raw payload length. RGBA8 mip levels are emitted only when the
decoded byte count exactly matches a prefix of the declared mip dimension
chain. Unknown layouts are preserved as raw bytes and reported as unresolved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

import lz4.block
from PIL import Image

TOC_ENTRY = 24
METADATA_ENTRY = 72
DATA_INDEX_ENTRY = 36


def u32(data: bytes, pos: int) -> int:
    return struct.unpack_from("<I", data, pos)[0]


def mip_dimensions(width: int, height: int) -> list[tuple[int, int]]:
    if width <= 0 or height <= 0:
        raise ValueError("Bitmap dimensions must be positive")
    result = []
    while True:
        result.append((width, height))
        if width == 1 and height == 1:
            return result
        width = max(1, width // 2)
        height = max(1, height // 2)


def rgba_mip_prefix(raw_size: int, width: int, height: int) -> list[tuple[int, int]] | None:
    """Return the exact RGBA8 mip prefix represented by raw_size, if any."""
    if raw_size % 4:
        return None
    target_pixels = raw_size // 4
    total = 0
    prefix = []
    for dimensions in mip_dimensions(width, height):
        prefix.append(dimensions)
        total += dimensions[0] * dimensions[1]
        if total == target_pixels:
            return prefix
        if total > target_pixels:
            return None
    return None


def read_ids(path: Path, toc_hashes: dict[str, int]) -> dict[int, dict]:
    result = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = re.fullmatch(r"0x([0-9a-fA-F]{32})\s+(.+?)\s*", line)
        if not match:
            if line.strip():
                raise ValueError(f"{path}:{line_no}: malformed .ids record")
            continue
        printed = bytes.fromhex(match.group(1))
        canonical = printed[:8][::-1] + printed[8:][::-1]
        key = canonical.hex()
        if key not in toc_hashes:
            raise ValueError(f"{path}:{line_no}: no TOC hash for {match.group(2)}")
        index = toc_hashes[key]
        if index in result:
            raise ValueError(f"{path}:{line_no}: duplicate TOC id")
        result[index] = {"name": match.group(2), "sidecar_id": match.group(1).lower()}
    if len(result) != len(toc_hashes):
        raise ValueError("The .ids sidecar does not cover every main TOC entry")
    return result


def decode(res_path: Path, ids_path: Path, out_dir: Path) -> dict:
    data = res_path.read_bytes()
    marker = data.find(b"[GitHash:")
    if marker < 0:
        raise ValueError("Missing [GitHash:] preamble")
    pre_end = data.find(b"\n", marker)
    if pre_end < 0:
        raise ValueError("Malformed RAMSES preamble")
    pre_end += 1
    version = data[:data.find(b"]") + 1].decode("ascii", "replace")
    if not version.startswith("[RamsesVersion:27."):
        raise ValueError(f"Expected RAMSES 27.x, got {version}")
    resource_type, index_offset, toc_count = struct.unpack_from("<QQQ", data, pre_end)
    if resource_type != 57:
        raise ValueError(f"Expected bitmap resource type 57, got {resource_type}")

    toc_base = pre_end + 24
    toc_records, toc_hashes = [], {}
    for index in range(toc_count):
        pos = toc_base + index * TOC_ENTRY
        toc_hash = data[pos:pos + 16]
        meta_offset = struct.unpack_from("<Q", data, pos + 16)[0]
        if meta_offset + METADATA_ENTRY > len(data):
            raise ValueError(f"TOC {index}: metadata outside file")
        if toc_hash.hex() in toc_hashes:
            raise ValueError(f"Duplicate TOC hash at {index}")
        toc_hashes[toc_hash.hex()] = index
        toc_records.append((toc_hash, meta_offset))
    names = read_ids(ids_path, toc_hashes)

    by_data_hash = {}
    for index, (toc_hash, meta_offset) in enumerate(toc_records):
        size, resource_index, reserved = struct.unpack_from("<QQQ", data, meta_offset)
        data_hash = data[meta_offset + 24:meta_offset + 40]
        stored_toc_hash = data[meta_offset + 40:meta_offset + 56]
        width, height, format_code = struct.unpack_from("<III", data, meta_offset + 56)
        if size != 48 or toc_hash != stored_toc_hash:
            raise ValueError(f"TOC {index}: metadata hash/size mismatch")
        if width <= 0 or height <= 0:
            raise ValueError(f"TOC {index}: invalid dimensions")
        by_data_hash[data_hash] = {
            "toc_index": index, "name": names[index]["name"],
            "sidecar_id": names[index]["sidecar_id"],
            "toc_hash": toc_hash.hex(), "data_hash": data_hash.hex(),
            "resource_index": resource_index, "width": width,
            "height": height, "format_code": format_code,
        }

    count = u32(data, index_offset)
    if count != toc_count:
        raise ValueError(f"Payload count {count} != TOC count {toc_count}")
    pos = index_offset + 4
    out_dir.mkdir(parents=True, exist_ok=True)
    bitmaps = []
    for data_index in range(count):
        kind = u32(data, pos)
        data_hash = data[pos + 4:pos + 20]
        raw_size, compressed_size, payload_offset, record_size = struct.unpack_from("<IIII", data, pos + 20)
        if data_hash not in by_data_hash:
            raise ValueError(f"Data index {data_index}: orphan data hash")
        meta = by_data_hash[data_hash]
        payload_size = compressed_size if compressed_size else raw_size
        header_size = record_size - payload_size
        if header_size <= 0:
            raise ValueError(f"Data index {data_index}: invalid per-record header size")
        if record_size != header_size + payload_size:
            raise ValueError(f"Data index {data_index}: record size mismatch")
        if payload_offset + record_size > len(data):
            raise ValueError(f"Data index {data_index}: payload outside file")
        header = data[payload_offset:payload_offset + header_size]
        if len(header) < 32:
            raise ValueError(f"Data index {data_index}: header too short")
        hkind, reserved, header_flag, hcompressed, hraw = struct.unpack_from("<IIIII", header, 0)
        hwidth, hheight = struct.unpack_from("<II", header, 24)
        if (hkind, hcompressed, hraw, hwidth, hheight) != (
            kind, compressed_size, raw_size, meta["width"], meta["height"]
        ):
            raise ValueError(f"Data index {data_index}: payload header disagrees with TOC/index")
        encoded = data[payload_offset + header_size:payload_offset + record_size]
        raw = lz4.block.decompress(encoded, uncompressed_size=raw_size) if compressed_size else encoded
        if len(raw) != raw_size:
            raise ValueError(f"Data index {data_index}: decoded length mismatch")

        levels = rgba_mip_prefix(raw_size, meta["width"], meta["height"])
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", meta["name"])
        raw_file = safe + ".rgba-chain.raw" if levels else safe + ".raw"
        (out_dir / raw_file).write_bytes(raw)
        png_files = []
        layout = "unresolved"
        if levels:
            layout = "rgba8-mip-chain" if len(levels) > 1 else "rgba8-single-level"
            offset = 0
            for mip_index, (width, height) in enumerate(levels):
                size = width * height * 4
                image = Image.frombytes("RGBA", (width, height), raw[offset:offset + size])
                png_name = f"{safe}__mip{mip_index}_{width}x{height}.png"
                image.save(out_dir / png_name, optimize=True)
                png_files.append(png_name)
                offset += size

        bitmaps.append({
            **meta, "data_index": data_index, "resource_kind": kind,
            "raw_size": raw_size, "compressed_size": compressed_size,
            "payload_offset": payload_offset, "record_size": record_size,
            "header_size": header_size, "header_flag_observed": header_flag,
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "pixel_layout": layout,
            "mip_levels": [{"width": w, "height": h} for w, h in (levels or [])],
            "raw_file": raw_file, "png_files": png_files,
        })
        pos += DATA_INDEX_ENTRY

    result = {
        "source": res_path.name, "ids_sidecar": ids_path.name,
        "version": version, "resource_type": resource_type,
        "main_toc_count": toc_count, "bitmaps": sorted(bitmaps, key=lambda x: x["toc_index"]),
    }
    (out_dir / "manifest.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bitmaps_res", type=Path)
    parser.add_argument("--ids", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=Path("decoded_mipmaps"))
    args = parser.parse_args()
    result = decode(args.bitmaps_res, args.ids, args.out)
    print(f"Decoded {len(result['bitmaps'])} RAMSES bitmaps -> {args.out}")
    for item in result["bitmaps"]:
        print(f"{item['toc_index']:02d} {item['name']}: {item['width']}x{item['height']} "
              f"{item['pixel_layout']} ({item['mip_levels'] and len(item['mip_levels']) or 'unknown'} levels; "
              f"header {item['header_size']} bytes)")


if __name__ == "__main__":
    main()
