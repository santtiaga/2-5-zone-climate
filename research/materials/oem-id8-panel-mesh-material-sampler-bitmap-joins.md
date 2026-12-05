# OEM ID8 panel mesh → material → effect → sampler → bitmap joins

**Status:** exact static resource chain recovered and validated for all 21 meshes in PanelBasic, SelectionBar and Functionbar.

**Source:** `Archive_id8_panel_.zip` (SHA-256 `d96bc9a026b09b7eb78b3912c1894b1053027b17dbc1925595daf764327b6cf8`).

**Build:** RAMSES 27.0.140, GitHash 30966.

## Result

| Delivery | Meshes | Material definitions | Effect TOC entries | Bitmap TOC entries | Texture bindings |
|---|---:|---:|---:|---:|---:|
| `id8_panel_basic` | 7 | 7 | 7 | 7 | 8 |
| `id8_panel_selectionbar` | 7 | 7 | 7 | 7 | 10 |
| `id8_panel_functionbar` | 7 | 7 | 7 | 8 | 9 |

**Validation:** all 21 mesh attachments resolve to a PBX material; every material resolves to an effect main-TOC entry; every serialized sampler binding resolves to a bitmap main-TOC entry; and each material’s complete bound-sampler set exactly equals the sampler set declared by its decoded GLSL effect source. **27/27 sampler bindings pass; zero unresolved joins.**

## Join method and field-level evidence

1. Traverse `scene.pbx` in its ordered depth-first scene graph. Each mesh attachment is read from node field 11; its field 3 is the material name. The mesh attachment order matches the independently recorded 7-mesh draw-order list for each scene.
2. In the PBX resource table, material field 1 is the material name and field 3 is the effect name. Each repeated material field 4 is a texture binding: field 1 is the texture alias, field 2 is the semantic bitmap name, and field 9 is the GLSL sampler name. The sampler is read as the actual serialized string; it is not guessed from the bitmap alias.
3. For both `effects.res.ids` and `bitmaps.res.ids`, each 128-bit sidecar ID is decoded and its two 8-byte halves are reversed independently to match the exact main-TOC hash. Main TOC index and payload `data_index` are kept separate.
4. Effect TOC metadata is joined to its effect payload-index entry by the metadata data hash. The shader-source bytes are extracted from the resource record and sampler declarations are parsed from the GLSL source. Effect metadata uses its own serialized offset layout (data hash at metadata offset +27; TOC hash at +43), validated against every entry.
5. Bitmap TOC metadata is joined to its payload-index record by data hash. Each payload header is checked against resource kind, compressed/raw sizes and dimensions; compressed LZ4 blocks are decoded and the resulting raw pixel byte count is checked against width × height × decoded bytes per pixel. SHA-256 is recorded for each decoded bitmap payload.

`toc_index` is the semantic index in the main `.res` TOC. `data_index` is the ordinal in the separate payload index. They are different namespaces and must not be interchanged.

## Complete mesh binding map

### PanelBasic

| Draw order | Mesh | Material | Effect (main TOC) | Sampler | Bitmap (main TOC) | Dimensions | Bytes/pixel |
|---:|---|---|---|---|---|---:|---:|
| 0 | `shadowselectionnaviShape` | `mat_shadowselectionnavi` | `fx_shadowselectionnavi` (0) | `t` | `tex_shadowselectionnavi_bitmap` (0) | 256×256 | 3 |
| 1 | `shadowSidesShape` | `mat_Shadow` | `fx_Shadow` (5) | `t` | `tex_Shadow_bitmap` (6) | 128×4 | 3 |
| 2 | `shadowEarsShape` | `mat_shadowmainmenu` | `fx_shadowmainmenu` (2) | `tex0` | `tex_shadowmainmenu_bitmap` (1) | 311×542 | 3 |
| 3 | `panelShape` | `mat_panel` | `fx_panel` (3) | `tex0` | `tex_panel_bitmap` (3) | 256×256 | 3 |
| 3 | `panelShape` | `mat_panel` | `fx_panel` (3) | `texNoise` | `tex_panelNoise_bitmap` (4) | 32×32 | 1 |
| 4 | `trianglebotShape` | `mat_panel_corner` | `fx_panel_corner_bottom` (1) | `tex0` | `tex_panel_corner_bitmap` (2) | 4×64 | 3 |
| 5 | `triangletopShape` | `fx_panel_corner_bottom1SG` | `fx_panel_corner_top` (6) | `tex0` | `tex_panel_corner_bitmap` (2) | 4×64 | 3 |
| 6 | `edgeRightLeftShape` | `mat_edge` | `fx_edge` (4) | `tex0` | `tex_edge_bitmap` (5) | 4×64 | 3 |

**Effect sampler-set check:** `fx_shadowselectionnavi` TOC 0: `t`; `fx_panel_corner_bottom` TOC 1: `tex0`; `fx_shadowmainmenu` TOC 2: `tex0`; `fx_panel` TOC 3: `tex0, texNoise`; `fx_edge` TOC 4: `tex0`; `fx_Shadow` TOC 5: `t`; `fx_panel_corner_top` TOC 6: `tex0`.

### SelectionBar

| Draw order | Mesh | Material | Effect (main TOC) | Sampler | Bitmap (main TOC) | Dimensions | Bytes/pixel |
|---:|---|---|---|---|---|---:|---:|
| 0 | `shadowShape` | `WI_HwShader2SG` | `WI_HwShader2` (6) | `tex0` | `WI_Texture2d1_bitmap` (6) | 325×480 | 3 |
| 1 | `selectionbarShape` | `mat_tile` | `fx_tile` (5) | `tex0` | `tex_tile_bitmap` (0) | 32×4 | 4 |
| 1 | `selectionbarShape` | `mat_tile` | `fx_tile` (5) | `texNoise` | `tex_noise_tile_bitmap` (2) | 64×64 | 4 |
| 2 | `selectionbarMenubarShape` | `fx_tileMenubarSG` | `fx_tileMenubar` (4) | `tex0` | `tex_tile_bitmap` (0) | 32×4 | 4 |
| 2 | `selectionbarMenubarShape` | `fx_tileMenubarSG` | `fx_tileMenubar` (4) | `texNoise` | `tex_noise_tile_bitmap` (2) | 64×64 | 4 |
| 3 | `triangleShape` | `mat_triangle` | `fx_triangle` (0) | `tex0` | `WI_Texture2d2_bitmap` (5) | 4×128 | 3 |
| 4 | `triangleMenubarShape` | `fx_triangleMenubarSG` | `fx_triangleMenubar` (3) | `tex0` | `WI_Texture2d2_bitmap` (5) | 4×128 | 3 |
| 4 | `triangleMenubarShape` | `fx_triangleMenubarSG` | `fx_triangleMenubar` (3) | `tex1` | `tex_ManubarMask_bitmap` (4) | 128×4 | 3 |
| 5 | `edge_rightShape` | `mat_edge_right1` | `fx_edge` (2) | `tex0` | `tex_edge_bitmap` (3) | 4×32 | 3 |
| 6 | `shadow_edgeShape` | `mat_shadow_outer` | `fx_shadow_outer` (1) | `tex0` | `tex_shadow_outer_bitmap` (1) | 64×4 | 3 |

**Effect sampler-set check:** `fx_triangle` TOC 0: `tex0`; `fx_shadow_outer` TOC 1: `tex0`; `fx_edge` TOC 2: `tex0`; `fx_triangleMenubar` TOC 3: `tex0, tex1`; `fx_tileMenubar` TOC 4: `tex0, texNoise`; `fx_tile` TOC 5: `tex0, texNoise`; `WI_HwShader2` TOC 6: `tex0`.

### Functionbar

| Draw order | Mesh | Material | Effect (main TOC) | Sampler | Bitmap (main TOC) | Dimensions | Bytes/pixel |
|---:|---|---|---|---|---|---:|---:|
| 0 | `panelsShape` | `WI_HwShader6SG` | `fx_panels` (4) | `tex1` | `WI_Texture2d1_bitmap` (7) | 8×128 | 3 |
| 0 | `panelsShape` | `WI_HwShader6SG` | `fx_panels` (4) | `tex0` | `tex_panel_bitmap` (0) | 128×128 | 3 |
| 1 | `shadowearleftShape` | `mat_shadowmainmenu` | `fx_shadowmainmenu` (3) | `tex0` | `tex_shadowmainmenu_bitmap` (1) | 327×494 | 3 |
| 2 | `shadowsecondlevelShape` | `fx_ShadowLeft1SG` | `fx_ShadowLeftSeconLevel` (2) | `texture` | `WI_Texture2d2_bitmap` (5) | 256×8 | 3 |
| 3 | `shadowLeftShape` | `WI_HwShader1SG` | `fx_ShadowLeftFirstLevel` (6) | `texture` | `tex_ShadowLeft_bitmap` (6) | 128×8 | 3 |
| 4 | `triangletopShape` | `fx_panel_corner_bottom1SG` | `fx_panel_corner_top` (1) | `tex0` | `tex_panel_corner_bitmap` (2) | 8×128 | 3 |
| 5 | `trianglebotShape` | `mat_panel_corner` | `fx_panel_corner_bottom` (0) | `tex0` | `tex_panel_corner_bitmap` (2) | 8×128 | 3 |
| 5 | `trianglebotShape` | `mat_panel_corner` | `fx_panel_corner_bottom` (0) | `texNavigation` | `tex_TriangleNavigation_bitmap` (4) | 502×548 | 3 |
| 6 | `edgesShape` | `WI_HwShader5SG` | `WI_HwShader5` (5) | `tex0` | `tex_edge_bitmap` (3) | 8×256 | 3 |

**Effect sampler-set check:** `fx_panel_corner_bottom` TOC 0: `tex0, texNavigation`; `fx_panel_corner_top` TOC 1: `tex0`; `fx_ShadowLeftSeconLevel` TOC 2: `texture`; `fx_shadowmainmenu` TOC 3: `tex0`; `fx_panels` TOC 4: `tex0, tex1`; `WI_HwShader5` TOC 5: `tex0`; `fx_ShadowLeftFirstLevel` TOC 6: `texture`.

## Decoded bitmap inventory

All 22 bitmap payloads were decoded and byte-count checked. The format code and swizzle are retained exactly as serialized; bytes/pixel is calculated from decoded payload size / width / height and is not used to infer a different API enum.

| Delivery | TOC | Bitmap | Dimensions | Format code | Bytes/pixel | Data index | Decoded payload SHA-256 |
|---|---:|---|---:|---:|---:|---:|---|
| PanelBasic | 0 | `tex_shadowselectionnavi_bitmap` | 256×256 | 3 | 3 | 6 | `1089e9d87fe2b27eb43c35cf5473d3cde0941d0f8f2da09e8f0973e0b9cccf52` |
| PanelBasic | 1 | `tex_shadowmainmenu_bitmap` | 311×542 | 3 | 3 | 3 | `5dec081576131675002ddf2f26af1cc9c6cd28a662d09e2810363805c6f1e08e` |
| PanelBasic | 2 | `tex_panel_corner_bitmap` | 4×64 | 3 | 3 | 1 | `df9c616357e23cc63a42020efef051d3adcdbda03c75ea1f01babbe1213acf4f` |
| PanelBasic | 3 | `tex_panel_bitmap` | 256×256 | 3 | 3 | 5 | `c44d66698f63c62b15f1cc68df94839d0f265a019c9c41aa51d813523d0fb67a` |
| PanelBasic | 4 | `tex_panelNoise_bitmap` | 32×32 | 1 | 1 | 4 | `f1a22e220aab6df647203faaae7f5fa50200d87c61e357aa71fa9b85d1e96f40` |
| PanelBasic | 5 | `tex_edge_bitmap` | 4×64 | 3 | 3 | 2 | `6490f8f3a66486570be493410f7beb9c378f1d3aef649775f50195afd410b481` |
| PanelBasic | 6 | `tex_Shadow_bitmap` | 128×4 | 3 | 3 | 0 | `19ab36552ef74dbc06be058f1af144a4fa1f54b0712daf1810e37365782c90fe` |
| SelectionBar | 0 | `tex_tile_bitmap` | 32×4 | 5 | 4 | 6 | `76dce9615f7a135ebfcce4fd88424aedc29bc8a6b0c414796477e4eefcf4a115` |
| SelectionBar | 1 | `tex_shadow_outer_bitmap` | 64×4 | 3 | 3 | 4 | `a82523943d154cc7713dd6ad9ec88aa26f0f548be042cf1fd5239f498d78d5d4` |
| SelectionBar | 2 | `tex_noise_tile_bitmap` | 64×64 | 5 | 4 | 1 | `63caef5ce9da642bd0d51eaebfa8514900bd791d4c6eb4d7b9d3b96e587cbdab` |
| SelectionBar | 3 | `tex_edge_bitmap` | 4×32 | 3 | 3 | 0 | `a86a5b9f6e927dcb6b5d04876856957ec094d4aabfa9f64548fefb739b8fe4cf` |
| SelectionBar | 4 | `tex_ManubarMask_bitmap` | 128×4 | 3 | 3 | 3 | `be2004212f01bbb6f8daa89fbb75c05a3c6c8264e93d769a83f8817a17ab7c85` |
| SelectionBar | 5 | `WI_Texture2d2_bitmap` | 4×128 | 3 | 3 | 5 | `71e95873889d22d406f3464c7ebb747cfa7042735f915a984974163e1eb5142e` |
| SelectionBar | 6 | `WI_Texture2d1_bitmap` | 325×480 | 3 | 3 | 2 | `8e7084c5a844573e1dff2d70b02e53e305a6bd157f0c6d502d89785bc1fde10a` |
| Functionbar | 0 | `tex_panel_bitmap` | 128×128 | 3 | 3 | 0 | `2168121cc01fcb2e8fd7adee878ff1a96d9034d430751a2b12ceb90f358d7115` |
| Functionbar | 1 | `tex_shadowmainmenu_bitmap` | 327×494 | 3 | 3 | 3 | `05e8b0b12a31b661996d14e0f129e0f877933e664edcc7d77b9c8d6e11133936` |
| Functionbar | 2 | `tex_panel_corner_bitmap` | 8×128 | 3 | 3 | 1 | `dda594b2a7a0426d80437d1c4ee5fb12db07681bb49d088de98874ce4ee4c303` |
| Functionbar | 3 | `tex_edge_bitmap` | 8×256 | 3 | 3 | 2 | `64f5194763a9f031d6fd81396da0265968d96a8b5a004a9f74e70f52e19405d3` |
| Functionbar | 4 | `tex_TriangleNavigation_bitmap` | 502×548 | 3 | 3 | 4 | `23a9aefe54b04c1a68864416c36f37310ab92522116d76141900e348380b5126` |
| Functionbar | 5 | `WI_Texture2d2_bitmap` | 256×8 | 3 | 3 | 6 | `37b455a04c0b93b8190fa9ef8e4032b3cdffd74399701b6f2cc3ea1ea950514c` |
| Functionbar | 6 | `tex_ShadowLeft_bitmap` | 128×8 | 3 | 3 | 7 | `d8f07563c67253b3917f5bbd391964817429ae2d73ecec9909edb412068dd7af` |
| Functionbar | 7 | `WI_Texture2d1_bitmap` | 8×128 | 3 | 3 | 5 | `2867ea5a30f214909f0b839364cd41d8b60902b213e47066a62a150f90f93f9a` |

## Input file hashes

| Delivery | scene.pbx | effects.res | effects.res.ids | bitmaps.res | bitmaps.res.ids |
|---|---|---|---|---|---|
| `id8_panel_basic` | `79599b1ef5dd6d9e12fd8fc191e0bd9ebba02c46bac66819bd3612392c2cbd52` | `76dd5a1112178d5d5be194a27521632302c9211ef0a60c5f0b323c08d54106f6` | `f35be0255c129bebc4ed115da409caa456928d1f1857a2e0861b2509047a7f68` | `2447eac2fec8b7373d3920ebd2feaed69ea2085511e9a400ca07b4af06c9a1dd` | `fbf3d0bc476dff84f409bbd65e6c43272196ea8308f7108b1391ea673952ca3d` |
| `id8_panel_selectionbar` | `4cd79a456cb33882d9e162f82768e47d46fa871f17e17cf40cca49436ef0dcdd` | `03cf70b1827a5839a4c0eac2ff5fe7cb60649dd66f8e7c981db1cb673546affc` | `23fd79867674bd3aa6fd7a30b1083789c4d84ff6000d32e65c05c1eca8bcef80` | `91fa04bf9a8c82339da48fbb85473d845b47b4a7d42bdbcee2dd5f3e6a2a5267` | `422b3f56d4fddb5041bd49a72277305af34162b6e3d04f9213be7eb4e11c4fef` |
| `id8_panel_functionbar` | `f6d325113a3a2223c471abb8a8ddf4e5eb056fefd1fc5607d2ce1687156903d6` | `2c62b8ee1aab58a018470723368fe2019b049b5dcbb4dbca5732ca2f9c32175c` | `13ab8a7d087a5c72e31005a37be8131693b39f7b5e6bc5ebf03b7f215e256dfc` | `5bd67bef87ef5fe45d5eee9e50db674722dc8b1d29ce7f0f09b0482550938c01` | `5c59c49c23e799142022b56bd405928fa937e297e0809a8023497f9f3c0e72df` |

## Evidence boundary

**Closed for this source build:**
- Every one of the 21 mesh attachments is connected to its serialized PBX material and effect.
- All 21 effect names resolve to exact main effect TOC entries; all effect payload hashes resolve to their shader source records.
- All 22 bitmap resources resolve from exact semantic `.ids` names to main bitmap TOC entries and decoded pixel payloads.
- All 27 material sampler bindings resolve to exact bitmap resources.
- Every material’s complete sampler set equals the GLSL effect’s declared sampler set; this also resolves Functionbar `panelsShape` (`tex0` + `tex1`), its two separate shadow samplers (`texture`), and the bottom-corner `texNavigation` binding.

**Not established by this resource join:**
- Which PBW graph output is active for every screen/applet state, and the final runtime values delivered to uniforms/faders.
- The final V4 color registry RGBA values and provider precedence.
- Texture channel swizzle interpretation beyond the serialized raw swizzle bytes and decoded byte count; format codes are retained as source integers rather than remapped to guessed API enums.
- Blend/depth/cull state, render-pass boundaries, final camera/projection/viewport mapping and display-unit conversion.
- Pixel parity against an OEM capture.

The decoded bitmap payload hashes and exact GLSL sampler names make the resource inputs reproducible, but they do not prove the final rendered composition. The next step is to finish the PBW parameter graph → material uniform evaluation, then recover render state and screen projection before attempting a reference comparison. No runtime values, RGB colors or screen transforms are invented.

## Reproducibility

Run the decoder against the three extracted package directories:

```bash
python3 research/tools/decode_panel_material_chain.py \
  id8_panel_basic id8_panel_selectionbar id8_panel_functionbar \
  --out research/resources/oem-id8-panel-material-bitmap-toc-map.json
```

The decoder uses Python standard library plus `lz4.block` for compressed bitmap payloads. It validates all joins and exits non-zero on any missing or inconsistent mapping.


## Serialized sampler and material-option state

The material-chain decoder now also preserves the raw state fields serialized in each PBX texture binding and material definition. This extends the evidence without guessing enum semantics.

All 27 texture bindings share:
- binding field 3 = 2
- binding field 4 = 2
- binding field 6 (float32) = 1.0

The remaining two serialized values form two profiles:

| Binding group | Count | Field 7 | Field 8 |
|---|---:|---:|---:|
| Ordinary texture bindings | 23 | 2 | 2 |
| Noise / second-level shadow bindings | 4 | 1 | 1 |

The four field-7/field-8 = 1 bindings are:
- PanelBasic: panelShape / texNoise
- SelectionBar: selectionbarShape / texNoise
- SelectionBar: selectionbarMenubarShape / texNoise
- Functionbar: shadowsecondlevelShape / texture

All other 23 bindings carry 2/2. These values are preserved as raw serialized fields; they are not yet labelled as address modes, min/mag filters or other sampler semantics.

The PBX material options submessage also contains an opaque selector at nested field 2. The selector values observed per mesh are:

| Delivery | Mesh | Raw selector |
|---|---|---:|
| PanelBasic | shadowselectionnaviShape | 1 |
| PanelBasic | shadowSidesShape | 1 |
| PanelBasic | shadowEarsShape | 4 |
| PanelBasic | panelShape | 1 |
| PanelBasic | trianglebotShape | 2 |
| PanelBasic | triangletopShape | 2 |
| PanelBasic | edgeRightLeftShape | 1 |
| SelectionBar | shadowShape | 4 |
| SelectionBar | selectionbarShape | 4 |
| SelectionBar | selectionbarMenubarShape | 4 |
| SelectionBar | triangleShape | 4 |
| SelectionBar | triangleMenubarShape | 4 |
| SelectionBar | edge_rightShape | 4 |
| SelectionBar | shadow_edgeShape | 4 |
| Functionbar | panelsShape | 2 |
| Functionbar | shadowearleftShape | 4 |
| Functionbar | shadowsecondlevelShape | 2 |
| Functionbar | shadowLeftShape | 2 |
| Functionbar | triangletopShape | 2 |
| Functionbar | trianglebotShape | 2 |
| Functionbar | edgesShape | 1 |

The selector values 1, 2 and 4 are recorded without assigning them to blend, depth, cull or material categories. The full raw material-options block and sampler fields are now included in the decoder output for each binding.
