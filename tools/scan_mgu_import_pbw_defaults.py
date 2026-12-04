#!/usr/bin/env python3
"""Classify target parameter names by Import PBW section (defaults vs logic).

Observed field 21 is the parameter-default section and field 22 is logic.
The report preserves exact section/path context; it does not infer a value
unless a scalar is explicitly present in the same decoded default record.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from inspect_mgu_pbw_import_graph import fields, decode

TARGETS = {
    "MainScene_Width", "MainScene_Height", "MainScene_Depth",
    "Global_BackAreaWidth", "Global_StatusbarHeight",
    "Global_ClimateAreaHeight", "Functionbar_Width",
    "Functionbar_Width_SecondLevel", "Functionbar_SecondLevelBar_Width",
    "List_Panel_RightCornerVisible_minSizeX",
    "List_Panel_RightCornerVisible_minSizeZ",
    "List_Panel_LeftCornerVisible_minSizeX",
    "List_Panel_LeftCornerVisible_minSizeZ",
}

def collect_text(obj, path=""):
    out = []
    if isinstance(obj, dict):
        if isinstance(obj.get("text"), str) and obj["text"] in TARGETS:
            out.append((obj["text"], path, obj))
        for i, value in enumerate(obj.get("message", []) if isinstance(obj.get("message"), list) else []):
            out.extend(collect_text(value, f"{path}/message[{i}]"))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            out.extend(collect_text(value, f"{path}[{i}]"))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    result = {"files_scanned": 0, "import_files": 0, "defaults_hits": [],
              "logic_hits": [], "other_section_hits": [], "parse_errors": []}
    for path in sorted(root.rglob("*.pbw")):
        if not path.is_file():
            continue
        raw = path.read_bytes()
        if raw.startswith(b"version https://git-lfs.github.com/spec"):
            continue
        result["files_scanned"] += 1
        try:
            top = list(fields(raw))
            containers = [value for number, wire, value in top if number == 2 and wire == 2]
            if not containers:
                continue
            result["import_files"] += 1
            for ci, container in enumerate(containers):
                for number, wire, payload in fields(container):
                    if wire != 2:
                        continue
                    decoded = decode(payload)
                    hits = collect_text(decoded, f"container[{ci}]/field[{number}]")
                    for key, node_path, record in hits:
                        item = {"path": str(path.relative_to(root)), "key": key,
                                "section_field": number, "decoded_path": node_path,
                                "record": record}
                        if number == 21:
                            result["defaults_hits"].append(item)
                        elif number == 22:
                            result["logic_hits"].append(item)
                        else:
                            result["other_section_hits"].append(item)
        except Exception as exc:
            result["parse_errors"].append({"path": str(path.relative_to(root)), "error": str(exc)[:180]})
    result["summary"] = {
        "files_scanned": result["files_scanned"],
        "import_files": result["import_files"],
        "defaults_hits": len(result["defaults_hits"]),
        "logic_hits": len(result["logic_hits"]),
        "other_section_hits": len(result["other_section_hits"]),
        "parse_errors": len(result["parse_errors"]),
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], sort_keys=True))

if __name__ == "__main__":
    main()
