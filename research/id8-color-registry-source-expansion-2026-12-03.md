# ID8 color-registry source expansion — 2026-12-03

## Finding

The hydrated filesystem inventory contains more than the default BMW ID8 registry used in the first surface pass. Under:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/`

the following additional registry files are present as Git LFS objects:

- `system_colorregistry.pbc`
- `VEHICLE_CARPAINT_colorregistry.pbc`

The same directory also contains color-related widget definitions such as `ColorBackground.pbw`, `ColorConfigurationPreview.pbw`, `ColorSelection.pbw`, `LT_Button_Labeled_ColorCard.pbw`, `LT_Matrix_ColorSelection.pbw`, and `LT_Slider_ColorSelection.pbw`. These are potential consumers/context for registry semantics, not proof that they own the Functionbar V4 palette.

## Why this matters

The first Functionbar shader/PBW join resolved the exact uniform-to-key mapping:

- `u_ColorA` ← `Content_Panel_P1_V4`
- `u_ColorC` ← `Content_Panel_P2_V4`
- `u_ColorB` ← `Content_Panel_P3_V4`
- edge `u_Color1` / `u_Color` ← `Content_Panel_Edge_E1_V4` / `Content_Panel_Edge_E3_V4`
- triangle `u_Color1` / `u_Color` ← `Content_Panel_Triangle_T1_V4` / `Content_Panel_Triangle_T2_V4`
- shadow color ← `Content_Global_Shadow_V4`

Those exact V4 keys were absent from the previously exported `colorregistry.ptc` string inventory. The existence of the system registry is a concrete next source to test, but its values have not yet been decoded or matched.

## Pipeline change

The work branch export workflow was extended to:

1. Hydrate `system_colorregistry.pbc` and `VEHICLE_CARPAINT_colorregistry.pbc` alongside the original registry.
2. Copy each registry into the native-surface source artifact under its original filename.
3. Produce a separate strings inventory for each file.

This keeps the registries separate and preserves provenance. No registry has been substituted for another and no color values have been inferred.

## Next steps

1. Inspect the exported PBC payloads and determine whether they contain the missing V4 keys or references to a versioned registry.
2. If the keys appear, decode the corresponding RGBA values and document the byte order/alpha interpretation.
3. Cross-check those values against the Functionbar widget PBW and shader input mapping before using them in a browser renderer.
4. Inspect the color-related PBW consumers to distinguish system palette semantics from vehicle paint/configuration colors.

## Evidence boundary

The additional registry filenames are confirmed by the filesystem tree. Their payload contents, token membership, and runtime precedence remain unverified until the export workflow completes and the artifact is inspected.

## Cross-check against the decoded HMI system registry and the hydrated DIDUI PTC export

A separate full-archive audit decoded the HMI `system_colorregistry.pbc` (253-byte payload). It contains only ten generic system colors: BLACK, BLACK_TRANSLUCENT, BLUE, GREEN, RED, WHITE, YELLOW and GRAY25/50/75. Its serialized values are recorded in `id8-cross-applet-resource-fid-distribution-and-system-palette-audit-2026-12-02.md`; the byte order is not normalized to CSS. This registry is therefore not the missing semantic Panel/Functionbar palette.

The hydrated DIDUI BMW `colorregistry.ptc` is a different registry family (948 entries, source SHA-256 `6f6988c65373cf1520a80231f2c15c088d6f315815478a6a6a2b71df5a5bca90`). The extracted token export and the artifact's `COLORREGISTRY_STRINGS.txt` did not contain the exact Functionbar keys `Content_Panel_P1_V4`, `Content_Panel_P2_V4`, `Content_Panel_P3_V4`, `Content_Panel_Edge_E1_V4`, `Content_Panel_Edge_E3_V4`, `Content_Panel_Triangle_T1_V4`, `Content_Panel_Triangle_T2_V4`, or `Content_Global_Shadow_V4`. Similar semantic names are not valid replacements.

### Registry conclusion

- **Confirmed:** the HMI system PBC is a small generic palette; the inspected DIDUI PTC export is a separate 948-entry registry; the Functionbar PBW binds its shader uniforms to the exact V4 keys listed above.
- **Not resolved:** which runtime registry/provider supplies those V4 keys and their RGBA values. The HMI SelectionBar external-color provider is also still missing.
- **Do not implement:** do not map the V4 tokens to `Content_Primary_Grey`, `Content_Global_Shadow`, `ID8_2_*` entries, or the generic PBC colors by name similarity.

This narrows the next search to the actual V4 provider/version, generated runtime resource definition, or the ColorRegistry web/update-service data path. The current evidence does not justify a guessed color palette.
