#!/usr/bin/env python3
"""Find declarations/outputs and references for selected global names in PBW graphs.

Uses the conservative structural parser from inspect_mgu_pbw_logic_graph.py.
This is an inventory: output-name matches are candidate providers, not proof of
runtime assignment unless their input graph is also inspected.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from inspect_mgu_pbw_logic_graph import parse_pbw

DEFAULT_KEYS = {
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
}

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    result = {"files_scanned": 0, "files_parsed": 0, "parse_errors": [],
              "output_name_candidates": [], "references": []}
    for path in sorted(root.rglob("*.pbw")):
        if not path.is_file():
            continue
        try:
            data = path.read_bytes()
            if data.startswith(b"version https://git-lfs.github.com/spec"):
                continue
            result["files_scanned"] += 1
            graph = parse_pbw(path)
            result["files_parsed"] += 1
        except Exception as exc:
            result["parse_errors"].append({"path": str(path.relative_to(root)), "error": str(exc)[:180]})
            continue
        rel = str(path.relative_to(root))
        for node in graph.get("nodes", []):
            name = node.get("output_name")
            if name in DEFAULT_KEYS or (isinstance(name, str) and
                    (name.startswith("Global_") or name.startswith("MainScene_") or name.startswith("Functionbar_"))):
                result["output_name_candidates"].append({
                    "path": rel, "node_index": node.get("index"),
                    "output_name": name, "node_type_id": node.get("node_type_id"),
                    "inputs": node.get("inputs", []),
                })
            for input_index, inp in enumerate(node.get("inputs", [])):
                if inp.get("kind") == "reference" and inp.get("source") in DEFAULT_KEYS:
                    result["references"].append({
                        "path": rel, "node_index": node.get("index"),
                        "output_name": name, "input_index": input_index,
                        "source": inp.get("source"), "link_flags": inp.get("link_flags", []),
                    })
    result["summary"] = {
        "candidate_output_names": len(result["output_name_candidates"]),
        "references": len(result["references"]),
        "parse_errors": len(result["parse_errors"]),
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], sort_keys=True))
    for item in result["output_name_candidates"]:
        print("OUTPUT", item["path"], item["output_name"], "node", item["node_index"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
