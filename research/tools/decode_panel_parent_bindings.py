#!/usr/bin/env python3
"""Decode parent/import PBW bindings for the OEM ID8 panel deliveries.

Inputs are the four extracted widget.pbw files from the global ID8 archive.
The decoder preserves raw graph codes and nested input expressions; it does not
assign semantics to unknown node codes.
"""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
import decode_panel_material_chain as chain
import decode_panel_pbw_uniforms as pbw


def name(raw):
    values = pbw.ascii_names(raw or b"")
    return values[-1] if values else None


def ints(raw, depth=0):
    if depth > 10:
        return []
    out = []
    try:
        for _, wire, value in chain.pbfields(raw):
            if wire == 0:
                out.append(value)
            elif wire == 2:
                out.extend(ints(value, depth + 1))
    except Exception:
        pass
    return out


def parse_widget_asset(raw):
    fields = list(chain.pbfields(raw))
    instance = name(chain.first(fields, 1) or b"")
    widget_type = name(chain.first(fields, 2) or b"")
    bindings = []
    for number, wire, value in fields:
        if number != 3 or wire != 2:
            continue
        entry = list(chain.pbfields(value))
        parameter = name(chain.first(entry, 1) or b"")
        descriptor = chain.first(entry, 2)
        source = pbw.parse_graph_input(descriptor) if descriptor else None
        bindings.append({"parameter": parameter, "source": source})
    asset_id = None
    for binding in bindings:
        if binding["parameter"] == "eParam_AssetId" and binding["source"]:
            raw_hex = binding["source"].get("raw_hex", "")
            match = re.search(r"deliveries/panel/[A-Za-z0-9_./-]+", bytes.fromhex(raw_hex).decode("latin1"))
            if match:
                asset_id = match.group(0)
                break
    return {
        "instance_name": instance,
        "widget_type": widget_type,
        "asset_id": asset_id,
        "parameter_bindings": bindings,
    }


def parse_pbw_parameters(data):
    body = chain.first(list(chain.pbfields(data)), 1)
    result = []
    for number, wire, raw in chain.pbfields(body):
        if number != 4 or wire != 2:
            continue
        fields = list(chain.pbfields(raw))
        parameter = name(chain.first(fields, 1) or b"")
        if not parameter:
            continue
        value = chain.first(fields, 2)
        alias_raw = chain.first(fields, 3)
        float_values = pbw.floats_in(value) if value else []
        string_values = pbw.ascii_names(value) if value else []
        integer_values = ints(value) if value else []
        if float_values:
            kind, default = "float32", float_values[-1]
        elif string_values:
            kind, default = "string", string_values[-1]
        elif integer_values:
            kind, default = "integer", integer_values[-1]
        else:
            kind, default = "unset", None
        alias = name(alias_raw) if alias_raw else None
        alias_codes = ints(alias_raw) if alias_raw else []
        result.append({
            "name": parameter,
            "default_type": kind,
            "default_value": default,
            "alias": alias,
            "raw_type_code": alias_codes[-1] if alias_codes else None,
        })
    return result


def parse_defaults(root, field_number):
    result = []
    for number, wire, raw in chain.pbfields(root):
        if number != field_number or wire != 2:
            continue
        fields = list(chain.pbfields(raw))
        parameter = name(chain.first(fields, 1) or b"")
        value = chain.first(fields, 2)
        if value is None:
            continue
        strings = pbw.ascii_names(value)
        floats = pbw.floats_in(value)
        integers = ints(value)
        if floats:
            kind, decoded = "float32", floats
        elif strings:
            kind, decoded = "string", strings
        elif integers:
            kind, decoded = "integer", integers[-1]
        else:
            kind, decoded = "raw", value.hex()
        result.append({"name": parameter, "type": kind, "value": decoded})
    return result


def parse_outputs(root, field_number):
    result = []
    for number, wire, raw in chain.pbfields(root):
        if number != field_number or wire != 2:
            continue
        fields = list(chain.pbfields(raw))
        output = name(chain.first(fields, 1) or b"")
        expression = chain.first(fields, 2)
        result.append({
            "name": output,
            "expression": pbw.parse_graph_input(expression) if expression else None,
            "raw_hex": expression.hex() if expression else None,
        })
    return result


def panel_type_asset_map(data):
    top = list(chain.pbfields(data))
    import_root = chain.first(top, 2)
    map_message = next(
        (value for number, wire, value in chain.pbfields(import_root)
         if number == 36 and wire == 2), None
    )
    if not map_message:
        return []
    payload = chain.first(list(chain.pbfields(map_message)), 1)
    level2 = chain.first(list(chain.pbfields(payload)), 2)
    level3 = chain.first(list(chain.pbfields(level2)), 2)
    record = chain.first(list(chain.pbfields(level3)), 5)
    entries = []
    for number, wire, value in chain.pbfields(record):
        if number != 3 or wire != 2:
            continue
        entry = name(value)
        if not entry:
            continue
        if entry.startswith("R") and "deliveries/panel/" in entry:
            entry = entry[entry.index("deliveries/panel/"):]
        entries.append(entry)
    result = []
    index = 1 if entries and entries[0] == "eParam_PanelType" else 0
    while index < len(entries):
        value = entries[index]
        if value.startswith("deliveries/panel/"):
            result.append({"panel_type": None, "asset_id": value, "fallback": True})
            index += 1
        elif index + 1 < len(entries) and entries[index + 1].startswith("deliveries/panel/"):
            result.append({
                "panel_type": value,
                "asset_id": entries[index + 1],
                "fallback": False,
            })
            index += 2
        else:
            index += 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel_background", type=Path)
    parser.add_argument("import_panels", type=Path)
    parser.add_argument("import_menu_bar_panel", type=Path)
    parser.add_argument("selectionbar_proxy", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    panel_bytes = args.panel_background.read_bytes()
    panel_top = list(chain.pbfields(panel_bytes))
    panel_body = chain.first(panel_top, 1)
    panel_import_body = chain.first(panel_top, 2)
    panel_asset = next((v for n, w, v in chain.pbfields(panel_body) if n == 3 and w == 2), None)
    shadow_asset = next((v for n, w, v in chain.pbfields(panel_body) if n == 10 and w == 2), None)
    import_name = name(chain.first(list(chain.pbfields(panel_body)), 14) or b"")

    import_panels_bytes = args.import_panels.read_bytes()
    import_panels_root = chain.first(list(chain.pbfields(import_panels_bytes)), 2)
    import_panels_child = next((v for n, w, v in chain.pbfields(import_panels_root) if n == 20 and w == 2), None)

    menu_bytes = args.import_menu_bar_panel.read_bytes()
    menu_root = chain.first(list(chain.pbfields(menu_bytes)), 2)
    menu_child = next((v for n, w, v in chain.pbfields(menu_root) if n == 20 and w == 2), None)

    proxy_bytes = args.selectionbar_proxy.read_bytes()
    proxy_roots = [v for n, w, v in chain.pbfields(proxy_bytes) if n == 1 and w == 2]
    proxy_metadata = pbw.ascii_names(proxy_roots[0]) if proxy_roots else []
    shared_root = proxy_roots[1] if len(proxy_roots) > 1 else b""
    proxy_child = next((v for n, w, v in chain.pbfields(shared_root) if n == 3 and w == 2), None)

    panel_map = panel_type_asset_map(panel_bytes)
    panel_fallback = next((x["asset_id"] for x in panel_map if x["fallback"]), None)
    functionbar = next((x["asset_id"] for x in panel_map if x["panel_type"] == "functionbar"), None)
    functionbar_no_ears = next((x["asset_id"] for x in panel_map if x["panel_type"] == "functionbarNoShadowEars"), None)
    selectionbar = next((x["asset_id"] for x in panel_map if x["panel_type"] == "selectionbar"), None)
    menu_asset = parse_widget_asset(menu_child)["asset_id"] if menu_child else None
    proxy_asset = parse_widget_asset(proxy_child)["asset_id"] if proxy_child else None
    panel_parameters = parse_pbw_parameters(panel_bytes)
    default_panel_type = next((x["default_value"] for x in panel_parameters if x["name"] == "eParam_PanelType"), None)
    errors = []
    if panel_fallback != "deliveries/panel/id8_panel_basic":
        errors.append("default fallback does not resolve to id8_panel_basic")
    if functionbar != "deliveries/panel/id8_panel_functionbar":
        errors.append("functionbar mapping mismatch")
    if functionbar_no_ears != functionbar:
        errors.append("functionbarNoShadowEars does not share the functionbar asset")
    if selectionbar != "deliveries/panel/id8_panel_selectionbar":
        errors.append("selectionbar mapping mismatch")
    if menu_asset != selectionbar:
        errors.append("ImportMenuBarPanel does not import the selectionbar delivery")
    if proxy_asset != selectionbar:
        errors.append("Selectionbar proxy does not import the selectionbar delivery")

    result = {
        "input_sha256": {
            "PanelBackground.pbw": hashlib.sha256(panel_bytes).hexdigest(),
            "ImportPanels.pbw": hashlib.sha256(import_panels_bytes).hexdigest(),
            "ImportMenuBarPanel.pbw": hashlib.sha256(menu_bytes).hexdigest(),
            "SelectionbarBackgroundSharedProxy.pbw": hashlib.sha256(proxy_bytes).hexdigest(),
        },
        "validation": {
            "default_panel_type": default_panel_type,
            "default_panel_asset": panel_fallback,
            "functionbar_asset": functionbar,
            "functionbarNoShadowEars_asset": functionbar_no_ears,
            "selectionbar_asset": selectionbar,
            "ImportMenuBarPanel_asset": menu_asset,
            "SelectionbarProxy_asset": proxy_asset,
            "errors": errors,
        },
        "panel_type_asset_map": panel_map,
        "panel_background": {
            "dynamic_import_name": import_name,
            "widget_parameters": panel_parameters,
            "panel_asset": parse_widget_asset(panel_asset) if panel_asset else None,
            "shadow_asset": parse_widget_asset(shadow_asset) if shadow_asset else None,
        },
        "import_panels": {
            "child": parse_widget_asset(import_panels_child) if import_panels_child else None,
            "defaults": parse_defaults(import_panels_root, 21),
            "outputs": parse_outputs(import_panels_root, 22),
        },
        "import_menu_bar_panel": {
            "child": parse_widget_asset(menu_child) if menu_child else None,
            "outputs": parse_outputs(menu_root, 22),
            "signals": parse_outputs(menu_root, 25),
        },
        "selectionbar_shared_proxy": {
            "child": parse_widget_asset(proxy_child) if proxy_child else None,
            "metadata_strings": proxy_metadata,
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
