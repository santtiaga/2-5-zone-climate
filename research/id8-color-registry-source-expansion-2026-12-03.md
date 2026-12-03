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
