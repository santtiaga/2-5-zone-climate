# PanelBasic PBW → material/effect → mesh → uniform chain: recovery checkpoint

Date: 2026-12-03  
Scope: read-only inspection of `work/mgu22-native-climate-shell`; research notes only. No Native Shell, legacy app, or source asset files changed.

## Confirmed source locations

The OEM widget definition is present at:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/PanelBackground.pbw`

GitHub stores this file as a Git LFS pointer, not as the PBW payload. The pointer reports:

- LFS object SHA-256: `8956fdd3fd67b97047401baa1c889773eba9c9f0366b10f2167f37ce82315dd3`
- Payload size: `4183` bytes
- Git pointer blob SHA: `abb6c9b76c8edcda1567f11f02196160f6423f27`

Therefore the PBW graph itself has **not** been decoded in this pass. Its filename and pointer metadata are confirmed; no claims about its internal graph are made here.

The same common ID8 widget directory contains related PBW definitions that should be treated as candidate dependencies, not yet as proven links:

- `ImportPanels.pbw`
- `ImportShadow.pbw`
- `ShadowArea.pbw`
- `ShadowGraphic.pbw`
- `ImportMenuBarPanel.pbw`
- `ImportMenuBarPanelFadeTrigger.pbw`

The relevant widget asset directory was enumerated; no directly named `PanelBackground` asset directory was present there. This does not exclude indirect references through imported widgets or shared proxies.

## Confirmed material/effect inventory

The decoded material delivery is:

`web-preview/assets/id8-panel-materials/id8_panel_basic/`

Its `mesh-manifest.json` identifies the source as `meshes.res`, Ramses version `27.0.140`, resource type `57`, descriptor index offset `5157`, with 32 TOC entries / 32 descriptors. Seven effect entries are decoded:

| TOC index | Effect | Shader resource hash |
|---:|---|---|
| 0 | `fx_shadowselectionnavi` | `b8d559b5d8c7cbfdae0e84466052c26e` |
| 1 | `fx_panel_corner_bottom` | `82de0e9043b308d04cf051821a016461` |
| 2 | `fx_shadowmainmenu` | `c152bac40d6b9f4af02e62b3df17cb6c` |
| 3 | `fx_panel` | `6eeddca1c30270318bc37a56f6ea8464` |
| 4 | `fx_edge` | `0464a47661dfa25b223726031b788b67` |
| 5 | `fx_Shadow` | `0cbc3d47a5cb58c53160714b3184c469` |
| 6 | `fx_panel_corner_top` | `faaf82f543eff7efbbf93eab1b0b9b6d` |

These are material-delivery TOC indices, not yet scene draw order and not yet proven PBW material references.

## Confirmed mesh/attribute facts

The decoded geometry manifest contains 29 attribute records and seven unique CTM meshes, totaling 58 vertices, 90 indices and 30 triangles:

| Mesh | Vertices | Indices | Triangles |
|---|---:|---:|---:|
| `panelShape.ctm` | 4 | 6 | 2 |
| `triangletopShape.ctm` | 7 | 9 | 3 |
| `trianglebotShape.ctm` | 7 | 9 | 3 |
| `edgeRightLeftShape.ctm` | 16 | 24 | 8 |
| `shadowSidesShape.ctm` | 8 | 12 | 4 |
| `shadowEarsShape.ctm` | 8 | 12 | 4 |
| `shadowselectionnaviShape.ctm` | 8 | 12 | 4 |

The source CTM names include stable resource-name hashes:

- `373927E2274CB0CApanelShape.ctm`
- `B7EE90FC677EB946triangletopShape.ctm`
- `0E123DCDD68580C6trianglebotShape.ctm`
- `868875093B15A792edgeRightLeftShape.ctm`
- `E9A9420C440C0A07shadowSidesShape.ctm`
- `28BABCE063C85E09shadowEarsShape.ctm`
- `E736F956CF09D047shadowselectionnaviShape.ctm`

The mesh inventory and raw attribute data remain in `geometry.json` and `mesh-manifest.json`. Geometry is expressed in OEM source units; do not assume CSS pixels.

## What is and is not joined yet

| Link | Status | Evidence / gap |
|---|---|---|
| PBW widget → imported PBW definitions | Unresolved | `PanelBackground.pbw` is an LFS pointer; payload not available through the current GitHub file read |
| PBW → scene / Ramses node IDs | Unresolved | Need decoded PBW and scene payload |
| Scene node → material/effect TOC entry | Unresolved | Need scene graph and effect/material resource mapping; TOC index alone is insufficient |
| Effect → GLSL program | Confirmed within decoded material delivery | `mesh-manifest.json` pairs each effect name/hash with vertex and fragment shader files |
| Effect → mesh | Partially characterized only | Geometry names and effects exist, but no scene binding has been established |
| Effect → sampler/bitmap | Shader/manifest level only | Bitmap names and shader sampler usage are decoded; PBW/scene material instance join remains open |
| PBW values → shader uniforms | Unresolved | Need material instance parameter table plus PBW binding graph |
| Node transforms / render order / blend-depth state | Unresolved | Need scene payload and render-state descriptors |

## Numerical geometry already established

- Main panel base quad is a normalized 0..1 plane (source mesh vertex extents approximately 0.15599 × 0.15156555) and is expanded by shader uniforms; the mesh alone is not the final panel size.
- Corner geometry uses a seven-vertex / three-triangle construction per top and bottom corner. Its fragment/vertex logic includes `AngleRatio = 275./300.`, `u_SizeX`, `u_SizeZ`, `u_CornerSizeZ`, `u_cutright`, and `u_cutrightZ`.
- Edge geometry is four quad strips in one 16-vertex mesh. The strips are distinct geometry regions; their final side assignment depends on node transform / per-instance uniforms.
- Side shadow mesh has two UV channels and shader-driven offsets/width expansion.
- Shadow ears span approximately X=-311..311 and Z=0..542 in source units.
- Navigation shadow mesh spans X=-80..80 and uses a narrow UV0 band plus a second UV channel.

These are mesh/shader facts, not a complete runtime parameter table. The numerical PBW minimum dimensions, per-corner visibility thresholds, per-node transforms, and actual runtime uniform values remain unverified.

## Required next extraction

1. Obtain the actual LFS payload for `PanelBackground.pbw` (4183 bytes) and the related import PBWs; do not treat pointer files as decoded source.
2. Decode the PBW graph and preserve object/resource IDs, import references, property IDs, expressions and constants.
3. Recover the actual scene payload and map scene nodes to CTM mesh IDs and effect/material resource hashes.
4. Decode material instance parameter tables to join PBW properties to every uniform and sampler.
5. Extract node transforms, draw order, blend/depth/cull state, then calculate numeric corner minima, edge placement, and shadow dimensions.
6. Only after those joins are proven, build the independently switchable WebGL PanelBasic composite.

## Integrity / scope

This is a research checkpoint only. The source branch `work/mgu22-native-climate-shell` was read but not modified. The research branch contains this note only; no WebGL composite was created.
