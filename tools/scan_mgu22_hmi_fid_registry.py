#!/usr/bin/env python3
"""Search a complete MGU22 filesystem and archives for known PBA/HMI resource IDs.

Reports byte/text occurrences with source path, offset and surrounding context.
A hit is a registry candidate only: the containing record must be inspected to
establish whether it defines, references, translates or merely repeats the ID.
"""
from __future__ import annotations

import argparse
import json
import tarfile
import zipfile
from pathlib import Path
from typing import BinaryIO, Iterable

DEFAULT_FIDS = [
    "0x20033340", "0x5000090E", "0x50000A00",
    "0x50000A01", "0x50000137",
]
CHUNK_SIZE = 1024 * 1024
CONTEXT = 24


def make_patterns(fid: int) -> list[tuple[str, bytes]]:
    if not 0 <= fid <= 0xffffffff:
        raise ValueError(f"FID outside uint32 range: {fid}")
    forms = [
        ("uint32_le", fid.to_bytes(4, "little")),
        ("uint32_be", fid.to_bytes(4, "big")),
        ("hex_0x_upper", f"0x{fid:08X}".encode("ascii")),
        ("hex_0x_lower", f"0x{fid:08x}".encode("ascii")),
        ("hex_bare_upper", f"{fid:08X}".encode("ascii")),
        ("decimal_ascii", str(fid).encode("ascii")),
    ]
    seen: set[bytes] = set()
    out = []
    for label, needle in forms:
        if needle not in seen:
            seen.add(needle)
            out.append((label, needle))
    return out


def scan_stream(stream: BinaryIO, source: str,
                patterns: list[tuple[str, bytes]],
                context_size: int = CONTEXT,
                chunk_size: int = CHUNK_SIZE) -> list[dict]:
    max_len = max(len(p) for _, p in patterns)
    carry = b""
    absolute = 0
    hits: list[dict] = []
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        data = carry + chunk
        base = absolute - len(carry)
        for label, needle in patterns:
            pos = data.find(needle)
            while pos >= 0:
                offset = base + pos
                end = offset + len(needle)
                # A match is emitted only in the chunk that completes it.
                if offset >= 0 and end > absolute:
                    left = max(0, pos - context_size)
                    right = min(len(data), pos + len(needle) + context_size)
                    sample = data[left:right]
                    hits.append({
                        "source": source,
                        "offset": offset,
                        "match_type": label,
                        "matched_hex": needle.hex(),
                        "matched_ascii": needle.decode("ascii")
                        if all(32 <= b < 127 for b in needle) else None,
                        "context_hex": sample.hex(),
                        "context_ascii": sample.decode("ascii", "replace"),
                        "context_start_offset": base + left,
                        "context_left_bytes": pos - left,
                        "context_left_complete": offset >= context_size,
                    })
                pos = data.find(needle, pos + 1)
        absolute += len(chunk)
        carry = data[-(context_size + max_len - 1):] if (context_size + max_len - 1) > 0 else b""
    return hits


def scan_path(path: Path, all_patterns: dict[str, list[tuple[str, bytes]]]) -> list[dict]:
    hits = []
    with path.open("rb") as stream:
        for fid, patterns in all_patterns.items():
            hits.extend(scan_stream(stream, str(path), patterns))
    return hits


def scan_zip(path: Path, all_patterns: dict[str, list[tuple[str, bytes]]]) -> list[dict]:
    hits = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            patterns = [(fid, label, needle)
                        for fid, items in all_patterns.items()
                        for label, needle in items]
            with archive.open(info) as stream:
                hits.extend(scan_many(stream, f"{path}!/{info.filename}", patterns))
    return hits


def scan_tar(path: Path, all_patterns: dict[str, list[tuple[str, bytes]]]) -> list[dict]:
    hits = []
    with tarfile.open(path, "r:*") as archive:
        for member in archive:
            if not member.isfile():
                continue
            for fid, patterns in all_patterns.items():
                stream = archive.extractfile(member)
                if stream is None:
                    continue
                tagged = [(fid, label, needle) for label, needle in patterns]
                with stream:
                    hits.extend(scan_many(stream, f"{path}!/{member.name}", tagged))
    return hits


def scan(roots: list[Path], archives: list[Path], fids: list[int]) -> dict:
    by_fid = {f"0x{x:08X}": make_patterns(x) for x in fids}
    hits = []
    scanned_files = 0
    scanned_archives = []
    for root in roots:
        candidates = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
        for path in candidates:
            if path.suffix.lower() in {".zip", ".tar", ".tgz", ".gz", ".ipk"}:
                # Archives are scanned structurally through --archive, not as opaque bytes.
                continue
            try:
                # Open once and scan every FID pattern against the same byte stream.
                with path.open("rb") as stream:
                    scanned_files += 1
                    patterns = [(fid, label, needle)
                                for fid, items in by_fid.items()
                                for label, needle in items]
                    hits.extend(scan_many(stream, str(path), patterns))
            except (OSError, PermissionError):
                continue
    for archive in archives:
        suffix = archive.suffix.lower()
        try:
            if zipfile.is_zipfile(archive):
                hits.extend(scan_zip(archive, by_fid))
                kind = "zip"
            else:
                hits.extend(scan_tar(archive, by_fid))
                kind = "tar"
            scanned_archives.append({"path": str(archive), "kind": kind})
        except (OSError, tarfile.TarError, zipfile.BadZipFile) as exc:
            scanned_archives.append({"path": str(archive), "error": str(exc)})
    return {
        "schema": "mgu22-hmi-fid-registry-hunt-v1",
        "fids": [f"0x{x:08X}" for x in fids],
        "scanned_files": scanned_files,
        "scanned_archives": scanned_archives,
        "hit_count": len(hits),
        "hits": hits,
        "interpretation": (
            "Byte/text occurrence only. Inspect the enclosing record and call "
            "site before treating a hit as a registry definition or resource mapping."
        ),
    }


def scan_many(stream: BinaryIO, source: str,
              patterns: list[tuple[str, str, bytes]],
              context_size: int = CONTEXT,
              chunk_size: int = CHUNK_SIZE) -> list[dict]:
    max_len = max(len(p) for _, _, p in patterns)
    carry = b""
    absolute = 0
    hits = []
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        data = carry + chunk
        base = absolute - len(carry)
        for fid, label, needle in patterns:
            pos = data.find(needle)
            while pos >= 0:
                offset = base + pos
                if offset >= 0 and offset + len(needle) > absolute:
                    left = max(0, pos - context_size)
                    right = min(len(data), pos + len(needle) + context_size)
                    sample = data[left:right]
                    hits.append({
                        "fid": fid, "source": source, "offset": offset,
                        "match_type": label, "matched_hex": needle.hex(),
                        "matched_ascii": needle.decode("ascii")
                        if all(32 <= b < 127 for b in needle) else None,
                        "context_hex": sample.hex(),
                        "context_ascii": sample.decode("ascii", "replace"),
                        "context_start_offset": base + left,
                        "context_left_bytes": pos - left,
                        "context_left_complete": offset >= context_size,
                    })
                pos = data.find(needle, pos + 1)
        absolute += len(chunk)
        carry = data[-(context_size + max_len - 1):] if (context_size + max_len - 1) > 0 else b""
    return hits


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", action="append", type=Path, default=[],
                    help="Filesystem root or individual file; repeatable")
    ap.add_argument("--archive", action="append", type=Path, default=[],
                    help="ZIP or tar archive; repeatable")
    ap.add_argument("--fid", action="append", default=[],
                    help="32-bit FID (hex or decimal); repeatable")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if not (args.root or args.archive):
        ap.error("provide at least one --root or --archive")
    raw_fids = args.fid or DEFAULT_FIDS
    try:
        fids = list(dict.fromkeys(int(value, 0) for value in raw_fids))
        for value in fids:
            if not 0 <= value <= 0xffffffff:
                raise ValueError(f"FID outside uint32 range: {value}")
    except ValueError as exc:
        ap.error(str(exc))
    result = scan(args.root, args.archive, fids)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Scanned {result['scanned_files']:,} files; "
          f"{result['hit_count']:,} candidate occurrences -> {args.out}")


if __name__ == "__main__":
    main()
