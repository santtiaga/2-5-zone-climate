# MGU22 OEM font, color and icon resource join (2026-12-03)

## Extraction result

The focused GitHub Actions export successfully hydrated the BMW ID8 LFS payloads. The artifact contains the full BMWTNA font family, nine ID8 color registries and the climate icon packages with their `.res.ids` sidecars. This supersedes the earlier pointer-only status for this focused subset.

## BMWTNAutomotive font family

Four hydrated OTF files were inspected with fontTools. The exact filenames, SHA-256 hashes, OpenType weight/width classes and vertical metrics are recorded in `research/mgu22_font_family_inventory.json`.

- `BMWTNA_LG.otf`: weight class 300, width class 5.
- `BMWTNA_RG.otf`: weight class 400, width class 5.
- `BMWTNA_MDCN.otf`: weight class 500, width class 3.
- `BMWTNA_RGCN.otf`: weight class 400, width class 3.
- All four report 1000 units/em, ascender 1075, descender -280 and 1799 mapped Unicode codepoints.

The browser shell still does not load these proprietary font files. Do not copy fonts into the public preview until the delivery/licensing decision is explicit; the measured family and metrics are now available for layout work.

## Default ID8 ColorRegistry

`colorregistry.ptc` was hydrated and is readable text, with 948 unique `TEColorDefinitionType_Color` entries. The source SHA-256 is `6f6988c65373cf1520a80231f2c15c088d6f315815478a6a6a2b71df5a5bca90`. A focused set of climate, cursor and button tokens is in `research/mgu22_colorregistry_default_climate_tokens.json`.

The integer values decode consistently as RRGGBBAA for known Black (`000000FF`) and White (`FFFFFFFF`); raw values are retained. The cursor tokens are not a generic orange focus token: `Content_Cursor_H1` is `#50D600` and `Content_Cursor_H2` is `#FF262E`. Their exact usage/state semantics still need to be joined to the widget/theme references. Do not replace the app-wide focus accent with either value based on the name alone.

The climate semantic colors are confirmed separately: Hot1 `#EF1616`, Hot2 `#FF3031`, Cold1 `#1871D7`, Cold2 `#2D8BF7`. Slider backgrounds, selected/inactive states and separator tokens are enumerated in the JSON file. The Adaptive, Sport, Joy, Relax, Silent, MPA, Efficiency and Artmode_01 registries were exported as binary PTC payloads but have not yet been decoded; the default registry is not a substitute for them.

## Original Fan icon variants

The SWFK asset packages contain both `icon_Fan` and `icon_Fan_filled` as separate resources:

| State candidate | Widget type | Image ID | RAMSES sidecar ID |
|---|---|---|---|
| `icon_Fan` | `eWidgetType_Icon` | `icon_Fan_V01.png` | `f08c872a9b341c7db2d134e3881aa81c` |
| `icon_Fan_filled` | `eWidgetType_Image` | `icon_Fan_filled_V01.png` | `c45ceebfd0bafbec826366307f2886bf` |

Both bitmap payloads and sidecars are included in the export. The two sidecar IDs are RAMSES resource identities, not PBA FIDs. The exact visual state usage should be confirmed against the consuming PBA/widget state graph before binding them into navigation.

## Next steps

1. Finish the new export run with the RAMSES bitmap decoder enabled; verify decoded PNG dimensions and hashes for Fan/Fan_filled and the remaining climate icons.
2. Decode and compare the non-default color registries before choosing an app theme.
3. Join icon package/resource identities to the consuming PBA/PBW parameters; preserve RAMSES IDs and PBA FIDs as distinct namespaces.
4. Only then replace preview placeholders with original bitmap assets and exact selected/default state variants.


## Verified Fan bitmap decode and Native Shell application (2026-12-03)

The export workflow now decodes the original Fan icon packages to PNG. The normal `icon_Fan` payload uses RAMSES format code 2, 16-bit little-endian ARGB1555; the filled `icon_Fan_filled` payload uses format code 5, RGBA8888. Both are 84 × 84 pixels. The ARGB1555 decoder path is implemented in `tools/decode_ramses_27_bitmaps.py` and covered by `tests/test_decode_ramses_27_bitmaps.py`.

The exact bitmap previews are embedded as data URIs in `web-preview/mgu22-ui-oem-icons.js` and displayed in the Native Shell's OEM Controls study. The two variants remain separate resources and are not yet bound to a production climate navigation state graph. The original source image hashes, RAMSES sidecar IDs and decoded PNG hashes are recorded in `research/mgu22_fan_icon_resource_join.json`.

Validation:
- Resource export workflow run 16: success; hydrated LFS files, verified non-pointer payloads, decoded selected bitmap packages and uploaded the artifact.
- ARGB1555 decoder regression test: success.
- Native MGU preview build: success.
- Browser preview deployment and full Tests workflow were still running at the last status check; no claim of deployment completion is made here.


## Applying source bitmaps to widget states (2026-12-03)

The browser Native Shell now uses the two decoded Fan resources inside the DirectTouchButton example itself, not only in a detached asset sample. The default example renders `icon_Fan` and the selected/active example renders `icon_Fan_filled`. This demonstrates the source bitmap treatment at control scale while keeping the two source resources distinct. It is an illustrative widget-state pairing, not yet proof that the original BMW PBA binds the filled bitmap to the selected state of this exact control family.

The other extracted climate icon packages remain available in the hydrated export artifact, but they are not substituted into unrelated navigation entries until their consuming PBA/PBW state graph is joined. In particular, do not infer that every selected state uses a `_filled` asset solely from its filename.

Next: decode and inventory the remaining climate bitmap packages into a stable public-preview asset bundle, then join each image to its PBA/PBW consumer and state before wiring it into production-like navigation.
