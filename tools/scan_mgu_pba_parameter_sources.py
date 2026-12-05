#!/usr/bin/env python3
"""Parse all hydrated applet PBAs and inventory parameter providers.

Uses the observed PBA wire parser; preserves authored override candidates and
reports parser failures rather than silently treating unsupported PBAs as empty.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inspect_mgu_pba_instances import parse_pba  # noqa: E402

TERMS = (
    "MainScene", "Global_", "Statusbar", "Climate", "Selectionbar",
    "Functionbar", "PanelBackground", "MenuBar", "BackArea", "Scene",
)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    results = []
    failures = []
    totals = {"files_seen": 0, "parsed": 0, "parse_failures": 0, "candidate_files": 0}
    for path in sorted(args.root.rglob("*.pba")):
        if not path.is_file():
            continue
        totals["files_seen"] += 1
        try:
            data = parse_pba(path)
        except Exception as exc:
            totals["parse_failures"] += 1
            failures.append({"path": str(path.relative_to(args.root)), "error": str(exc)})
            continue
        totals["parsed"] += 1
        components = []
        searchable = [str(data.get("pba_name") or "")]
        for comp in data.get("components", []):
            children = []
            for child in comp.get("children", []):
                widget = child.get("widget_name")
                searchable.append(str(widget or ""))
                overrides = child.get("authored_overrides", [])
                searchable.extend(str(x.get("name") or "") for x in overrides)
                children.append({
                    "widget_name": widget,
                    "parameter_mappings": child.get("parameter_mappings", []),
                    "authored_overrides": overrides,
                })
            components.append({"instance_name": comp.get("instance_name"), "children": children})
        root_inputs = data.get("root_inputs", [])
        searchable.extend(str(x) for x in root_inputs)
        haystack = " ".join(searchable)
        relevant = bool(root_inputs) or any(term.lower() in haystack.lower() for term in TERMS)
        if relevant:
            totals["candidate_files"] += 1
            results.append({
                "path": str(path.relative_to(args.root)),
                "pba_name": data.get("pba_name"),
                "record_count": data.get("record_count"),
                "root_inputs": root_inputs,
                "components": components,
            })
    out = {
        "note": "Observed PBA subset parser. Root inputs and authored overrides are recorded; unknown fields are not inferred.",
        "totals": totals,
        "candidate_files": results,
        "parse_failures": failures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(totals, sort_keys=True))
    for item in results:
        print(item["path"], "=>", item["pba_name"], "inputs=", item["root_inputs"])
    if failures:
        print("PARSE_FAILURES")
        for item in failures:
            print(item["path"], ":", item["error"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
