#!/usr/bin/env python3
"""Find byte-level occurrences of an observed PBA fixed64 resource-reference candidate.

This is a corpus scanner, not an identifier resolver. It searches raw files and
ZIP members for the full uint64, its low/high uint32 projections, and textual
hex spellings. Hits are evidence for follow-up, never proof of a semantic join.
"""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path
from typing import BinaryIO


def patterns(value: int) -> list[tuple[str, bytes]]:
    low = value & 0xffffffff
    high = (value >> 32) & 0xffffffff
    candidates = [
        ("uint64_le", value.to_bytes(8, "little")),
        ("uint64_be", value.to_bytes(8, "big")),
        ("low32_le", low.to_bytes(4, "little")),
        ("low32_be", low.to_bytes(4, "big")),
        ( "hex_upper", f"0x{low:08X}".encode("ascii")),
        ( "hex_lower", f"0x{low:08x}".encode("ascii")),
        ( "hex_bare_upper", f"{low:08X}".encode("ascii")),
    ]
    if high:
        candidates.extend([
            ("high32_le", high.to_bytes(4, "little")),
            ("high32_be", high.to_bytes(4, "big")),
        ])
    # Avoid duplicate byte patterns but retain the first, most specific label.
    seen, out = set(), []
    for label, needle in candidates:
        if needle not in seen:
            seen.add(needle)
            out.append((label, needle))
    return out


def scan_stream(stream: BinaryIO, needles: list[tuple[str, bytes]],
                source: str, chunk_size: int = 1024 * 1024) -> list[dict]:
    max_len = max(len(needle) for _, needle in needles)
    carry = b""
    absolute = 0
    hits = []
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        data = carry + chunk
        base = absolute - len(carry)
        for label, needle in needles:
            pos = data.find(needle)
            while pos >= 0:
                offset = base + pos
                # Only report matches that consume at least one byte from the
                # newly read chunk; this avoids duplicate hits wholly in carry.
                if offset >= 0 and offset + len(needle) > absolute:
                    hits.append({
                        "source": source,
                        "offset": offset,
                        "match_type": label,
                        "matched_hex": needle.hex(),
                        "matched_ascii": needle.decode("ascii", "replace")
                        if all(32 <= b < 127 for b in needle) else None,
                    })
                pos = data.find(needle, pos + 1)
        absolute += len(chunk)
        carry = data[-(max_len - 1):] if max_len > 1 else b""
    return hits


def scan_file(path: Path, needles: list[tuple[str, bytes]]) -> list[dict]:
    with path.open("rb") as stream:
        return scan_stream(stream, needles, str(path))


def scan_zip(path: Path, needles: list[tuple[str, bytes]]) -> list[dict]:
    hits = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            with archive.open(info) as stream:
                hits.extend(scan_stream(stream, needles, f"{path}!/{info.filename}"))
    return hits


def scan(value: int, roots: list[Path], archives: list[Path]) -> dict:
    needles = patterns(value)
    hits = []
    for root in roots:
        if root.is_file():
            hits.extend(scan_file(root, needles))
        elif root.is_dir():
            for path in sorted(p for p in root.rglob("*") if p.is_file()):
                hits.extend(scan_file(path, needles))
    for archive in archives:
        hits.extend(scan_zip(archive, needles))
    return {
        "schema": "mgu22-fixed64-reference-scan-v1",
        "query": {
            "uint64": f"0x{value:016X}",
            "low32_candidate": f"0x{value & 0xffffffff:08X}",
            "high32": f"0x{(value >> 32) & 0xffffffff:08X}",
        },
        "patterns": [{"label": label, "hex": needle.hex()} for label, needle in needles],
        "hit_count": len(hits),
        "hits": hits,
        "interpretation": (
            "Occurrence matches only. Low/high 32-bit matches are especially prone "
            "to collisions; confirm the enclosing structure and reference direction "
            "before assigning a resource identity."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--value", required=True,
                        help="Observed uint64 value, decimal or 0x-prefixed")
    parser.add_argument("--root", action="append", type=Path, default=[],
                        help="File or directory to scan; repeatable")
    parser.add_argument("--archive", action="append", type=Path, default=[],
                        help="ZIP archive to scan without extracting; repeatable")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    value = int(args.value, 0)
    if value < 0 or value > 0xffffffffffffffff:
        parser.error("--value must fit uint64")
    if not (args.root or args.archive):
        parser.error("provide at least one --root or --archive")
    result = scan(value, args.root, args.archive)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Found {result['hit_count']} byte-level candidate occurrences -> {args.out}")


if __name__ == "__main__":
    main()
