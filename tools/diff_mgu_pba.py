#!/usr/bin/env python3
"""Structurally diff two BMW MGU22 PBA compositions.

The report compares decoded component instances, child widget names,
parameter mappings and authored overrides. It does not infer visual or
runtime equivalence from matching names.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

PARSER_PATH = Path(__file__).with_name("inspect_mgu_pba_instances.py")
SPEC = importlib.util.spec_from_file_location("inspect_mgu_pba_instances", PARSER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Cannot load PBA parser at {PARSER_PATH}")
PARSER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PARSER)


def _identity_items(items: list[dict[str, Any]], key: str, prefix: str):
    """Give repeated names stable occurrence identities without collapsing them."""
    counts: defaultdict[str, int] = defaultdict(int)
    out = {}
    for index, item in enumerate(items):
        name = item.get(key)
        base = str(name) if name else f"<unnamed:{index}>"
        ordinal = counts[base]
        counts[base] += 1
        out[f"{base}#{ordinal}"] = item
    return out


def _stable(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _multiset_delta(left: list[Any], right: list[Any]) -> dict[str, list[Any]]:
    """Compare repeated records independent of ordering, preserving duplicates."""
    remaining = list(right)
    removed = []
    for item in left:
        token = _stable(item)
        match = next((i for i, candidate in enumerate(remaining)
                      if _stable(candidate) == token), None)
        if match is None:
            removed.append(item)
        else:
            remaining.pop(match)
    return {"removed": removed, "added": remaining}


def _child_view(child: dict[str, Any]) -> dict[str, Any]:
    return {
        "widget_name": child.get("widget_name"),
        "parameter_mappings": child.get("parameter_mappings", []),
        "authored_overrides": child.get("authored_overrides", []),
    }


def _compare_component(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    left_children = _identity_items(left.get("children", []), "widget_name", "child")
    right_children = _identity_items(right.get("children", []), "widget_name", "child")
    added = sorted(right_children.keys() - left_children.keys())
    removed = sorted(left_children.keys() - right_children.keys())
    changed = []
    for identity in sorted(left_children.keys() & right_children.keys()):
        a, b = left_children[identity], right_children[identity]
        av, bv = _child_view(a), _child_view(b)
        if av == bv:
            continue
        mappings = _multiset_delta(av["parameter_mappings"], bv["parameter_mappings"])
        overrides = _multiset_delta(av["authored_overrides"], bv["authored_overrides"])
        changed.append({
            "identity": identity,
            "parameter_mappings": mappings,
            "authored_overrides": overrides,
            "other_changes": {
                "before": av["widget_name"],
                "after": bv["widget_name"],
            } if av["widget_name"] != bv["widget_name"] else None,
        })
    left_order = list(left_children.keys())
    right_order = list(right_children.keys())
    order_change = None if left_order == right_order else {
        "before": left_order,
        "after": right_order,
    }
    return {
        "child_order_change": order_change,
        "added_children": [
            {"identity": key, **_child_view(right_children[key])} for key in added
        ],
        "removed_children": [
            {"identity": key, **_child_view(left_children[key])} for key in removed
        ],
        "changed_children": changed,
    }


def diff_pba(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Compare two parser outputs and return a deterministic structural diff."""
    left_components = _identity_items(left.get("components", []), "instance_name", "component")
    right_components = _identity_items(right.get("components", []), "instance_name", "component")
    added = sorted(right_components.keys() - left_components.keys())
    removed = sorted(left_components.keys() - right_components.keys())
    modified = []
    for identity in sorted(left_components.keys() & right_components.keys()):
        delta = _compare_component(left_components[identity], right_components[identity])
        if any(delta.values()):
            modified.append({"identity": identity, **delta})

    root_inputs = _multiset_delta(left.get("root_inputs", []), right.get("root_inputs", []))
    left_component_order = list(left_components.keys())
    right_component_order = list(right_components.keys())
    component_order_changed = left_component_order != right_component_order
    child_order_changes = [
        {"component_identity": item["identity"], **item["child_order_change"]}
        for item in modified if item["child_order_change"] is not None
    ]
    return {
        "left": {"source": left.get("source"), "pba_name": left.get("pba_name")},
        "right": {"source": right.get("source"), "pba_name": right.get("pba_name")},
        "component_instances": {
            "added": [
                {"identity": key, **right_components[key]} for key in added
            ],
            "removed": [
                {"identity": key, **left_components[key]} for key in removed
            ],
            "modified": modified,
        },
        "root_inputs": root_inputs,
        "ordering": {
            "component_instances": {
                "changed": component_order_changed,
                "before": left_component_order,
                "after": right_component_order,
            },
            "child_widgets": child_order_changes,
        },
        "summary": {
            "component_order_changed": component_order_changed,
            "child_order_changes": len(child_order_changes),
            "added_components": len(added),
            "removed_components": len(removed),
            "modified_components": len(modified),
            "added_children": sum(len(x["added_children"]) for x in modified),
            "removed_children": sum(len(x["removed_children"]) for x in modified),
            "changed_children": sum(len(x["changed_children"]) for x in modified),
            "added_parameter_mappings": sum(
                len(c["parameter_mappings"]["added"])
                for x in modified for c in x["changed_children"]
            ),
            "removed_parameter_mappings": sum(
                len(c["parameter_mappings"]["removed"])
                for x in modified for c in x["changed_children"]
            ),
            "added_overrides": sum(
                len(c["authored_overrides"]["added"])
                for x in modified for c in x["changed_children"]
            ),
            "removed_overrides": sum(
                len(c["authored_overrides"]["removed"])
                for x in modified for c in x["changed_children"]
            ),
        },
        "limitations": [
            "Matching is structural and name-based; matching names do not prove runtime or visual equivalence.",
            "Unparsed protobuf fields are not compared because the current PBA parser does not expose their semantics.",
            "Resource FIDs inside decoded authored overrides are compared as observed values, not resolved to RAMSES payloads.",
            "Serialized component/child ordering differences are reported as structural observations; they are not interpreted as draw order, z-order or runtime execution order.",
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("left", type=Path, help="baseline PBA")
    ap.add_argument("right", type=Path, help="comparison PBA")
    ap.add_argument("--json", type=Path, help="write full JSON diff")
    args = ap.parse_args()
    left = PARSER.parse_pba(args.left)
    right = PARSER.parse_pba(args.right)
    result = diff_pba(left, right)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(rendered + "\n", encoding="utf-8")
    print(f"{left.get('pba_name')} -> {right.get('pba_name')}")
    for key, value in result["summary"].items():
        print(f"  {key}: {value}")
    if not args.json:
        print(rendered)


if __name__ == "__main__":
    main()
