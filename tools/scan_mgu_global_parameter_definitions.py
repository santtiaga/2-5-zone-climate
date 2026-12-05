#!/usr/bin/env python3
"""Inventory exact global-parameter occurrences in hydrated MGU HMI assets.

This is a locator, not a semantic protobuf decoder: it reports byte offsets and
nearby printable strings without claiming that a hit is a value definition.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

DEFAULT_KEYS = [
    "MainScene_Width", "MainScene_Height", "MainScene_Depth",
    "Global_BackAreaWidth", "Global_StatusbarHeight",
    "Global_ClimateAreaHeight",
    "Global_Selectionbar_StatusbarBackAreaEnabled",
    "Global_Selectionbar_StatusbarBackAreaPosZ",
    "Global_SelectionBarPanelNavigationTransparency",
    "Global_PanelNavigationTransparency",
    "MenuNavigationArrow_DefaultLeftBorderOffset",
    "ProjectedMode_StatusbarWidth",
    "List_Panel_CornerSizeZ",
    "eParam_SceneDepth",
    "eParam_ClimateWidth",
    "eParam_ClimateHeight",
    "eParam_StatusbarWidth",
    "eParam_StatusbarHeight",
    "eParam_MenuHeight",
    "eParam_MenuLeft",
    "eParam_WidgetWidth",
    "eParam_WidgetHeight", "Global_Statusbar_PanelCorner_Width",
    "Functionbar_Width", "Functionbar_Width_SecondLevel",
    "Functionbar_SecondLevelBar_Width",
    "List_Panel_RightCornerVisible_minSizeX",
    "List_Panel_RightCornerVisible_minSizeZ",
    "List_Panel_LeftCornerVisible_minSizeX",
    "List_Panel_LeftCornerVisible_minSizeZ",
    "eParam_SceneWidth", "eParam_SceneHeight", "eParam_MainWidth",
    "eParam_MainHeight", "eParam_ClimateAreaWidth",
    "eParam_ClimateAreaHeight",
    "SYSTEM_GRAPHIC_SCREEN_WIDTH", "SYSTEM_GRAPHIC_SCREEN_HEIGHT", "SYSTEM_GRAPHIC_SCREEN_VIEWPORT",
    "SYSTEM_GRAPHIC_VEHICLEBUFFER_WIDTH", "SYSTEM_GRAPHIC_VEHICLEBUFFER_HEIGHT",
    "COD_HW_INFO_DISPLAY_RES_WIDTH", "COD_HW_INFO_DISPLAY_RES_HEIGHT",
    "CIDDisplayResolution", "systemproperties",
]

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="hydrated HMI data/ro directory")
    ap.add_argument("--output", required=True)
    ap.add_argument("--keys", nargs="*", default=DEFAULT_KEYS)
    ap.add_argument("--extra-file", nargs="*", default=[], help="additional files outside the scan root")
    args = ap.parse_args()
    root = Path(args.root)
    exts = {".pbw", ".pba", ".pbconst", ".pbr", ".pbvar", ".pbx", ".pbc", ".ptc", ".so", ".0", ".1", ".2", ".3", ".xml", ".json", ".txt", ".ini", ".conf", ".cfg", ".qml", ".res", ".bin", ".dat", ".ids", ".yaml", ".yml", ".properties", ".service"}
    candidates = set(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts)
    candidates.update(Path(p) for p in args.extra_file if Path(p).is_file())
    hits = []
    totals = {"files_scanned": 0, "files_with_hits": 0}
    for path in sorted(candidates):
        if not path.is_file():
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        totals["files_scanned"] += 1
        file_hits = []
        for key in args.keys:
            needle = key.encode("ascii")
            start = 0
            while True:
                pos = data.find(needle, start)
                if pos < 0:
                    break
                lo, hi = max(0, pos - 72), min(len(data), pos + len(needle) + 96)
                context = data[lo:hi]
                printable = re.findall(rb"[ -~]{4,}", context)
                file_hits.append({
                    "key": key,
                    "offset": pos,
                    "context_hex": context.hex(),
                    "nearby_strings": [x.decode("ascii", "replace") for x in printable],
                })
                start = pos + len(needle)
        if file_hits:
            totals["files_with_hits"] += 1
            hits.append({"path": str(path.relative_to(root)) if path.is_relative_to(root) else str(path), "size": len(data), "hits": file_hits})
    out = {
        "note": "Occurrence inventory only; a hit can be a reference, declaration, or literal. Inspect protobuf structure before classifying.",
        "totals": totals, "keys": args.keys, "files": hits,
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(totals, sort_keys=True))
    for item in hits:
        print(item["path"] + ": " + ", ".join(sorted({h["key"] for h in item["hits"]})))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
