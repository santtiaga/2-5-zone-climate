# PanelBasic auxiliary mesh, UV, index and shader inventory (2026-12-03)

## Source and branch boundary

This inventory was produced from the decoded `id8_panel_basic` delivery already published as source assets under:

`web-preview/assets/id8-panel-materials/id8_panel_basic/`

The asset directory is currently present on `work/mgu22-native-climate-shell`; it was read as an immutable source snapshot only. This task writes findings to `research/mgu22-resource-id-joins` and does not modify the work branch, Native Shell, legacy climate app, or any runtime renderer.

Source geometry: `geometry.json` (Ramses compact-mesh decode; 29 attribute records, seven unique CTM meshes).
Source texture manifest: `bitmaps/manifest.json` (RamsesVersion 27.0.140, resource type 57, seven bitmap entries).
Source GLSL: 14 files in `shaders/` (seven vertex/fragment pairs).

## 1. Complete mesh inventory

All positions below are source mesh-local coordinates in the decoded CTM coordinate system. They are not CSS pixels. The near-zero Y values are numerical export residue; the panel is effectively in the X/Z plane.

| Scene mesh | Vertices | Indices | Triangles | Position bounds X / Z | Attributes |
|---|---:|---:|---:|---|---|
| `panelShape.ctm` | 4 | 6 | 2 | X 0..0.1559906 / Z 0..0.15156555 | Color, Position, UV0 |
| `triangletopShape.ctm` | 7 | 9 | 3 | X ~0..2 / Z 0..2 | Color, Position, UV0 |
| `trianglebotShape.ctm` | 7 | 9 | 3 | X ~0..2 / Z 0..2 | Color, Position, UV0 |
| `edgeRightLeftShape.ctm` | 16 | 24 | 8 | X 0..4.9999986 / Z 0..1 | Color, Position, UV0 |
| `shadowSidesShape.ctm` | 8 | 12 | 4 | X -1..0.9999778 / Z -0.0007763..0.00000036 | Color, Position, UV0, UV1 |
| `shadowEarsShape.ctm` | 8 | 12 | 4 | X -311..310.9997 / Z 0..542.0001 | Color, Position, UV0 |
| `shadowselectionnaviShape.ctm` | 8 | 12 | 4 | X -80..80 / Z -0.0007763..0 | Position, UV0, UV1 |

Total: 58 vertices and 90 indices (30 triangles) across seven distinct meshes.

### 1.1 Main panel: `panelShape`

- Four-vertex, two-triangle quad.
- Source positions: X 0..0.1559906, Z 0..0.15156555.
- UV0 is the full [0,1]×[0,1] rectangle.
- Index order: `0,1,3, 1,2,3`.
- Vertex Color is `[1,0,0,2]` for the first two vertices and `[0,1,0,2]` for the last two. The green channel is passed through as the navigation-transparency varying in `fx_panel.vert`; red/green here are not display colors.
- The vertex shader expands the tiny source plane using `p.x += uv.x * u_SizeX` and `p.z += uv.y * u_SizeZ`. The original CTM coordinates therefore act as a base/offset, while SizeX/SizeZ are runtime geometry inputs.

### 1.2 Top cut-corner: `triangletopShape`

Seven vertices and three triangles, with index order:
`0,1,2, 3,4,6, 4,5,6`.

Positions form two adjoining right-triangle regions:
- base triangle vertices at (0,0), (1,0), (0,1);
- extended triangle vertices at (0,1), (1,0), (2,0), (0,2).

UV0 has a deliberate overscan: U reaches 1.05 and V reaches -0.05. This is not a normalized rectangular UV set and must not be clamped during a faithful port.

Vertex Color is a control/selector payload consumed by the corner vertex shader:
- R shifts the corner along X by `u_SizeX * (275/300)`;
- G shifts it vertically by `u_SizeZ - 1`;
- B is copied into `ant` and also into the navigation-transparency varying;
- the fourth component contains per-vertex values 1, 2 and 3, but the inspected shader does not read it.

The vertex shader uses:
- `AngleRatio = 275./300.`;
- `cutright = 1 - (uv.x - u_cutright/u_CornerSizeZ) * 1000`;
- `cutrightZ = (uv.y - (1 - u_cutrightZ/(u_SizeZ+1))) * 1000`.

The fragment shader samples `tex_panel_corner_bitmap`, mixes `u_Color` and `u_Color1` by the sample green channel, uses red+green for alpha, then applies opacity, navigation transparency, both cut masks, a fixed 0.75 alpha multiplier and `1-ant`.

### 1.3 Bottom cut-corner: `trianglebotShape`

Same seven-vertex / three-triangle topology as the top corner, but with a bottom-oriented UV layout:
- U reaches 1.05;
- V reaches 1.05;
- base UV triangle begins at (0,0), (1,0), (0,1).

The position and Color control payloads use the same R/G/B meanings and the same 275/300 X ratio as the top corner. The bottom variant has its own cut equation:
- `cutright = 1 - (uv.x - u_cutright/(u_CornerSizeZ+1)) * 1000`;
- `cutright2 = 1 - (uv.y - u_cutrightZ/(u_SizeZ+2)) * 1000`.

Its fragment shader uses the same corner mask texture and base/secondary color interpolation. Unlike the top shader, the bottom varying for navigation transparency is taken from `a_Color.r`; it then applies both cut masks, 0.75 alpha and the antialias/control factor `1-ant`.

**Important:** top and bottom corners are not interchangeable mirrored CSS radii. They have separate shaders and distinct UV/cut equations.

### 1.4 Left/right edge assembly: `edgeRightLeftShape`

- 16 vertices, 24 indices, eight triangles.
- Four independent quads, each represented by two triangles.
- Each quad is 3×0.5 in local X/Z for the first pair and 3×0.5 for the second; the last two quads span approximately 3×0.5 at X 2..5. These are repeated edge bands/strips, not one continuous border polygon.
- UV0 uses the full 0..1 range in U and V, with separate half-height bands and a right-side region.
- The edge shader consumes vertex channels as geometry flags:
  - R adds `u_SizeZ/2` to Z;
  - G adds `u_SizeZ-1` to Z;
  - B adds `u_SizeX` to X.
- Fragment shader uses `tex_edge_bitmap`; green interpolates `u_Color` to `u_Color1`, red adds a 0.6-weighted neutral term, and opacity controls final alpha.

The four edge strips should remain independent submeshes until scene-node placement and material binding order are confirmed. The CTM filename alone does not establish which strip is left, right, top or bottom.

### 1.5 Side shadow: `shadowSidesShape`

- Eight vertices, four triangles, two quads.
- Positions are normalized around X=-1..1 and a very thin Z interval near zero.
- UV0 and UV1 are both present and have independent meanings.
- Vertex Color flags:
  - R selects the right-side shadow contribution;
  - G expands the right side;
  - B expands the left side.
- The `fx_Shadow.vert` shader applies:
  - Z offset from `UV1.y * OffsetZ`;
  - X offset from `a_Color.r * OffsetX`;
  - right growth from `a_Color.g * (u_ShadowWidth-1)`;
  - left growth from `a_Color.b * (u_ShadowWidth-1)`.
- The fragment shader samples `tex_Shadow_bitmap`, combines red and green channels weighted by `u_right` and `u_left`, colors with `u_Color`, and applies `opacity`.

This is a directional shadow mesh whose geometry is generated by offsets/growth uniforms. It is not a conventional CSS box-shadow.

### 1.6 Main-menu shadow ears: `shadowEarsShape`

- Eight vertices, four triangles, two quads (left and right ear).
- Left ear spans X=-311..0, right ear spans X=0..311; both span Z=0..542.
- UV0 maps each ear independently over 0..1.
- Vertex Color R selects the right ear; G selects the left ear.
- `fx_shadowmainmenu.vert` expands the right-ear X coordinate by `u_SizeX` and forwards the left/right selectors.
- `fx_shadowmainmenu.frag` samples `tex_shadowmainmenu_bitmap`; sample red drives left shadow alpha and sample green drives right shadow alpha, weighted by `u_left` and `u_right`. It applies a shared `u_color` and `u_opacity`.

The source mask is 311×542 RGB. The mesh bounds align with the mask's 311×542 source extent, which is a strong dimensional correspondence; actual screen placement still depends on scene-node transforms and panel layout.

### 1.7 Navigation-selection shadow: `shadowselectionnaviShape`

- Eight vertices, four triangles, two quads covering X=-80..80 and a near-zero Z depth.
- UV0 uses only a narrow horizontal band around V≈0.49247..0.50752, split into left/right halves. U spans 0..1 across each region.
- UV1 carries per-vertex offset selectors: right half uses X=1, left half uses X=0; top/bottom rows use Z=1/0.
- `fx_shadowselectionnavi.vert` applies `OffsetX` and `OffsetZ` through UV1.
- `fx_shadowselectionnavi.frag` samples `tex_shadowselectionnavi_bitmap`, uses its green channel as alpha, applies `u_Color` and `opacity`.

The narrow UV band is deliberate: this mesh samples a horizontal slice of the 256×256 source mask and stretches it over the two navigation-side quads. It must not be replaced with the full texture mapped as a generic rectangle.

## 2. Shader/effect inventory

| Shader pair | Assigned mesh | Texture(s) | Distinct behavior |
|---|---|---|---|
| `fx_panel.vert/frag` | `panelShape` | `tex_panel_bitmap`, `tex_panelNoise_bitmap` | RGB mask, active-dependent base/mid/high colors, navigation alpha, noise, gamma 2.2 |
| `fx_panel_corner_top.vert/frag` | `triangletopShape` | `tex_panel_corner_bitmap` | Top cut masks, color interpolation, 0.75 alpha |
| `fx_panel_corner_bottom.vert/frag` | `trianglebotShape` | `tex_panel_corner_bitmap` | Bottom-specific cut masks, color interpolation, 0.75 alpha |
| `fx_edge.vert/frag` | `edgeRightLeftShape` | `tex_edge_bitmap` | Four band geometry with X/Z expansion and two-color edge mix |
| `fx_Shadow.vert/frag` | `shadowSidesShape` | `tex_Shadow_bitmap` | Directional left/right shadow, independent offsets and width growth |
| `fx_shadowmainmenu.vert/frag` | `shadowEarsShape` | `tex_shadowmainmenu_bitmap` | Left/right ear masks from red/green channels, right ear width follows SizeX |
| `fx_shadowselectionnavi.vert/frag` | `shadowselectionnaviShape` | `tex_shadowselectionnavi_bitmap` | Navigation-side shadow with UV1-driven X/Z offsets |

## 3. Bitmap resource manifest

All seven bitmap resources are decoded from the same Ramses 27 bitmap resource delivery. The manifest's `format_code`, decoded byte count and raw size provide the authoritative storage/channel information.

| Resource | Dimensions | Decoded format | Role confirmed by shader |
|---|---:|---|---|
| `tex_panel_bitmap` | 256×256 | RGB888 | Main panel RGB material mask |
| `tex_panelNoise_bitmap` | 32×32 | single-channel, 1 byte/px | Main panel noise |
| `tex_panel_corner_bitmap` | 4×64 | RGB888 | Top/bottom corner mask |
| `tex_edge_bitmap` | 4×64 | RGB888 | Edge material mask |
| `tex_Shadow_bitmap` | 128×4 | RGB888 | Side-shadow directional mask |
| `tex_shadowmainmenu_bitmap` | 311×542 | RGB888 | Main-menu ear shadow mask |
| `tex_shadowselectionnavi_bitmap` | 256×256 | RGB888 | Navigation-selection shadow mask |

PNG previews exist for the RGB resources; the original raw payloads are also retained. The single-channel noise resource is retained as a 1024-byte raw file. Do not treat any of these masks as finished visible-color artwork.

## 4. PanelBackground PBW geometry dependencies

The decoded `PanelBackground.pbw` logic graph exposes two named nodes: `CornerLeft` and `CornerRight`. Each determines whether its corner is visible from:
- `eParam_WidgetWidth`;
- `eParam_WidgetHeight`;
- side-specific `List_Panel_LeftCornerVisible_minSizeX/Z` or `List_Panel_RightCornerVisible_minSizeX/Z`;
- side-specific `eParam_CornerLeftVisible` / `eParam_CornerRightVisible` flags.

Thus the corner is conditional on both dimensions, panel-type-specific minimum sizes and explicit visibility flags. This establishes the high-level dependency graph, but the currently committed PBW logic summary does not contain the numeric minimum-size values or the complete generated expression tree.

The corner vertex shaders add further dependencies:
- `u_SizeX`, `u_SizeZ`;
- `u_CornerSizeZ`;
- `u_cutright`, `u_cutrightZ`;
- `u_Opacity`, `u_NavigationsTransparency`;
- `u_Color`, `u_Color1`.

The exact PBW input-to-uniform joins and default values for these parameters remain to be extracted from the scene's PTC/PBW binding tables. Do not derive them from the current browser preview sliders.

The main panel has `u_SizeX` and `u_SizeZ` geometry inputs. Edge has the same size inputs. Side shadow adds `OffsetX`, `OffsetZ`, `u_ShadowWidth`, left/right enable factors. Main-menu ears use `u_SizeX` plus left/right enable and opacity. Navigation shadow uses `OffsetX` and `OffsetZ`.

## 5. Confirmed vs unresolved

### Confirmed directly from source assets
- Seven unique PanelBasic CTM meshes and their complete attribute/index arrays.
- Exact vertex counts, index counts and topology per mesh.
- UV0/UV1 presence and numeric ranges.
- All 14 original GLSL shader files and their uniform/varying equations.
- Seven bitmap resources, their dimensions and decoded formats.
- Shader-to-texture semantic assignments from sampler names and shader source.
- The PanelBackground PBW corner-visibility dependency on widget dimensions, minimum-size parameters and explicit side flags.

### Still unresolved; must not be fabricated
1. Numeric values of all PanelBackground minimum-size constants for left/right corners.
2. Exact PBW input/FID -> GLSL uniform joins and runtime defaults for corner cut/size parameters.
3. Scene graph node transforms and material/effect instance mapping for each of the four edge strips (the generic shader-to-mesh pairing is established, but edge submesh orientation and render order need the scene node transform table).
4. Numeric runtime values for side-shadow OffsetX/OffsetZ/ShadowWidth and left/right enable factors.
5. Numeric runtime values for main-menu ear visibility, opacity and panel SizeX.
6. Numeric runtime values for navigation shadow offsets and opacity.
7. Exact scene draw order/blend/depth state across body, corner, edge and shadows.
8. The original effect/material resource IDs (FID/sidecar joins) for every mesh instance; shader filenames alone are not a substitute for this join.

## 6. Next extraction operations

1. Reopen the original `id8_panel_basic` scene graph and emit a node -> CTM mesh -> effect/material -> sampler manifest, preserving resource/FID identifiers.
2. Decode the complete `PanelBackground.pbw` generated logic graph and the relevant panel-type list/constants to recover numeric left/right minimum sizes and visibility expressions.
3. Decode the effect/material PTC payloads and parameter binding tables to join PBW inputs to every shader uniform, including defaults and runtime override sources.
4. Extract scene-node transforms and render states; map the four edge bands to their final left/right/top/bottom placement.
5. Only after these joins are complete, add an isolated PanelBasic composite to the research material lab. Keep each auxiliary material independently toggleable for visual verification.

## Evidence references

- Decoded assets: `work/mgu22-native-climate-shell:web-preview/assets/id8-panel-materials/id8_panel_basic/geometry.json`
- Bitmap metadata: `work/mgu22-native-climate-shell:web-preview/assets/id8-panel-materials/id8_panel_basic/bitmaps/manifest.json`
- Shader sources: `work/mgu22-native-climate-shell:web-preview/assets/id8-panel-materials/id8_panel_basic/shaders/`
- PBW logic summary: `research/id8-shared-widget-pbw-logic-joins-2026-12-03.md`
- Earlier scene graph evidence: `research/id8-panel-geometry-materials-applet-joins-2026-12-02.md`
- Prior shader decode summary: `research/id8-stage-panel-shader-mesh-decode-2026-12-03.md`
