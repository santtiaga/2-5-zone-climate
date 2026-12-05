# MGU22 ID8 climate widget resource map

Source: `MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8` on branch `research/mgu22-resource-id-joins`.

This note records findings from the actual LFS payloads, not Git LFS pointer files. Resource names below are taken from `.pbw`, `.pbx`, `.ids`, and `.attributes` files.

## Identified widgets

| Resource | Widget identifier | Evidence / purpose |
|---|---|---|
| `climatecontrol/id8_climatecontrol` | `WIDGET_CLIMATE_BAR` | Temperature bar with cold/heat gradients and touch regions |
| `climatesliderround/id8_climate_slider_round` | `WIDGET_CLIMATE_ROUND` | Round temperature slider |
| `climatesliderround/id8_climate_slider_round_air` | `WIDGET_CLIMATE_ROUND_AIR` | Round air-distribution control |
| `climatesliderbuttoncursor` | `WIDGET_CLIMATESLIDERBUTTONCURSOR` | Cursor/selection/pressed visual for climate slider |
| `climateplayer/id8_climatePlayer_automatic` | `ID8_WIDGET_CLIMATEPLAYER_AUTOMATIC` | Automatic airflow visualization |
| `climateplayer/id8_climateplayer_manual` | model widget (name in PBW) | Manual airflow / seat climate visualization; contains `2ZoneClimate` |
| `climatebarbuttons/id8_ClimateBarButton1zone` | `WIDGET_CLIMATE_BAR_BUTTON_1ZONE` | One-zone bar button |
| `climatebarbuttons/id8_ClimateBarButton2zone` | `WIDGET_CLIMATE_BAR_BUTTON_2ZONE` | Two-zone bar button |
| `climatedrawertoggle/id8_climatedrawertoggle` | `WIDGET_CLIMATEDRAWERTOGGLE` | Climate drawer toggle / segment indicator |
| `climatemenubackground/id8_climatemenubackground` | `WIDGET_CLIMATEMENU_BACKGROUND` | Climate menu background |
| `id8_panel_climate_drawer` | `WIDGET_PANEL_CLIMATEDRAWER` | Drawer panel and shadow |
| `widgetasset/deliveries/panel/id8_panel_climatearea` | `WIDGET_CLIMATEAREA` | Climate area panel surface |

## Confirmed runtime-facing parameters

### Round temperature slider

`WIDGET_CLIMATE_ROUND` exposes:

- `AutomaticMode`, `Cooling`, `Heating`, `CurrentState`
- `IsEditMode`, `NumSegments`
- `Opacity`, `Darken`, `SizeX`, `Active`, `ReflectionOpacity`
- color/content slots for cold, hot, neutral and bright states

The scene separates the base/background, reflection layers, outline, progress arc, outer/inner glow, progress outline, and division geometry. The mesh attribute manifest includes a 3,913-entry position array and a 1,935-entry index array for the main circular progress/outline geometry. These are native 3D meshes, not a single bitmap.

### Air distribution round control

`WIDGET_CLIMATE_ROUND_AIR` exposes:

- `Body`, `Defrost`, `Foot`, `Left`, `DefrostVisible`
- `Automatic`, `Dynamic`
- `Opacity`, `Darken`, `SizeX`, `ReflectionOpacity`

The scene contains distinct geometry for `airControl/foot`, `airControl/body`, `airControl/defrost`, and `airControl/driver`, in addition to the round background/progress/reflection layers. This confirms that the distribution symbols are independently controlled scene elements.

### Linear temperature bar and cursor

`WIDGET_CLIMATE_BAR` exposes `Progress`, `Heat_Touch`, `Cool_Touch`, `CenterGap`, `SizeBarZ`, `Pulse`, and `Composition`, alongside cold/hot content slots. The scene has separate cold and heat gradient meshes and corresponding touch meshes.

`WIDGET_CLIMATESLIDERBUTTONCURSOR` exposes `Cursored`, `IsPressed`, `IsSelected`, `Width`, and `Opacity`. Its scene has separate `cursored`, `pressed`, `active`, and `frame` shapes. This is a strong candidate for the selected marker/handle visual, but the exact relationship to the user's web-app marker still needs app-level binding evidence.

### Automatic and manual airflow views

The automatic player exposes `LeftHandDrive`, `LevelWindscreen`, `LevelCoDriverLower`, `LevelCoDriverUpper`, `LevelDriverLower`, and `LevelDriverUpper`. The scene splits the illustration into driver upper/lower, co-driver upper/lower, middle, background and foreground layers.

The manual player contains `2ZoneClimate`, `WindscreenActive`, `AnimationLevelWindscreen`, `AnimationLevelLeft`, `AnimationLevelRight`, left/right upper/lower seat active states, touch-feedback states, and left/right seat heating/ventilation states. Its resource names distinguish airflow states `OFF`, `ON`, and `PR` and include separate window and stroke layers.


## Decoded static climate illustration textures

The `assetDB/00_Baukasten/Illustrations/Static` tree contains independent full-resolution variants:

- `CID_CP_Climate_TemperatureAdjustmentUpperBody_Cool_Driver_LHD/RHD`
- `..._Medium_Driver_LHD/RHD`
- `..._Warm_Driver_LHD/RHD`
- equivalent `Cool/Medium/Warm_Codriver_LHD/RHD` variants

Their `wbitmaps.res` files use the RAMSES 27 texture descriptor with an LZ4-compressed pixel block. The descriptor provides width, height, format, uncompressed/compressed sizes, and blob offset. These climate illustration textures decode to **1584 × 764 RGBA** images. The file names confirm that the artwork is pre-rendered separately for cold/neutral/warm, driver/passenger, and LHD/RHD combinations; it is not one generic illustration recolored at runtime.

The same descriptor layout is used by small `assetDB/icons/class_default` climate glyphs (84 × 84). A separate `bitmaps.res` container used by 3D widget deliveries has a hash/offset index and needs a different parser; do not treat it as the simple `wbitmaps.res` layout.


## Geometry inventory from mesh attribute manifests

The mesh attribute manifests provide exact topology counts even before the binary `.ctm` vertex arrays are decoded:

- Round slider `id8_climate_slider_round`: the circular progress/background, outline, progress, outer/inner glow and division layers share a dense **3,913-vertex / 1,935-index-entry** topology. The left/right outline segments are separate **200-vertex / 100-index-entry** meshes; reflection/background plates are four-vertex quads.
- Slider cursor `climatesliderbuttoncursor`: separate `cursoredShape`, `pressedShape`, `frameShape`, and `activeShape` meshes, each **4 vertices / 2 index entries**. The scene uses separate shader/material states and opacity/color uniforms for these four states.
- Linear temperature indicator `id8_climatecontrol`: separate cold/hot gradient meshes and cold/hot touch meshes, each with **12 vertices / 6 index entries**. The actual cold and hot touch areas are therefore independent meshes rather than one shared hit rectangle.

The `.ctm` vertex/index payloads remain inside the RAMSES `meshes.res` container. The manifests establish the topology, but exact coordinates still require decoding those payloads.


## Exact RAMSES 27 mesh decode — vertex arrays and topology

The compact `meshes.res` container has now been decoded using the repository's `tools/decode_ramses_27_compact_meshes.py` reader. The decoder joins each `.attributes` semantic ID to the main TOC, resolves the descriptor hash, decompresses the LZ4 blocks, and validates each array length against its declared type/count. This is the actual vertex/index data, not an estimate from the sidecar.

### Circular temperature slider

Resource: `id8_climate_slider_round`

- 39 main TOC entries, 39 descriptors, 45 attribute declarations.
- Main radial meshes (`progress_backgroundShape`, `outline_roundShape`, `progressShape`, `progress_outlineShape`, `divisions...`) each contain **3,913 vertices and 5,805 UInt16 indices = 1,935 triangles**.
- The previous inventory's “1,935 index entries” wording was incorrect: 1,935 is the triangle count; the decoded index array has 5,805 entries.
- Main radial bounds: X = −125.7048…+125.6871, Z = −91.4262…+125.6071, Y = 0.
- Outer/inner glow meshes have the same 3,913-vertex / 1,935-triangle topology, with bounds X = −149.9123…+149.8935 and Z = −108.9862…+149.7840.
- `outline_leftShape` and `outline_rightShape` are distinct 200-vertex / 100-triangle meshes; `outline_midShape` is a four-vertex / two-triangle quad.
- Background/reflection/reflection-frame/reflection-mid are independent quads.

### Air-distribution circular slider

Resource: `id8_climate_slider_round_air`

- 27 TOC entries, 27 descriptors, 27 attribute declarations.
- Reuses the same 3,913-vertex / 5,805-index radial progress/background and outline geometry.
- Adds separate `defrostShape`, `bodyShape`, and `footShape` components, plus `dynamicBalancedShape`, `bg_glowShape`, `driverShape`, and `reflection_glowShape`. These are four-vertex quads with independently addressable scene nodes/material states.
- Left and right outline segments remain separate 200-vertex / 300-index arrays (100 triangles each).

### Linear climate-control indicator

Resource: `id8_climatecontrol`

- 20 TOC entries, 20 descriptors, 20 attribute declarations.
- Cold and heat gradients are separate meshes: each has 12 vertices and 18 indices (6 triangles).
- Their touch regions are separate from the visible gradients and also have 12 vertices / 18 indices each. In particular, the cold touch mesh extends to X ≈ −30.5 while its visible gradient begins around X = −0.5; the heat touch mesh extends to X = −27 while its visible gradient begins around X = −1. This is important for reproducing the actual hit areas rather than using the visible fill as the touch target.
- The base is a separate four-vertex / two-triangle quad.

### Cursor geometry

Resource: `climatesliderbuttoncursor`

- Four independent cursor states: `cursoredShape`, `pressedShape`, `frameShape`, and `activeShape`.
- Each state decodes to the same quad: X = −130…+130, Z = −52…+52, six indices / two triangles; UVs span the full 0…1 range.
- The four states are not four different outlines in geometry; their visual differences are controlled by separate scene/material/effect state.

### Shader recovery

### Recovered GLSL behavior (not just shader names)

The recovered vertex/fragment pairs reveal the rendering contract:

- `fx_progress`: `u_progress` controls the visible progress edge through the interpolated texture V coordinate; `u_Scale` shifts the texture U coordinate. It is not simply a shader-side arc-length calculation.
- `fx_progress_outerglow` and `fx_progress_innerglow`: use the same progress edge and additionally multiply alpha by `u_Glow`; they are separate passes, not one glow effect baked into the progress texture.
- `fx_divisions_Lieber_einzel_elemente_bauen`: `u_segments` controls repeated division marks using `fract(uv.x * u_segments)`; the shader computes a gap around each segment boundary. Mark width varies with `u_Scale`. Thus `NumSegments` in the widget contract maps naturally to the shader's segment-count input, while the actual dashes are generated in the fragment shader.
- `fx_progress_background`: has distinct `u_Scale`, `u_offscale`, and `u_heating` inputs. Heating shifts and compresses the texture's V coordinate differently from cooling; the cold/hot visual is not only a color swap.
- All these shaders also apply the RAMSES scroll-area fade mask using the world-space X/Z position. Recreating only the visible shader math without the scroll mask can produce edge differences when the widget is clipped/faded by its parent.
- The common visual state includes `u_Opacity`, `u_ContainerActiveLike`, and `u_DarkenValue`; the active-like state darkens the sampled color independently of progress.

This gives a concrete implementation path: use the decoded 3D arrays as static geometry, preserve the individual shader passes, and drive progress, segment count, heating/cooling offset, scale and opacity as separate uniforms.

The round slider's 14 named effects were also resolved from `effects.res` and `effects.res.ids` against the shader descriptors in `meshes.res`. Names include `fx_progress`, `fx_progress_outline`, `fx_progress_background`, `fx_progress_outerglow`, `fx_progress_innerglow`, `fx_outline_round`, `fx_outline_left`, `fx_outline_mid`, `fx_reflection`, `fx_reflection_frame`, `fx_reflection_mid`, `fx_glow`, and `fx_background`. Each effect contains a vertex/fragment GLSL pair.

The radial shape is therefore a real multi-layer mesh with independent progress, outline, division, glow, reflection and background passes. A faithful implementation should preserve these separate layers and use the recovered vertex geometry, rather than approximating the dial with CSS borders or a single SVG arc.

## One-zone / two-zone distinction

The filesystem contains separate `WIDGET_CLIMATE_BAR_BUTTON_1ZONE` and `WIDGET_CLIMATE_BAR_BUTTON_2ZONE` assets. Their parameter sets are nearly identical (`Heat`, `TowardsRight`, `SizeBarZ`, `IsPressed`, cold/hot content slots); the two-zone variant has an additional gradient mesh. The manual climate player also contains an explicit `2ZoneClimate` parameter.

This is evidence that the ID8 renderer has distinct one-zone and two-zone presentation paths. It does not, by itself, establish how the IHKA ECU's raw values map to those UI parameters.

## Climate drawer

`WIDGET_PANEL_CLIMATEDRAWER` uses B1/B2/B3 and E1-E4 content layers, with `Anim_Movement_Panel`, `Anim_Opacity_Shadow`, and `Anim_Opacity_Panel`. The separate toggle widget has `Segments` and `SegmentsActive`, with `u_oneSegment`, `u_noSegment`, and `u_CutRight` scene uniforms.

## Important scope limitation

The extracted `oap_fs/.../rhmiData/uiDescriptions/ID8/application.xml` and `uiDescription.json` are the generic OAP MainApp shell (update consent, release notes, low disk space, service menu). They are **not** the climate application's binding description. Do not use them to infer climate state IDs or IHKA signal mappings.

## Next investigation

1. Locate the ID8 application/controller package that instantiates these widget assets and binds the parameters above.
2. Trace the climate app's state/data identifiers into the resource IDs and IHKA signal/channel definitions.
3. Decode the RAMSES `.res` texture and mesh payloads to reproduce exact geometry, dimensions, and artwork rather than approximating them.
