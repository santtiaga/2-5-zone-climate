#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Collect system-wide BMW MGU22/ID8 HMI rendering resources.

Unlike the earlier climate collector, this tool is not scoped to climate keywords.
It preserves the complete HMI tree and ID8 assetDB, plus likely global theme/color
services, font resources, UI descriptors and referenced visual dependencies.

Usage:
  python3 collect_mgu22_global_hmi.py /path/to/extracted_mgu22 --out mgu22_global_hmi.zip

The source filesystem is read-only. A manifest records source-relative paths,
selection reasons, sizes and SHA-256 hashes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from collections import deque

VISUAL_EXTS = {
    ".pbw", ".pbvar", ".pbx", ".pba", ".png", ".jpg", ".jpeg", ".webp",
    ".svg", ".dds", ".bmp", ".gif", ".ttf", ".otf", ".woff", ".woff2",
    ".qml", ".js", ".css", ".qss", ".json", ".xml", ".ini", ".cfg", ".txt",
    ".bin", ".dat", ".shader", ".glsl", ".res", ".ids", ".zip",
}
DESCRIPTOR_NAMES = {
    "application.xml", "application.json", "manifest.xml", "manifest.json",
    "uidescription.json", "ui_description.json", "rhmi.xml", "rhmi.json",
    "app.xml", "app.json", "resources.xml", "resources.json",
}
GLOBAL_TOKENS = (
    "uitheme", "hmicolor", "colorregistry", "color_registry",
    "theme", "palette", "fontconfig", "hmicontext", "hmimenusettings",
)
REF_RE = re.compile(
    rb"(?i)(?:[A-Za-z0-9_./-]{1,220}\.(?:pbw|pbvar|pbx|pba|png|jpe?g|webp|svg|dds|bmp|gif|ttf|otf|woff2?|qml|js|css|qss|json|xml|ini|cfg|txt|bin|dat|glsl|res|ids))"
)

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()

def under(parts: tuple[str, ...], token: str) -> bool:
    token = token.lower()
    return any(token in p.lower() for p in parts)

def extract_refs(data: bytes) -> set[str]:
    blobs = [data]
    for enc in ("utf-16le", "utf-16be"):
        try:
            blobs.append(data.decode(enc, errors="ignore").encode("utf-8", errors="ignore"))
        except Exception:
            pass
    out = set()
    for blob in blobs:
        for match in REF_RE.finditer(blob):
            value = match.group(0).decode("ascii", errors="ignore").replace("\\", "/")
            out.add(value)
    return out

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="Root of the extracted MGU22 filesystem")
    ap.add_argument("--out", default="mgu22_global_hmi.zip")
    ap.add_argument("--max-scan-mb", type=int, default=64)
    ap.add_argument("--no-full-hmi", action="store_true",
                    help="Do not include the complete /usr/share/hmi tree")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"ERROR: root is not a directory: {root}")
    max_scan = args.max_scan_mb * 1024 * 1024

    files: list[Path] = []
    for base, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in {"proc", "sys", "dev", "run", "tmp", ".git", "node_modules"}]
        for name in names:
            p = Path(base) / name
            try:
                if p.is_file() and not p.is_symlink() and p.resolve() != out:
                    files.append(p)
            except OSError:
                continue

    selected: dict[Path, set[str]] = {}
    def add(p: Path, reason: str) -> None:
        selected.setdefault(p, set()).add(reason)

    # Full HMI tree and full ID8 asset database: this is intentionally not
    # filtered by applet or climate terminology.
    for p in files:
        parts = p.parts
        low = "/".join(x.lower() for x in parts)
        if not args.no_full_hmi and "/usr/share/hmi/" in low:
            add(p, "complete shared HMI filesystem tree")
        if "/assetdb/" in low and "id8" in low:
            add(p, "complete ID8 assetDB, all applet/component families")

    # Global services and font infrastructure, regardless of filesystem root.
    for p in files:
        low = "/".join(x.lower() for x in p.parts)
        name = p.name.lower()
        if any(token in low for token in GLOBAL_TOKENS):
            add(p, "global theme/color/font/context service or resource")
        if p.suffix.lower() in {".ttf", ".otf", ".woff", ".woff2"}:
            add(p, "system-wide font resource")
        if name in DESCRIPTOR_NAMES and ("hmi" in low or "id8" in low or "application" in low):
            add(p, "HMI application/resource manifest")

    # Include text descriptors whose contents mention global theme/color concepts.
    for p in files:
        if p.suffix.lower() not in {".xml", ".json", ".ini", ".cfg", ".qml", ".js", ".css", ".qss", ".txt"}:
            continue
        low = "/".join(x.lower() for x in p.parts)
        if not ("hmi" in low or "id8" in low or "application" in low or "usr/share" in low):
            continue
        try:
            if p.stat().st_size > max_scan:
                continue
            data = p.read_bytes()
        except OSError:
            continue
        if any(t.encode() in data.lower() for t in GLOBAL_TOKENS):
            add(p, "descriptor content references global theme/color/font/context")

    # Resolve resource references from all selected PBW/PBA/PBX descriptors.
    by_rel = {rel(p, root).lower(): p for p in files}
    by_name: dict[str, list[Path]] = {}
    for p in files:
        by_name.setdefault(p.name.lower(), []).append(p)
    queue = deque()
    for p in list(selected):
        if p.suffix.lower() in {".pbw", ".pbvar", ".pbx", ".pba"}:
            try:
                if p.stat().st_size <= max_scan:
                    queue.append((p, p.read_bytes(), 0))
            except OSError:
                pass

    visited = set()
    while queue:
        source, data, depth = queue.popleft()
        if source in visited or depth > 3:
            continue
        visited.add(source)
        for ref in extract_refs(data):
            key = ref.lstrip("./").lower()
            target = by_rel.get(key)
            candidates = [target] if target else by_name.get(Path(ref).name.lower(), [])
            for candidate in candidates[:20]:
                if candidate is None:
                    continue
                add(candidate, f"referenced by {rel(source, root)}")
                if candidate.suffix.lower() in {".pbw", ".pbvar", ".pbx", ".pba", ".xml", ".json", ".qml", ".js"}:
                    try:
                        if candidate.stat().st_size <= max_scan:
                            queue.append((candidate, candidate.read_bytes(), depth + 1))
                    except OSError:
                        pass

    # Include visual siblings of selected HMI packages (bitmap payloads, ID maps,
    # effect/curve companions) without pulling unrelated large sibling archives.
    for p in list(selected):
        low = "/".join(x.lower() for x in p.parts)
        if "hmi" not in low and "id8" not in low:
            continue
        try:
            siblings = list(p.parent.iterdir())
        except OSError:
            continue
        for sib in siblings:
            try:
                if sib.is_file() and not sib.is_symlink() and sib.suffix.lower() in VISUAL_EXTS:
                    if sib.stat().st_size <= 32 * 1024 * 1024 or sib.suffix.lower() in {".pbw", ".pbvar", ".pbx"}:
                        add(sib, f"visual companion beside {rel(p, root)}")
            except OSError:
                pass

    manifest = {
        "collector": "collect_mgu22_global_hmi.py",
        "scope": "system-wide HMI/ID8/theme/color/font resources; not climate-filtered",
        "source_root": str(root),
        "file_count": len(selected),
        "files": [],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as zf:
        for i, (p, reasons) in enumerate(sorted(selected.items(), key=lambda item: rel(item[0], root))):
            try:
                size = p.stat().st_size
                digest = sha256_file(p)
                zf.write(p, arcname="mgu22_filesystem/" + rel(p, root))
                total += size
                manifest["files"].append({
                    "path": rel(p, root), "size": size, "sha256": digest,
                    "reasons": sorted(reasons),
                })
            except OSError as exc:
                manifest["files"].append({"path": rel(p, root), "error": str(exc)})
            if (i + 1) % 500 == 0:
                print(f"Added {i + 1:,}/{len(selected):,} files", flush=True)
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"Selected: {len(selected):,} files")
    print(f"Uncompressed size: {total / (1024**3):.2f} GiB")
    print(f"Output: {out}")

if __name__ == "__main__":
    main()
