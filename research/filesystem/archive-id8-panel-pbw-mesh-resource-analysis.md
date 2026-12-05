# ID8 panel archive: PBW graphs, mesh inventory and scene-resource bindings

**Source:** `Archive_id8_panel_.zip` supplied in the conversation  
**Archive SHA-256:** `d96bc9a026b09b7eb78b3912c1894b1053027b17dbc1925595daf764327b6cf8`  
**Archive integrity:** ZIP CRC test passed  
**Archive contents:** 22 widget packages, 188 files, 12,810,755 uncompressed bytes  
**RAMSES resource header:** `RamsesVersion:27.0.140`, `GitHash:30966`

> The archive is a self-contained export of panel widget packages, not the complete MGU22 filesystem. It contains PBW, PBX, resource containers and mesh-attribute manifests. It does not by itself prove live-runtime values or pixel parity.

## 1. Archive inventory

Twenty-two package directories are present:

- `id8_panel_appicondragbackground`
- `id8_panel_banner`
- `id8_panel_basic`
- `id8_panel_climate_drawer`
- `id8_panel_climatearea`
- `id8_panel_functionbar`
- `id8_panel_popup`
- `id8_panel_selectionbar`
- `id8_panel_statusbar`
- `id8_panel_superstack_cta_button`
- `id8_panel_superstack_stage_configuration`
- `id8_panel_superstack_widget`
- `id8_panel_superstackconfigurationpreview`
- `id8_panel_tiles`
- `id8_panel_toolbelt`
- `id8_panel_toolbelt_8_2`
- `id8_panel_tooltip`
- `id8_panel_tooltip_navigation`
- `id8_panel_weatherwidget_overlay`
- `id8_panel_welcome_goodbye`
- `id8_panel_widget`
- `id8_panel_widget_overlay_element`

Eighteen packages have the full eight-file set: `bitmaps.res`, `bitmaps.res.ids`, `effects.res`, `effects.res.ids`, `meshes.res`, `meshes.res.attributes`, `scene.pbx`, `widget.pbw`. Four packages have six files and no bitmap container or bitmap ID table: the three `superstack` packages and `id8_panel_tooltip_navigation`. Their scene/effect/mesh/widget descriptors are still present.

## 2. PBW model parameters and graph topology

The following values are decoded from the protobuf wire fields in each `widget.pbw`; they are serialized model defaults, not necessarily the values used by a particular live screen state.

### 2.1 PanelBasic — `WIDGET_PANEL_BASIC`

Model defaults:

| Parameter | Serialized value |
|---|---:|
| `Opacity` | 1.0 |
| `SizeX` | 600.0 |
| `SizeZ` | 700.0 |
| `CornerSizeZ` | 300.0 |
| `CornerLeft`, `CornerRight` | 1.0 |
| `NavigationTransparency` | 0.0 |
| `ShadowWidth` | 50.0 |
| `ShadowStrength` | 0.7 |
| `ContainerActive`, `Composition` | 0.0 |
| `ShadowEarLeft/Right`, `ShadowLeft/Right`, `ShadowSelectionNavi` | 0.0 |

Content inputs include `CONTENT_CID_SECONDARY_GREY → Content_Panel_P1`, `CONTENT_CID_PRIMARY_GREY → Content_Panel_P3`, plus `Content_Panel_P2`, two triangle content inputs and two edge content inputs. These are token/content identifiers, not decoded RGBA values.

The PBW contains 14 primary graph objects. The graph explicitly contains separate branches for:
- panel body and its three content colors;
- top and bottom corner geometry, including `CornerRight_OPA.output`, `CornerLeft_OPA.output`, `VIS_CornerSize.output`, and size outputs;
- left/right edge geometry;
- side shadows, ear shadows and navigation-selection shadow;
- visibility/size gating such as `VIS_Opacity.output` and `VIS_Shadow_GreaterThanSizeXZero.output`.

This is direct evidence that PanelBasic is not a single rounded rectangle. Its body, two corner shapes, edge strip and three shadow families are separately driven.

### 2.2 SelectionBar — `WIDGET_PANEL_SELECTIONBAR`

Serialized model defaults:

| Parameter | Serialized value |
|---|---:|
| `Opacity` | 1.0 |
| `SizeX`, `SizeZ` | 0.0, 0.0 |
| `CornerSizeZ` | 10.0 |
| `ContainerActive` | 1.0 |
| `NavigationTransparency` | 0.0 |
| `Player`, `Transparent`, `Shadow`, `List` | 0.0 |

The PBW has 18 primary graph objects. It keeps distinct panel and menubar branches:
- `selectionbarShape` and `selectionbarMenubarShape`;
- `triangleShape` and `triangleMenubarShape`;
- separate right-edge and outer-shadow branches;
- a separate triangle-shadow branch.

The selectionbar and menubar color inputs are not hard-coded: the graph references `ColorFader_Player.output`, `WI_ColorFader5.output`, and `WI_ColorFader6.output`. The two triangle branches use content inputs `Content_Panel_Triangle_T1_V4` and `Content_Panel_Triangle_T2_V4`, with multiplier outputs feeding corner/size terms. This confirms independent fader-driven material paths; it does not identify the runtime RGBA values emitted by those faders.

### 2.3 Functionbar — `WIDGET_PANEL_FUNCTIONBAR`

Serialized model defaults:

| Parameter | Serialized value |
|---|---:|
| `Opacity` | 1.0 |
| `SizeX` | 612.0 |
| `SizeZ` | 960.0 |
| `ContainerActive` | 1.0 |
| `Composition` | 0.0 |
| `ShadowEarLeft`, `ShadowLeft` | 1.0 |
| `CornerSizeZ` | 300.0 |
| `NavigationTransparency` | 0.0 |
| `OffsetX` | 132.0 |
| `SecondLevel` | 0.0 |

The PBW has 15 primary graph objects. It separates the main panel mesh, left-ear shadow, first-level and second-level left shadows, top/bottom corner geometry and edge geometry. Shadow transparency controls are distinct:
- `ShadowLeft_TransparencyControl_Firstlevel.outColorR`
- `ShadowLeft_TransparencyControl_SecondLevel.outColorR`

The main panels branch binds three panel content tokens to `u_ColorA/B/C`; corner and edge branches have their own content inputs. This is a separate Functionbar graph, not a reuse of PanelBasic's single material.

## 3. Mesh inventory: decoded attribute manifests

The `.attributes` JSON files identify each mesh path, attribute type and element count. Counts below are source values. They are **not** vertex positions or dimensions.

### PanelBasic — seven mesh resources

| Mesh | Attributes / counts |
|---|---|
| `shadowselectionnaviShape.ctm` | Position 8; UV0 8; UV1 8; indices 4 |
| `shadowSidesShape.ctm` | Color 8; Position 8; UV0 8; UV1 8; indices 4 |
| `shadowEarsShape.ctm` | Color 8; Position 8; UV0 8; indices 4 |
| `panelShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `trianglebotShape.ctm` | Color 7; Position 7; UV0 7; indices 3 |
| `triangletopShape.ctm` | Color 7; Position 7; UV0 7; indices 3 |
| `edgeRightLeftShape.ctm` | Color 16; Position 16; UV0 16; indices 8 |

### SelectionBar — seven mesh resources

| Mesh | Attributes / counts |
|---|---|
| `shadowShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `selectionbarShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `selectionbarMenubarShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `triangleShape.ctm` | Color 7; Position 7; UV0 7; indices 3 |
| `triangleMenubarShape.ctm` | Color 7; Position 7; UV0 7; indices 3 |
| `edge_rightShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `shadow_edgeShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |

### Functionbar — seven mesh resources

| Mesh | Attributes / counts |
|---|---|
| `panelsShape.ctm` | Color0 8; Color1 8; Position 8; UV0–UV3 each 8; indices 4 |
| `shadowearleftShape.ctm` | Position 4; UV0 4; indices 2 |
| `shadowsecondlevelShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `shadowLeftShape.ctm` | Color 4; Position 4; UV0 4; indices 2 |
| `triangletopShape.ctm` | Color 7; Position 7; UV0 7; indices 3 |
| `trianglebotShape.ctm` | Color 7; Position 7; UV0 7; indices 3 |
| `edgesShape.ctm` | Color 16; Position 16; UV0 16; UV1 16; indices 8 |

A significant structural finding is Functionbar's main mesh: four named UV slots and two color attributes are present on the same eight-vertex mesh. The decoded .attributes IDs show that UV0 and UV1 share the same 128-bit ID and the same payload (main TOC 13 / data index 11); UV2 and UV3 are distinct. There are therefore four named UV slots but only three unique UV arrays. The shader still addresses the named slots; do not model them as four independent source buffers. Replacing this with one ordinary CSS gradient or one texture layer would discard source behavior.

## 4. Scene graph → mesh → effect → texture bindings

The relationships below are read from each `scene.pbx` together with the matching `.ids` tables. Names and resource IDs are source data; any sampler alias not explicitly resolved by the serialized scene remains marked as an unresolved join.

### PanelBasic

| Scene mesh node | Material / effect family | Resource texture names |
|---|---|---|
| `shadowselectionnaviShape` | `mat_shadowselectionnavi` / `fx_shadowselectionnavi` | `tex_shadowselectionnavi_bitmap` |
| `shadowSidesShape` | `mat_Shadow` / `fx_Shadow` | `tex_Shadow_bitmap` |
| `shadowEarsShape` | `mat_shadowmainmenu` / `fx_shadowmainmenu` | `tex_shadowmainmenu_bitmap` |
| `panelShape` | `mat_panel` / `fx_panel` | `tex_panel_bitmap`, `tex_panelNoise_bitmap` |
| `trianglebotShape`, `triangletopShape` | separate top/bottom corner effect instances | `tex_panel_corner_bitmap` |
| `edgeRightLeftShape` | `mat_edge` / `fx_edge` | `tex_edge_bitmap` |

### SelectionBar

| Scene mesh node | Material / effect family | Resource texture names |
|---|---|---|
| `shadowShape` | `WI_HwShader2` | `WI_Texture2d1_bitmap` |
| `selectionbarShape` | `mat_tile` / `fx_tile` | `tex_tile_bitmap`, `tex_noise_tile_bitmap` |
| `selectionbarMenubarShape` | `fx_tileMenubar` | `tex_tile_bitmap`, `tex_noise_tile_bitmap`, `tex_ManubarMask_bitmap` |
| `triangleShape` | `mat_triangle` / `fx_triangle` | `WI_Texture2d2_bitmap` |
| `triangleMenubarShape` | `fx_triangleMenubar` | `WI_Texture2d2_bitmap`, `tex_ManubarMask_bitmap` |
| `edge_rightShape` | `mat_edge_right1` / `fx_edge` | `tex_edge_bitmap` |
| `shadow_edgeShape` | `mat_shadow_outer` / `fx_shadow_outer` | `tex_shadow_outer_bitmap` |

### Functionbar

| Scene mesh node | Material / effect family | Resource texture names |
|---|---|---|
| `panelsShape` | `WI_HwShader6SG` / `fx_panels` | exact PBX bindings: sampler `tex0` → `tex_panel_bitmap`; sampler `tex1` → `WI_Texture2d1_bitmap` |
| `shadowearleftShape` | `mat_shadowmainmenu` / `fx_shadowmainmenu` | `tex_shadowmainmenu_bitmap` |
| `shadowsecondlevelShape` | `fx_ShadowLeft1SG` / `fx_ShadowLeftSeconLevel` | sampler `texture` → `WI_Texture2d2_bitmap` |
| `shadowLeftShape` | `WI_HwShader1` / first-level shadow effect | `tex_ShadowLeft_bitmap` |
| `triangletopShape`, `trianglebotShape` | separate top/bottom corner effect instances | top: sampler `tex0` → `tex_panel_corner_bitmap`; bottom: `tex0` → `tex_panel_corner_bitmap`, `texNavigation` → `tex_TriangleNavigation_bitmap` |
| `edgesShape` | `WI_HwShader5` | `tex_edge_bitmap` |

## 5. Shader behavior recovered from effects.res

The `effects.res` containers include readable GLSL ES 1.00 source. This provides stronger evidence than inferring shader behavior from the resource names.

### PanelBasic body

The body shader samples `tex0` as a three-channel mask:
- green channel weights base color `ca`;
- red channel weights the active/mid color `mix(ca, cb, ContainerActive)`;
- blue channel weights the high color `mix(ca, cc, ContainerActive)`.

A separate `texNoise` sample adds noise centered around 0.5 with amplitude constant `2.118067 / 255`; the result is gamma-adjusted with `2.2). Alpha is the sum of mask channels, multiplied by opacity and navigation-transparency terms. This confirms a three-color mask material with a separate noise texture, not a flat fill.

The corner shaders use UV-derived cut masks (`cutright`, `cutrightZ`) and corner-size/size uniforms. The edge and shadow shader families are independent and have their own opacity/color inputs.

### SelectionBar

The tile shader uses mask red and blue channels to weight two supplied colors; green controls alpha. The menubar shader samples two textures and uses a separate menubar mask path. The triangle shader uses three mask channels to combine three colors. The edge and outer-shadow shaders are separate material programs.

### Functionbar panels

The main Functionbar fragment shader samples two independent masks (`tex0`, `tex1)). Each mask has green/red/blue contributions weighted by three colors:
- base: `ca × green`;
- mid: `coMid × red`;
- high: `coHigh × blue`.

The mesh's UV2 selects which mask result is used; UV3 selects the secondary-panel opacity factor (`u_opaSecPanel`). The shader applies navigation transparency, adds deterministic per-UV noise with amplitude `2.118 / 255`, then applies gamma `2.2). This behavior depends on the mesh's multiple UV sets and cannot be reproduced from a single UV channel.

## 6. What is proven, and what remains unresolved

### Confirmed directly by this archive

- The ZIP is readable and passes its CRC test.
- All 22 widget package directories and their file sets are enumerated.
- All three target PBW files decode as protobuf wire data.
- PBW model defaults and primary graph-object counts are recovered for PanelBasic (14), SelectionBar (18) and Functionbar (15).
- Mesh names, attribute types and element counts are decoded from `.attributes`.
- Scene graph mesh/material/effect/texture names are recovered from PBX and resource ID tables.
- Relevant GLSL shader code and numeric constants are extracted from `effects.res`.

### Not yet proven

- Blend/depth/cull state and render-pass boundaries. Parent/child world transforms and depth-first mesh order are now documented in [OEM panel scene defaults and depth-first mesh order](../materials/oem-id8-panel-scene-default-uniforms-and-draw-order.md). Actual local vertex positions, UV coordinates, optional color arrays and index buffers have now been decoded for all 21 meshes; see [OEM ID8 panel mesh payloads and local transforms](../geometry/oem-id8-panel-mesh-geometry-and-transform-joins.md).
- Exact bitmap payloads are now decoded, dimension-checked and SHA-256 pinned for all 22 bitmap resources in the three target deliveries; other package families in the 22-package archive were not decoded in this pass.
- Runtime RGBA values emitted by the V4 color registry and graph faders.
- Runtime PBW graph outputs and final uniform/fader values for every screen/applet state.
- Live-state parameter values, screen-specific layout transforms and pixel parity against an MGU22 capture.

## 7. Next decoding steps

1. Decode the nested PBW graph node schemas sufficiently to export every connection as a directed edge, including fader, multiply, visibility and opacity branches, then evaluate the exact runtime values delivered to material uniforms.
2. Join V4 color-token names to the actual color-registry provider; do not infer RGB values from labels such as `PRIMARY_GREY` or `Black_V4`.
3. Recover blend/depth/cull state, render-pass boundaries, texture channel swizzle interpretation, camera/projection and viewport conversion.
4. Render all 21 source meshes with the decoded source textures/effects and compare against an OEM capture; do not claim pixel parity before that comparison.



## 8. Mesh payload and local-transform decoding — 2026-12-05

The packed RAMSES 27.0.140 meshes.res payload has now been decoded for all three target panel deliveries. The exact attribute-ID → main TOC hash → metadata data-hash → payload-index join is documented in [OEM ID8 panel mesh payloads and local transforms](../geometry/oem-id8-panel-mesh-geometry-and-transform-joins.md).

Validation summary:
- PanelBasic: 7 meshes, 29 attribute rows, 25 unique attribute IDs.
- SelectionBar: 7 meshes, 28 attribute rows, 15 unique attribute IDs.
- Functionbar: 7 meshes, 32 attribute rows, 24 unique attribute IDs.
- Total: 21 meshes, 89 attribute rows, 64 unique attribute payloads.
- Every Vector2fArray, Vector3fArray and Vector4fArray decoded to its declared byte count. Every UInt16 index buffer decoded and its maximum index is within the associated vertex count.

The index-array resource prefix is 53 bytes, not 32 bytes. The additional 21 bytes are the serialized GFXIDENTIFIER_INVALID field. Prefix length is now calculated from total_size minus the compressed or raw payload size, rather than hardcoded.

The scene.pbx scale/rotation/translation vectors are decoded for the mesh hierarchy. Parent/child world matrices and depth-first draw order are now recorded using the RAMSES 27.0.140 convention. Screen projection, blend/depth/cull state and runtime uniform values remain open; these geometry findings do not establish pixel parity.


## 9. Material sampler and bitmap TOC joins — 2026-12-05

The static **mesh → material → effect → sampler → bitmap** chain is now closed for the 21 target mesh attachments. The exact PBX material binding fields have been joined to effect main-TOC entries and their GLSL sampler declarations, then to bitmap main-TOC entries and decoded pixel payloads.

- PanelBasic: 7 meshes, 8 texture bindings.
- SelectionBar: 7 meshes, 10 texture bindings.
- Functionbar: 7 meshes, 9 texture bindings.
- Total: 21 meshes, 27 sampler bindings and 22 decoded bitmap resources.
- Every material's serialized sampler set exactly matches the complete sampler set declared by its effect GLSL; 27/27 checks pass.
- All bitmap payload headers, dimensions and decoded byte counts validate. Raw decoded payload SHA-256 values are recorded.

See [OEM ID8 panel mesh → material → effect → sampler → bitmap joins](../materials/oem-id8-panel-mesh-material-sampler-bitmap-joins.md) and the reproducible [panel material-chain decoder](../tools/decode_panel_material_chain.py). The report keeps main TOC indices separate from payload data indices and records the exact sampler aliases, bitmap dimensions, source hashes and decoded payload hashes.

This closes the earlier Functionbar sampler-alias and target bitmap-payload gaps. It does **not** close runtime PBW graph evaluation, V4 color registry values, render state, screen projection or pixel parity.


## 10. PBW material-uniform source joins — 2026-12-05

The PBW material input map is now joined to the exact PBX mesh attachments and effect GLSL for all 21 target meshes. Field-5 graph records have been correctly identified as node definitions rather than output-to-target edges.

- 21/21 PBW mesh object paths match their PBX mesh-attachment paths.
- 130 PBW material-uniform bindings are decoded, with their serialized source descriptors preserved.
- 134 PBX material-default uniforms are identified. PBW overrides 130; the four remaining PBX-only fallbacks are noiseSize and correctionSteps on the two SelectionBar tile meshes.
- 67 top-level PBW field-5 source-output → target-input connections are decoded. The numeric target index is preserved without assigning it an unproven runtime meaning.
- All 134 material inputs are referenced by their GLSL shader body. No active shader uniform remains unexplained after PBW, PBX-default and renderer/system coverage.
- Eight shader uniform declarations are declaration-only and unused in the shader body; they are not missing active inputs.

See [OEM ID8 panel PBW uniform-source joins](../materials/oem-id8-panel-pbw-uniform-source-joins.md) and [the reproducible PBW uniform decoder](../tools/decode_panel_pbw_uniforms.py).

This closes the static PBW uniform-name/source-descriptor mapping, not runtime evaluation. V4 registry values, graph node operation semantics and state-dependent outputs (faders, comparisons, visibility/opacity controls) remain unresolved, as do render state, projection and pixel parity.

- The three panel scene deliveries are now joined to their parent runtime path and parameter bindings: [PanelBackground / ImportPanels / SelectionBar parent map](../materials/oem-id8-panel-runtime-parent-bindings.md).
