#!/usr/bin/env python3
"""Find ELF candidates for the native car_climate HMI applet.

Scans a directory tree and ZIP archives without unpacking complete archives.
Only ELF shared objects/executables are inspected. Matches are copied to an
output directory and recorded with source path, size, SHA-256 and matched token.

Usage:
  python3 tools/find_climate_applet_plugin.py /path/to/mgu/filesystem \
    --output ~/Desktop/MGU_climate_applet_candidates

Python standard library only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import sys
import zipfile
from pathlib import Path, PurePosixPath

TOKENS = (
    b"ClimateAppletServices", b"ClimateApplet",
    b"CClimateAppletVariantClient", b"CarClimatePublish",
    b"CAppletDeveloperSidPublish205", b"ClimatePluginBundle",
    b"car::climate::", b"car_climate",
)
ELF = b"\x7fELF"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_binary_name(name: str) -> bool:
    name = PurePosixPath(name.replace("\\", "/")).name.lower()
    return ".so" in name or name.endswith((".elf", ".bin"))


def safe_path(key: str, member: str) -> Path:
    prefix = hashlib.sha256(key.encode("utf-8", "replace")).hexdigest()[:10]
    parts = [p for p in PurePosixPath(member.replace("\\", "/")).parts
             if p not in ("", ".", "..", "/")]
    return Path(prefix, *parts) if parts else Path(prefix, "candidate.elf")


def record(data: bytes, kind: str, source: str, member: str,
           found: list[str], output: Path, rows: list[dict]) -> None:
    key = f"{kind}:{source}!/{member}"
    dest = output / safe_path(key, member)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    rows.append({
        "source_type": kind, "source": source, "member": member,
        "saved_as": str(dest), "size_bytes": len(data),
        "sha256": sha(data), "matched_tokens": found,
    })
    print(f"[MATCH] {source}!/{member} ({len(data):,} bytes): {', '.join(found)}")


def inspect(data: bytes, kind: str, source: str, member: str,
            output: Path, rows: list[dict]) -> None:
    if not data.startswith(ELF):
        return
    found = [t.decode("ascii") for t in TOKENS if t in data]
    if found:
        record(data, kind, source, member, found, output, rows)


def scan_zip(path: Path, output: Path, rows: list[dict]) -> None:
    try:
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                if info.is_dir() or not is_binary_name(info.filename):
                    continue
                try:
                    inspect(z.read(info), "zip", str(path), info.filename, output, rows)
                except Exception as exc:
                    print(f"[WARN] {path}!/{info.filename}: {exc}", file=sys.stderr)
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"[WARN] {path}: {exc}", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("search_root", type=Path)
    ap.add_argument("--output", type=Path,
                    default=Path.home() / "Desktop" / "MGU_climate_applet_candidates")
    args = ap.parse_args()
    root = args.search_root.expanduser().resolve()
    output = args.output.expanduser().resolve()
    if not root.is_dir():
        ap.error(f"Not a directory: {root}")
    output.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    for current, dirs, files in os.walk(root):
        base = Path(current)
        dirs[:] = [d for d in dirs if (base / d).resolve() != output
                   and output not in (base / d).resolve().parents]
        for name in files:
            path = base / name
            try:
                if output == path.resolve() or output in path.resolve().parents:
                    continue
                if path.suffix.lower() == ".zip":
                    scan_zip(path, output, rows)
                elif is_binary_name(name):
                    data = path.read_bytes()
                    inspect(data, "filesystem", str(root),
                            str(path.relative_to(root)), output, rows)
            except OSError as exc:
                print(f"[WARN] {path}: {exc}", file=sys.stderr)
    manifest = {
        "search_root": str(root), "matches": rows,
        "tokens": [t.decode("ascii") for t in TOKENS],
        "caveat": "A token hit is a candidate, not proof of plugin ABI or applet role.",
    }
    target = output / "manifest.json"
    target.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"Candidates: {len(rows)}; manifest: {target}")
    if not rows:
        print("No matching ELF found; identifiers may differ or plugin may be statically linked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
