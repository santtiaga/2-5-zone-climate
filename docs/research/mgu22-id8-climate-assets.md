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
