# ID8 panel mesh composition audit — 2026-12-03

## Purpose

Record a source-derived geometry audit for the three shared MGU22 panel material families before extending the browser renderer. This note distinguishes decoded geometry from shader/effect and runtime-color joins. It does not claim that a mesh can be rendered correctly merely because its vertex/index arrays are present.

## Source inspected

Work branch: `work/mgu22-native-climate-shell`

- `web-preview/assets/id8-panel-materials/id8_panel_basic/geometry.json`
- `web-preview/assets/id8-panel-materials/id8_panel_selectionbar/geometry.json`
- `web-preview/assets/id8-panel-materials/id8_panel_functionbar/geometry.json`

The audit groups each JSON attribute set by its exact mesh path and records the source vertex and index counts.

## PanelBasic: seven distinct mesh resources

| Mesh resource | Attributes | Vertices | Indices |
|---|---|---:|---:|
| `E736F956CF09D047shadowselectionnaviShape.ctm` | position, textureCoordinate, textureCoordinate1, indexArray | 8 | 12 |
| `E9A9420C440C0A07shadowSidesShape.ctm` | color, position, textureCoordinate, textureCoordinate1, indexArray | 8 | 12 |
| `28BABCE063C85E09shadowEarsShape.ctm` | color, position, textureCoordinate, indexArray | 8 | 12 |
| `373927E2274CB0CApanelShape.ctm` | color, position, textureCoordinate, indexArray | 4 | 6 |
| `0E123DCDD68580C6trianglebotShape.ctm` | color, position, textureCoordinate, indexArray | 7 | 9 |
| `B7EE90FC677EB946triangletopShape.ctm` | color, position, textureCoordinate, indexArray | 7 | 9 |
| `868875093B15A792edgeRightLeftShape.ctm` | color, position, textureCoordinate, indexArray | 16 | 24 |

The current Native Shell renderer selects only `panelShape.ctm`. Its existing `data-mesh-coverage="1-of-7"` marker is accurate. The other six mesh arrays must not be silently omitted from a claimed complete PanelBasic composition.

## SelectionBar: seven distinct mesh resources

| Mesh resource | Vertices | Indices |
|---|---:|---:|
| `ECB98BD6DD83855AshadowShape.ctm` | 4 | 6 |
| `985826E89AEAF35BselectionbarShape.ctm` | 4 | 6 |
| `DEC53CA8EDA71C6DselectionbarMenubarShape.ctm` | 4 | 6 |
| `F3EAEE1C1E0E75CCtriangleShape.ctm` | 7 | 9 |
| `8E0004D42E8A70C0triangleMenubarShape.ctm` | 7 | 9 |
| `A459D9243965C5E2edge_rightShape.ctm` | 4 | 6 |
| `EFAA17714B03EA73shadow_edgeShape.ctm` | 4 | 6 |

The current Native Shell SelectionBar renderer also selects only its base `selectionbarShape.ctm`. The source research identifies independent effects for tile, menubar tile, triangles, edge and outer shadow. The PBW background override proxy and five-element layout branch remain separate runtime/state inputs; a single baked tile is not a complete implementation.

## Functionbar: seven distinct mesh resources

| Mesh resource | Vertices | Indices |
|---|---:|---:|
| `D92A49D7DEE34F9EpanelsShape.ctm` | 8 | 12 |
| `E87E0DB05ABD49C5shadowearleftShape.ctm` | 4 | 6 |
| `6F14EF3A82C975D1shadowsecondlevelShape.ctm` | 4 | 6 |
| `F6736A6514AA7E63shadowLeftShape.ctm` | 4 | 6 |
| `D74F7B278034B3B1triangletopShape.ctm` | 7 | 9 |
| `B2269C957690A279trianglebotShape.ctm` | 7 | 9 |
| `C405353642072D6CedgesShape.ctm` | 16 | 24 |

The main Functionbar mesh contains four texture-coordinate sets (`a_TextureCoordinate` through `a_TextureCoordinate3`) and two color attributes (`a_Color`, `a_Color_1`). These are material inputs to the two-level shader, not evidence that the auxiliary shadow/triangle/edge meshes share the same effect.

## Evidence boundary

Confirmed by source geometry JSON:
- exact mesh resource names;
- per-mesh attribute sets;
- vertex and index counts;
- separate mesh topology for all three panel families.

Confirmed by the research reports:
- PanelBasic uses the `fx_panel` material for its channel-mask body, with separate top/bottom corner, edge, side-shadow, main-menu-shadow and navigation-selection-shadow effects;
- SelectionBar has separate tile, menubar, triangle, edge and outer-shadow shader families, plus PBW fader/override branches;
- Functionbar has separate panel, edge, triangle and shadow layers, and a two-level main-panel shader.

Not yet established by this geometry-only audit:
- exact effect-to-mesh assignment for every auxiliary mesh;
- exact sampler/bitmap and uniform joins for every auxiliary effect;
- resolved Functionbar V4 registry values;
- runtime ConstRegistry dimensions and all applet instance overrides.

Do not draw an auxiliary mesh with a guessed shader, reuse the body shader by default, or display RGB masks as finished visible artwork.

## Implementation order

1. Join each mesh resource ID to the decoded effect/material manifest and exact sampler bitmap.
2. Confirm per-effect vertex attribute and uniform requirements before creating WebGL programs.
3. Add a mesh/effect renderer that creates one draw item per confirmed join and preserves source transforms/order.
4. Keep unresolved mesh branches disabled and report them explicitly in the renderer status.
5. For SelectionBar, wire the independent ColorFader and WI_ColorFader5/6 branches only after their inputs/outputs and runtime source are confirmed.
6. For Functionbar, retain two independent sampler layers and the separate edge/triangle/shadow draw items; do not substitute provisional colors for missing V4 values.
7. Only mark a family complete when all seven mesh branches have confirmed material joins and the source composition order is established.

## Related research

- `research/id8-stage-panel-shader-mesh-decode-2026-12-03.md`
- `research/id8-panelbackground-type-asset-joins-2026-12-03.md`
- `research/id8-shared-widget-pbw-logic-joins-2026-12-03.md`
- `research/id8-functionbar-shader-pbw-color-joins-2026-12-03.md`
