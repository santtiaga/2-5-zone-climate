# MGU22 Native material composition checkpoint (2026-12-03)

## Scope

Cross-checked the current `work/mgu22-native-climate-shell` renderers and decoded resource manifests against the research branch. This checkpoint records verified structure and blocks unsupported visual claims. It does not mark the four renderers complete.

## PanelBasic: seven decoded meshes

Source: `web-preview/assets/id8-panel-materials/id8_panel_basic/geometry.json` and `mesh-manifest.json`.

| Mesh | Decoded attributes | Status |
|---|---|---|
| `panelShape.ctm` | Color, Position, TextureCoordinate, indices | Current WebGL pass renders this mesh only |
| `triangletopShape.ctm` | Color, Position, TextureCoordinate, indices | Geometry decoded; PBW transform/material join still required |
| `trianglebotShape.ctm` | Color, Position, TextureCoordinate, indices | Geometry decoded; PBW transform/material join still required |
| `edgeRightLeftShape.ctm` | Color, Position, TextureCoordinate, indices | Geometry decoded; PBW transform/material join still required |
| `shadowSidesShape.ctm` | Color, Position, TextureCoordinate, TextureCoordinate1, indices | Geometry decoded; PBW transform/material join still required |
| `shadowEarsShape.ctm` | Color, Position, TextureCoordinate, indices | Geometry decoded; PBW transform/material join still required |
| `shadowselectionnaviShape.ctm` | Position, TextureCoordinate, TextureCoordinate1, indices | Geometry decoded; PBW transform/material join still required |

The manifest contains seven effects: `fx_shadowselectionnavi`, `fx_panel_corner_bottom`, `fx_shadowmainmenu`, `fx_panel`, `fx_edge`, `fx_Shadow`, and `fx_panel_corner_top`. This is an effect inventory, not proof of one-to-one mesh/effect assignment. Do not assign by name similarity alone.

The current renderer in `mgu22-ui-native-materials.js` explicitly selects the first attribute whose mesh path includes `panelShape.ctm`; it uploads only that mesh and binds the base panel shader, panel mask and noise. Therefore the seven-mesh composition is not implemented yet.

## SelectionBar: seven decoded meshes and seven effects

Source: `web-preview/assets/id8-panel-materials/id8_panel_selectionbar/geometry.json` and `mesh-manifest.json`.

Decoded mesh names:
- `shadowShape.ctm`
- `selectionbarShape.ctm`
- `selectionbarMenubarShape.ctm`
- `triangleShape.ctm`
- `triangleMenubarShape.ctm`
- `edge_rightShape.ctm`
- `shadow_edgeShape.ctm`

Effect inventory:
- `fx_triangle`
- `fx_shadow_outer`
- `fx_edge`
- `fx_triangleMenubar`
- `fx_tileMenubar`
- `fx_tile`
- `WI_HwShader2`

The current `mgu22-ui-native-selectionbar.js` renders only `selectionbarShape.ctm` with `fx_tile`. It does not yet render the six remaining meshes/effect passes. The source manifest establishes the available effects but not their exact per-mesh PBW binding. State/fader branches must be resolved from the PBW/resource graph before being represented as OEM transitions.

## Functionbar: confirmed material contract

The earlier research note `id8-functionbar-shader-pbw-color-joins-2026-12-03.md` records verified `fx_panels` shader and PBW joins:
- `tex0` and `tex1` are RGB mask inputs; green selects base, red selects mid, blue selects high.
- `uv2.x` selects between the two panel mask layers.
- PBW color keys are `Content_Panel_P1_V4`, `Content_Panel_P2_V4`, `Content_Panel_P3_V4`, `Content_Panel_Edge_E1_V4`, `Content_Panel_Edge_E3_V4`, `Content_Panel_Triangle_T1_V4`, `Content_Panel_Triangle_T2_V4`, and `Content_Global_Shadow_V4`.
- The V4 keys' final RGBA values remain unresolved in the currently hydrated ColorRegistry source.

Decoded Functionbar bitmaps are source masks/material inputs, not final rendered artwork. Keep panel, corner, edge, navigation triangles, left shadow ear and second-level shadow as independent passes. The exact mesh -> effect -> sampler -> bitmap joins still need to be recorded from the PBW and effect resource references; do not infer them from filenames.

## StageBackground: no CSS substitute

The web preview contains the three original floor-spot bitmap assets:
- `tex_floorspot_bitmap.png`
- `tex_floorspot1_bitmap.png`
- `tex_floorspot2_bitmap.png`

The current browser source did not contain the StageBackground GLSL/effect package alongside these images. The source `StageBackground.pbw` and `ImportStageBackground.pbw` in the repository are Git LFS pointers in the currently accessible branch snapshot, not decoded PBW text. Consequently the sampler/effect mapping, StageType logic and runtime uniforms cannot be honestly implemented from the bitmap files alone.

The CSS mask/tint approximation has been disabled in the work branch. Keep the bitmaps available for the eventual WebGL renderer, but do not display them as a completed OEM background until the original shader and PBW runtime bindings are recovered.

## Required next joins

1. Recover the decoded PanelBasic and SelectionBar PBW imports/effect graph, including per-mesh effect assignment, transforms, texture unit bindings and animation/fader inputs.
2. Recover Functionbar PBW/effect graph and ColorRegistry V4 values; then produce a machine-readable join manifest.
3. Hydrate StageBackground PBW and source effect delivery; decode exact GLSL and runtime binding graph.
4. Implement a shared multi-pass WebGL mesh renderer driven only by explicit recovered manifest entries. Unknown entries must fail closed (not draw guessed materials).

## Verification status

- Geometry inventory: verified from committed decoded JSON.
- Shader/effect inventory: verified from committed mesh manifests.
- Current PanelBasic renderer: one mesh only.
- Current SelectionBar renderer: one mesh only.
- Functionbar PBW color-key joins: verified in the prior research note; V4 numeric values unresolved.
- StageBackground WebGL: not implemented; CSS approximation disabled to avoid false OEM presentation.
- No claim of full material completion is made in this checkpoint.
