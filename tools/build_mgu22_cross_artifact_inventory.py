#!/usr/bin/env python3
"""Build a cautious cross-artifact inventory from decoded MGU22 JSON exports.

Inputs are JSON emitted by inspect_mgu_pba_instances.py,
inspect_mgu_pbw_logic_graph.py and decode_ramses_27_bitmaps.py.
Only exact PBA-child-name ↔ PBW-source-stem matches are emitted as candidate
edges. PBA 32-bit FIDs, PBW node/port IDs and RAMSES 128-bit hashes remain in
separate namespaces; no numeric or substring joins are attempted.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def normalized_name(value: str | None) -> str | None:
    if not value:
        return None
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def pba_records(document: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    widgets, fids = [], []
    source = document.get("source")
    for component_index, component in enumerate(document.get("components", [])):
        for child_index, child in enumerate(component.get("children", [])):
            widget_name = child.get("widget_name")
            widgets.append({
                "pba_source": source,
                "pba_name": document.get("pba_name"),
                "component_index": component_index,
                "component_instance": component.get("instance_name"),
                "child_index": child_index,
                "widget_name": widget_name,
                "parameter_mappings": child.get("parameter_mappings", []),
            })
            for override in child.get("authored_overrides", []):
                for fid in override.get("resource_fids", []):
                    fids.append({
                        "pba_source": source,
                        "pba_name": document.get("pba_name"),
                        "component_instance": component.get("instance_name"),
                        "widget_name": widget_name,
                        "parameter": override.get("name"),
                        "fid_low32_candidate": fid.get("low32_candidate", fid.get("fid")),
                        "uint64_le": fid.get("uint64_le"),
                        "high32": fid.get("high32"),
                        "field_path": fid.get("field_path"),
                        "wrapper_field": fid.get("wrapper_field"),
                        "raw_hex": fid.get("raw_hex"),
                        "interpretation": fid.get("interpretation", "legacy_low32_projection_unverified"),
                        "namespace": "pba_observed_fixed64_reference",
                    })
    return widgets, fids


def pbw_records(document: dict[str, Any]) -> dict[str, Any]:
    source = document.get("source")
    stem = Path(source).stem if source else None
    nodes = []
    references = []
    for node in document.get("nodes", []):
        node_record = {
            "index": node.get("index"),
            "output_name": node.get("output_name"),
            "node_type_id": node.get("node_type_id"),
            "port_type_ids": node.get("port_type_ids", []),
        }
        nodes.append(node_record)
        for input_index, item in enumerate(node.get("inputs", [])):
            if item.get("kind") == "reference":
                references.append({
                    "source_pbw": source,
                    "node_index": node.get("index"),
                    "output_name": node.get("output_name"),
                    "input_index": input_index,
                    "source_node_name": item.get("source"),
                    "link_flags": item.get("link_flags", []),
                    "namespace": "pbw_logic_output_name",
                })
    return {
        "source": source,
        "source_stem": stem,
        "normalized_source_stem": normalized_name(stem),
        "node_count": document.get("node_count", len(nodes)),
        "nodes": nodes,
        "references": references,
    }


def build_inventory(pbas: list[dict[str, Any]], pbws: list[dict[str, Any]],
                    ramses: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    widgets, fids = [], []
    for pba in pbas:
        pba_widgets, pba_fids = pba_records(pba)
        widgets.extend(pba_widgets)
        fids.extend(pba_fids)

    pbw_items = [pbw_records(item) for item in pbws]
    by_stem: dict[str, list[dict[str, Any]]] = {}
    for item in pbw_items:
        key = item["normalized_source_stem"]
        if key:
            by_stem.setdefault(key, []).append(item)

    candidate_edges = []
    unmatched_widgets = []
    for widget in widgets:
        key = normalized_name(widget.get("widget_name"))
        matches = by_stem.get(key, []) if key else []
        if len(matches) == 1:
            candidate_edges.append({
                "kind": "exact_normalized_name_candidate",
                "from": {
                    "artifact": "PBA",
                    "source": widget["pba_source"],
                    "component_instance": widget["component_instance"],
                    "child_index": widget["child_index"],
                    "widget_name": widget["widget_name"],
                },
                "to": {
                    "artifact": "PBW",
                    "source": matches[0]["source"],
                    "source_stem": matches[0]["source_stem"],
                },
                "evidence": "PBA child widget name equals PBW source filename stem after case/punctuation normalization",
                "confidence": "candidate_only",
                "caveat": "Name agreement is not proof of a runtime load edge or visual equivalence.",
            })
        elif len(matches) > 1:
            unmatched_widgets.append({
                **widget,
                "status": "ambiguous_pbw_name_match",
                "candidate_pbw_sources": [item["source"] for item in matches],
            })
        else:
            unmatched_widgets.append({**widget, "status": "no_pbw_name_match"})

    ram_entries = []
    for manifest in ramses or []:
        for bitmap in manifest.get("bitmaps", []):
            ram_entries.append({
                "source": manifest.get("source"),
                "version": manifest.get("version"),
                "resource_type": manifest.get("resource_type"),
                "toc_index": bitmap.get("toc_index"),
                "data_index": bitmap.get("data_index"),
                "name": bitmap.get("name"),
                "sidecar_id_128": bitmap.get("sidecar_id"),
                "toc_hash_128": bitmap.get("toc_hash"),
                "data_hash_128": bitmap.get("data_hash"),
                "width": bitmap.get("width"),
                "height": bitmap.get("height"),
                "png_file": bitmap.get("png_file"),
                "namespace": "ramses_bitmap_128bit_identity",
            })

    return {
        "schema": "mgu22-cross-artifact-inventory-v1",
        "counts": {
            "pba_widget_instances": len(widgets),
            "pba_fid_references": len(fids),
            "pbw_files": len(pbw_items),
            "pbw_logic_references": sum(len(x["references"]) for x in pbw_items),
            "candidate_pba_to_pbw_edges": len(candidate_edges),
            "unmatched_or_ambiguous_pba_widgets": len(unmatched_widgets),
            "ramses_bitmap_resources": len(ram_entries),
        },
        "candidate_edges": candidate_edges,
        "unmatched_or_ambiguous_widgets": unmatched_widgets,
        "pba_fid_references": fids,
        "pbw_graphs": pbw_items,
        "ramses_bitmaps": ram_entries,
        "identity_policy": [
            "PBA wrapper fields 68/69 are retained as full observed fixed64 values with field paths; low32 is labelled a candidate projection, not a proven global FID.",
            "PBW node_type_id, port_type_ids and output-name references remain in the PBW namespace.",
            "RAMSES sidecar IDs, TOC hashes and data hashes remain 128-bit identities.",
            "No equality, truncation, substring or numeric conversion is used to join these namespaces.",
            "PBA-to-PBW name matches are candidate edges only and require runtime evidence before being treated as confirmed dependencies.",
            "RAMSES resources are inventoried independently until an explicit, verified mapping is available.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pba-json", action="append", type=Path, default=[],
                        help="Decoded PBA JSON; may be repeated")
    parser.add_argument("--pbw-json", action="append", type=Path, default=[],
                        help="Decoded PBW logic-graph JSON; may be repeated")
    parser.add_argument("--ramses-manifest", action="append", type=Path, default=[],
                        help="RAMSES bitmap manifest JSON; may be repeated")
    parser.add_argument("--out", type=Path, required=True, help="Output inventory JSON")
    args = parser.parse_args()
    if not (args.pba_json or args.pbw_json or args.ramses_manifest):
        parser.error("provide at least one decoded input")
    result = build_inventory(
        [load_json(path) for path in args.pba_json],
        [load_json(path) for path in args.pbw_json],
        [load_json(path) for path in args.ramses_manifest],
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print("Cross-artifact inventory:", args.out)
    print(json.dumps(result["counts"], indent=2))


if __name__ == "__main__":
    main()
