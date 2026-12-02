#!/usr/bin/env python3
"""Decode BMW MGU22 RAMSES 27.0.140 bitmap resources with exact .ids names.

Usage:
  python3 decode_ramses_27_bitmaps.py bitmaps.res --ids bitmaps.res.ids --out decoded

Keeps main-TOC toc_index separate from payload-order data_index.
Requires Pillow and lz4.
"""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path
import lz4.block
from PIL import Image

TOC_ENTRY = 24
METADATA_ENTRY = 72
DATA_INDEX_ENTRY = 36
PAYLOAD_HEADER = 49


def u32(data: bytes, pos: int) -> int:
    return struct.unpack_from("<I", data, pos)[0]


def u64(data: bytes, pos: int) -> int:
    return struct.unpack_from("<Q", data, pos)[0]


def register_toc_hash(toc_hashes: dict[str, int], toc_hash: bytes, index: int) -> None:
    key = toc_hash.hex()
    if key in toc_hashes:
        raise ValueError(f"Duplicate main TOC hash at entries {toc_hashes[key]} and {index}: {key}")
    toc_hashes[key] = index


def semantic_ids(path: Path, toc_hashes: dict[str, int]) -> dict[int, dict]:
    result = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = re.fullmatch(r"0x([0-9a-fA-F]{32})\s+(.+?)\s*", line)
        if not m:
            if line.strip():
                raise ValueError(f"{path}:{line_no}: malformed .ids record")
            continue
        printed = bytes.fromhex(m.group(1))
        canonical = printed[:8][::-1] + printed[8:][::-1]
        key = canonical.hex()
        if key not in toc_hashes:
            raise ValueError(f"{path}:{line_no}: no TOC hash for {m.group(2)}")
        idx = toc_hashes[key]
        if idx in result:
            raise ValueError(f"{path}:{line_no}: duplicate TOC id {idx}")
        result[idx] = {"name": m.group(2), "sidecar_id": m.group(1).lower()}
    if len(result) != len(toc_hashes):
        raise ValueError("The .ids sidecar does not cover every main TOC entry")
    return result


def decode_argb1555(raw: bytes, width: int, height: int) -> bytes:
    """Convert little-endian ARGB1555 pixels to straight-alpha RGBA8888."""
    expected = width * height * 2
    if len(raw) != expected:
        raise ValueError(f"ARGB1555 payload length {len(raw)} != {expected}")
    rgba = bytearray(width * height * 4)
    for pixel_index in range(width * height):
        value = struct.unpack_from("<H", raw, pixel_index * 2)[0]
        alpha = 255 if value & 0x8000 else 0
        red = (value >> 10) & 0x1F
        green = (value >> 5) & 0x1F
        blue = value & 0x1F
        offset = pixel_index * 4
        rgba[offset:offset + 4] = bytes(((red << 3) | (red >> 2), (green << 3) | (green >> 2), (blue << 3) | (blue >> 2), alpha))
    return bytes(rgba)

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
    if not version.startswith("[RamsesVersion:"):
        raise ValueError("Unexpected RAMSES preamble")

    resource_type, index_offset, toc_count = struct.unpack_from("<QQQ", data, pre_end)
    if resource_type != 57:
        raise ValueError(f"Expected bitmap resource type 57, got {resource_type}")
    toc_base = pre_end + 24
    toc_records, toc_hashes = [], {}
    for idx in range(toc_count):
        pos = toc_base + idx * TOC_ENTRY
        toc_hash = data[pos:pos + 16]
        meta_offset = u64(data, pos + 16)
        if meta_offset + METADATA_ENTRY > len(data):
            raise ValueError(f"TOC {idx}: metadata outside file")
        register_toc_hash(toc_hashes, toc_hash, idx)
        toc_records.append((toc_hash, meta_offset))
    names = semantic_ids(ids_path, toc_hashes)

    by_data_hash = {}
    for idx, (toc_hash, off) in enumerate(toc_records):
        size, resource_index, reserved = struct.unpack_from("<QQQ", data, off)
        data_hash = data[off + 24:off + 40]
        stored_toc_hash = data[off + 40:off + 56]
        width, height, format_code = struct.unpack_from("<III", data, off + 56)
        swizzle = list(data[off + 68:off + 72])
        if size != 48 or toc_hash != stored_toc_hash:
            raise ValueError(f"TOC {idx}: metadata hash/size mismatch")
        if width <= 0 or height <= 0:
            raise ValueError(f"TOC {idx}: invalid dimensions")
        by_data_hash[data_hash] = {
            "toc_index": idx, "name": names[idx]["name"],
            "sidecar_id": names[idx]["sidecar_id"],
            "toc_hash": toc_hash.hex(), "data_hash": data_hash.hex(),
            "resource_index": resource_index, "width": width, "height": height,
            "format_code": format_code, "swizzle": swizzle,
        }

    count = u32(data, index_offset)
    if count != toc_count:
        raise ValueError(f"Payload count {count} != TOC count {toc_count}")
    pos = index_offset + 4
    bitmaps = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for data_index in range(count):
        kind = u32(data, pos)
        data_hash = data[pos + 4:pos + 20]
        raw_size, comp_size, payload_off, record_size = struct.unpack_from("<IIII", data, pos + 20)
        if data_hash not in by_data_hash:
            raise ValueError(f"Data index {data_index}: orphan hash {data_hash.hex()}")
        meta = by_data_hash[data_hash]
        payload_size = comp_size if comp_size else raw_size
        if record_size != PAYLOAD_HEADER + payload_size:
            raise ValueError(f"Data index {data_index}: incorrect record size")
        if payload_off + record_size > len(data):
            raise ValueError(f"Data index {data_index}: payload outside file")
        header = data[payload_off:payload_off + PAYLOAD_HEADER]
        hkind, reserved, mip_count, hcomp, hraw = struct.unpack_from("<IIIII", header, 0)
        hw, hh = struct.unpack_from("<II", header, 24)
        if (hkind, hcomp, hraw, hw, hh) != (kind, comp_size, raw_size, meta["width"], meta["height"]):
            raise ValueError(f"Data index {data_index}: header disagrees with TOC metadata")
        encoded = data[payload_off + PAYLOAD_HEADER:payload_off + PAYLOAD_HEADER + payload_size]
        raw = lz4.block.decompress(encoded, uncompressed_size=raw_size) if comp_size else encoded
        if len(raw) != raw_size:
            raise ValueError(f"Data index {data_index}: decoded length mismatch")
        bpp, rem = divmod(raw_size, meta["width"] * meta["height"])
        # RAMSES bitmap format code 2 is 16-bit ARGB1555 in the recovered
        # ID8 icon packages. Keep this explicit: 2-byte payloads are not RGB565.
        pixel_format = None
        mode = None
        if rem == 0:
            if bpp == 3:
                mode, pixel_format = "RGB", "RGB888"
            elif bpp == 4:
                mode, pixel_format = "RGBA", "RGBA8888"
            elif bpp == 2 and format_code == 2:
                mode, pixel_format = "RGBA", "ARGB1555"
        item = {
            **meta, "data_index": data_index, "resource_kind": kind,
            "raw_size": raw_size, "compressed_size": comp_size,
            "payload_offset": payload_off, "serialized_size": record_size,
            "mip_count": mip_count, "decoded_bytes_per_pixel": bpp if rem == 0 else None,
            "decoded_mode": mode, "decoded_sha256": hashlib.sha256(raw).hexdigest(),
        }
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", item["name"])
        raw_name = safe + ".raw"
        (out_dir / raw_name).write_bytes(raw)
        item["raw_file"] = raw_name
        if mode:
            png_name = safe + ".png"
            if pixel_format == "ARGB1555":
                rgba = decode_argb1555(raw, meta["width"], meta["height"])
                Image.frombytes("RGBA", (meta["width"], meta["height"]), rgba).save(
                    out_dir / png_name, optimize=True)
            else:
                Image.frombytes(mode, (meta["width"], meta["height"]), raw).save(
                    out_dir / png_name, optimize=True)
            item["pixel_format"] = pixel_format
            item["png_file"] = png_name
        bitmaps.append(item)
        pos += DATA_INDEX_ENTRY
    if pos != min(x["payload_offset"] for x in bitmaps):
        raise ValueError("Payload index does not end at first payload")

    result = {
        "source": res_path.name, "ids_sidecar": ids_path.name, "version": version,
        "resource_type": resource_type, "main_toc_count": toc_count,
        "bitmaps": sorted(bitmaps, key=lambda x: x["toc_index"]),
    }
    (out_dir / "manifest.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bitmaps_res", type=Path)
    parser.add_argument("--ids", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=Path("decoded_bitmaps"))
    args = parser.parse_args()
    result = decode(args.bitmaps_res, args.ids, args.out)
    print(f"Decoded {len(result['bitmaps'])} semantic bitmaps ({result['version']}) -> {args.out}")
    for item in result["bitmaps"]:
        mode = item["decoded_mode"] or "RAW"
        print(f"TOC {item['toc_index']:02d}  {item['name']:<52} "
              f"{item['width']}x{item['height']} {mode}  data#{item['data_index']}")


if __name__ == "__main__":
    main()
