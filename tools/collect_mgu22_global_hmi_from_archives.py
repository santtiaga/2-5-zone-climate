#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Collect global MGU22 HMI resources directly from filesystem ZIP archives.

This avoids unpacking the complete ivi_fs/ext_fs/ROOT_rootfs images. It is
intentionally broad: the full shared HMI tree and every ID8 assetDB member are
preserved, together with global theme/color/context/font services and package
metadata. Archive members are copied byte-for-byte and SHA-256 indexed.

Usage:
  python3 collect_mgu22_global_hmi_from_archives.py \
    /path/ivi_fs.zip /path/ext_fs.zip /path/ROOT_rootfs.zip \
    --out mgu22_global_hmi.zip
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import PurePosixPath

GLOBAL_TOKENS = (
    "uitheme", "hmicolor", "colorregistry", "color_registry",
    "theme", "palette", "fontconfig", "hmicontext", "hmimenusettings",
)
DESCRIPTOR_NAMES = {
    "application.xml", "application.json", "manifest.xml", "manifest.json",
    "uidescription.json", "ui_description.json", "rhmi.xml", "rhmi.json",
    "app.xml", "app.json", "resources.xml", "resources.json",
}
PACKAGE_SUFFIXES = {".control", ".list", ".service", ".socket", ".target",
                    ".conf", ".json", ".xml", ".ini", ".cfg"}
FONT_SUFFIXES = {".ttf", ".otf", ".woff", ".woff2", ".ttc", ".otc"}

def classify(name: str) -> set[str]:
    n = "/" + name.replace("\\", "/").lstrip("/").lower()
    base = PurePosixPath(name).name.lower()
    reasons: set[str] = set()
    if re.search(r"/usr/share/hmi/", n):
        reasons.add("complete shared /usr/share/hmi tree")
    if "/assetdb/" in n and "id8" in n:
        reasons.add("complete ID8 assetDB")
    if any(token in n for token in GLOBAL_TOKENS):
        reasons.add("global theme/color/context/font infrastructure")
    if PurePosixPath(name).suffix.lower() in FONT_SUFFIXES:
        reasons.add("system font resource")
    if base in DESCRIPTOR_NAMES:
        reasons.add("application/HMI descriptor")
    if ("/opkg/" in n or "/var/lib/opkg/" in n or
            "/usr/lib/opkg/" in n) and PurePosixPath(name).suffix.lower() in PACKAGE_SUFFIXES:
        reasons.add("package/service metadata")
    # Keep service unit and deployment metadata even when not named after a
    # known service, provided it lives in the standard system locations.
    if ("/systemd/" in n or "/dbus-1/" in n or "/someip/" in n or
            "/commonapi/" in n) and PurePosixPath(name).suffix.lower() in PACKAGE_SUFFIXES:
        reasons.add("service/deployment metadata")
    return reasons

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("archives", nargs="+", help="ivi_fs.zip, ext_fs.zip, ROOT_rootfs.zip")
    ap.add_argument("--out", default="mgu22_global_hmi.zip")
    ap.add_argument("--max-global-mb", type=int, default=128,
                    help="maximum size for a single global-token candidate; complete HMI/assetDB are not capped")
    args = ap.parse_args()
    out = args.out
    cap = args.max_global_mb * 1024 * 1024
    selected: dict[tuple[int, str], set[str]] = {}
    zips: list[zipfile.ZipFile] = []
    try:
        for ai, archive in enumerate(args.archives):
            try:
                zf = zipfile.ZipFile(archive, "r")
                bad = zf.testzip()
                if bad:
                    raise RuntimeError(f"CRC error in {archive}: {bad}")
                zips.append(zf)
            except Exception as exc:
                sys.exit(f"ERROR opening {archive}: {exc}")
            for info in zf.infolist():
                if info.is_dir():
                    continue
                reasons = classify(info.filename)
                if not reasons:
                    continue
                full_hmi = any("complete shared" in x or "complete ID8" in x for x in reasons)
                if info.file_size > cap and not full_hmi:
                    reasons = {x for x in reasons if x in {"system font resource", "application/HMI descriptor"}}
                if reasons:
                    selected[(ai, info.filename)] = reasons

        manifest = {
            "collector": "collect_mgu22_global_hmi_from_archives.py",
            "scope": "system-wide MGU22 shared HMI, ID8 assetDB and global service metadata; not climate-filtered",
            "source_archives": args.archives,
            "member_count": len(selected),
            "members": [],
        }
        total = 0
        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=3, allowZip64=True) as dst:
            for i, ((ai, member), reasons) in enumerate(sorted(selected.items())):
                src = zips[ai]
                try:
                    data = src.read(member)
                    digest = hashlib.sha256(data).hexdigest()
                    arcname = f"source_{ai}/{member}"
                    dst.writestr(arcname, data)
                    total += len(data)
                    manifest["members"].append({
                        "source_archive": args.archives[ai],
                        "member": member, "output_path": arcname,
                        "size": len(data), "sha256": digest,
                        "reasons": sorted(reasons),
                    })
                except Exception as exc:
                    manifest["members"].append({
                        "source_archive": args.archives[ai], "member": member,
                        "error": str(exc),
                    })
                if (i + 1) % 500 == 0:
                    print(f"Copied {i + 1:,}/{len(selected):,} members", flush=True)
            dst.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        print(f"Selected: {len(selected):,} members")
        print(f"Uncompressed size: {total / (1024**3):.2f} GiB")
        print(f"Output: {out}")
    finally:
        for zf in zips:
            zf.close()

if __name__ == "__main__":
    main()
