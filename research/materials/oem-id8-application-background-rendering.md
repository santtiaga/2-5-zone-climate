# OEM ID8 application backgrounds — rendering families and shader behavior

**Status:** source-level rendering paths decoded for the panel/background deliveries present in `Archive_id8_panel_.zip`. This is a renderer study, not a pixel-parity claim.

**Build:** RAMSES 27.0.140 / GitHash 30966.  
**Source archive:** `Archive_id8_panel_.zip` (22 panel delivery directories; 188 archive entries).  
**Method:** protobuf scene traversal → mesh attachment/material → effect TOC and GLSL payload → material sampler → bitmap TOC/payload. The source archive includes actual RES/PBX/PBW bytes for the listed deliveries. A separate SWFK filesystem inventory establishes the wider asset-store topology, but does not itself contain all binary payloads.

## 1. First distinction: page background versus panel background

ID8 does not use one universal “app background” texture.

There are at least three layers which must not be conflated:

1. **Applet/page composition** — the PBA and shared PBW tree decide which widgets and panels exist, their sizes, state, and which panel type is requested.
2. **Panel/background delivery** — a panel type selects a dedicated RAMSES scene with its own meshes, materials, effects, masks and shadow geometry.
3. **Application content surface** — an app-specific widget may draw a background of its own (for example ClimateArea, Climate Drawer, Climate Round), independently of the surrounding panel chrome.

The common `PanelBackground.pbw` routing already recovered in the research set selects different deliveries for default/specialcharacters, selectionbar, functionbar, statusbar, popup, overlay and toolbelt variants. That routing is a renderer-family selection, not merely a color-theme switch. See [the panel material reconstruction](id8-panelbasic-selectionbar-functionbar-material-reconstruction-2026-12-03.md).

## 2. Decoded background families

The following table summarizes the scene and shader paths recovered from the source deliveries. Mesh/binding counts are static source counts, not visible-screen draw-call counts after runtime visibility filtering.

| Delivery | Meshes | Texture bindings | Background construction |
|---|---:|---:|---|
| `id8_panel_basic` | 7 | 8 | RGB mask + three external colors + separate noise; independent corner, edge and shadow meshes |
| `id8_panel_selectionbar` | 7 | 10 | Tile RGB mask + noise; separate menubar mask, triangles, edge and shadow |
| `id8_panel_functionbar` | 7 | 9 | Panel surface plus separate multi-level shadow/triangle/edge surfaces |
| `id8_panel_popup` | 5 | 11 | Tile RGB mask/noise, two triangle mask paths, independent shadow and four edge masks |
| `id8_panel_statusbar` | 2 | 2 | Procedural horizontal color interpolation + noise; shadow is a separate mask pass |
| `id8_panel_tiles` | 10 | 13 | Tile mask/noise plus separate navigation tile, left/right/top/bottom edge and corner shaders |
| `id8_panel_toolbelt` | 5 | 7 | RGB panel mask and generated noise; separate triangle and line/edge geometry |
| `id8_panel_toolbelt_8_2` | 1 | 3 | One composite surface; three source textures, many color uniforms, animated gradients/glows, cutoff and moving shadow |
| `id8_panel_appicondragbackground` | 1 | 1 | Texture blue channel interpolates two external colors; alpha is modulated by scroll-area fade |
| `id8_panel_climate_drawer` | 2 | 1 | Main surface is a procedural multi-stop UV gradient; separate texture-masked shadow |
| `id8_panel_climatearea` | 1 | 1 | Narrow RGB mask texture blended with two external colors and a vertical reduced-state gradient |
| `id8_panel_weatherwidget_overlay` | 10 | 48 | Weather-condition corner illustrations, day/night variants, alpha compositing and independent edge masks |
| `id8_panel_widget` | 2 | 4 | Generic masked panel + noise and a separate navigation edge |
| `id8_panel_widget_overlay_element` | 6 | 10 | Separate top/bottom navigation triangles, normal triangles and edges |
| `id8_panel_banner` | 1 | 1 | Shadow/color mask: red and blue channels weight two external colors |
| `id8_panel_welcome_goodbye` | 1 | 1 | Full-size RGB color mask weights three external colors; geometry is parameterized by angle and dimensions |

The 21 meshes in PanelBasic, SelectionBar and Functionbar have a separate complete 21/21 mesh → material → effect → sampler → bitmap join report. The counts above additionally cover other panel deliveries in the archive; not every delivery has yet been geometry-array and render-state validated.

## 3. How the main surface shaders actually draw

### 3.1 PanelBasic / Tile-family masked material

The panel/tile mask is not a finished visible bitmap. Its channels select material colors:

- PanelBasic: green weights ColorA, red weights the active-dependent middle color, blue weights the active-dependent highlight color.
- Tile-family shaders use their own channel order (for example `fx_tile` in the tile delivery weights base/mid/high from blue/red/green).
- A separate low-resolution noise texture perturbs RGB.
- Opacity and navigation-transparency are separate shader inputs.
- The panel body, corners, edge strips and shadows are separate scene attachments.

Therefore a browser recreation should preserve the channel semantics and the separate geometry branches. Applying the mask image as a normal background image, or replacing all corners/edges/shadows with CSS border-radius and box-shadow, changes the material.

### 3.2 StatusBar: a generated gradient, not a color bitmap

The `id8_panel_statusbar/fx_panel` fragment shader directly evaluates:

`mix(u_color, u_color1, uv.x)`

It then adds the sampled noise texture scaled by `correctionSteps/255` and applies opacity. The shadow is a different mesh/effect and uses the red/blue channels of `tex_panel_shadow_bitmap` with `u_shadow`.

This is a simple but important example: the panel's main color transition is generated from UV and two runtime colors; the texture binding on the main material is noise, not the visible panel image.

### 3.3 AppIconDragBackground: color mask plus scroll clipping

`id8_panel_appicondragbackground` contains one `backgroundShape` mesh and one `fx_background` effect. The fragment shader samples `tex_background_bitmap`, interpolates `u_Color1` and `u_Color2` using the sample's blue channel, and multiplies alpha by both `u_opacity` and a two-axis fade value.

The vertex shader also:
- expands the mesh from `u_SizeX/u_SizeZ` using per-vertex color channels;
- transforms positions into scroll-area space;
- evaluates `u_ScrollAreaFadeParameters` and `u_ScrollAreaDirection`.

So the background is not a static rectangle: its clipping/fade follows the scroll-area transform and parameters.

### 3.4 Climate Drawer: fully procedural surface with seven color inputs

`id8_panel_climate_drawer/fx_panel` has **no sampler declaration** in the main panel fragment shader. The background is synthesized from UV and seven RGBA uniforms:

- `u_Color1`, `u_Color2`, `u_Color3` form the main vertical multi-stop gradient;
- `u_Color4`/`u_Color5` form the top-edge gradient;
- `u_Color6`/`u_Color7` form the bottom-edge gradient;
- edge masks are gated by `v_SizeZ`;
- `u_anim` produces an animated vertical alpha reveal;
- opacity is applied after compositing;
- a small procedural random term adds surface variation.

The companion `fx_Shadow` is separate and uses `tex_shadow_bitmap` (51×51 in this source package) as a red-channel alpha mask, with a fixed 0.825 multiplier before widget opacity.

This is strong evidence that the Climate Drawer background should be reconstructed as a shader/material layer, not by stretching a bitmap or approximating it with a CSS linear-gradient alone. The exact seven runtime color values and animation curve still need their PBW/provider joins.

### 3.5 ClimateArea: two-color mask with a reduced-state blend

`id8_panel_climatearea/WI_HwShader5` samples `WI_Texture2d3_bitmap` (8×120). Blue and red channels weight `u_Color` and `u_Color1`. A vertical smooth-step creates a two-color dim gradient; `u_reduced` blends the normal mask result toward that gradient. `u_Opacity` controls final alpha.

The bitmap is a narrow mask strip, not a 120-pixel-tall finished panel illustration.

### 3.6 Toolbelt 8.2: a composite animated material

The `id8_panel_toolbelt_8_2/fx_panel` material binds three 360×120 bitmaps:

- `tex0` → `WI_Texture2d11_bitmap` (mask);
- `tex01` → `WI_Texture2d3_bitmap`;
- `tex02` → `WI_Texture2d4_bitmap`.

The shader composes several distinct layers:
- a multi-stop background gradient controlled by `u_Color2`–`u_Color4`, `u_Rotate`, `u_BGGrad01` and `u_BGGrad02`;
- a second rotated gradient controlled by `u_Color10)–`u_Color13` and the mask's red channel;
- four glow contributions selected by RGB channels of the two auxiliary textures and colored by `u_Color5)–`u_Color8`;
- a cutoff gradient using `u_CutoffPos`, `u_CutoffOffset` and `u_CutOffBias`;
- moving line and background masks driven by `u_movement` and `u_movement_line`;
- a generated edge shadow using `u_Color9` and `u_ShadowVis`;
- premultiplied normal blending and a final procedural noise term.

This is not equivalent to a static gradient image. It is a single mesh with a layered shader composition and animated runtime uniforms.

### 3.7 WeatherWidget overlay: condition/day/night-driven artwork

The weather overlay uses distinct top/bottom corner meshes and effects for:
- day transparent variants;
- night transparent variants;
- additive hail overlays;
- left/right edge masks.

The transparent day/night shaders sample multiple weather-state textures (clear sky, cloudy, fog, hail, heavy/light rain, snow, sun-clouds, thunder rain/snow). Each texture contributes through its own weather-state uniform; the effect combines the resulting RGBA layers and applies opacity, cut-corner masks and scroll fade.

The additive hail effect separately combines day and night hail layers. This overlay is therefore a state-driven illustration system, not a single static weather background. The decoded scene binds 48 sampler inputs across the ten mesh attachments.

## 4. A separate example: Climate Round widget background

The round climate slider is a widget delivery, not a panel delivery. Its scene contains a distinct `backgroundShape` → `mat_background` → `fx_background` → `tex_background_bitmap` chain. The bitmap is 208×176 RGB (main bitmap TOC 1 in the recovered build). Reflection, outline, progress background, glow, progress and tick marks are independent scene branches with their own effects and masks.

That establishes a useful design rule: even when a widget has an object named `backgroundShape`, it is only the first layer in a multi-mesh widget composition; it is not necessarily the app/page background.

See [the exact climate-round scene bindings](oem-climate-round-scene-bindings.md) and [the exact effect/bitmap TOC map](../resources/oem-climate-effect-toc-map.md).

## 5. What can be implemented faithfully now

Confirmed from decoded source:
- separate panel delivery selection and mesh branches;
- the channel roles of the decoded masks for the listed shaders;
- exact sampler names and their bitmap resource joins where listed;
- procedural versus texture-driven construction for StatusBar, AppIconDragBackground, Climate Drawer, ClimateArea and Toolbelt 8.2;
- weather overlay's day/night and weather-state texture families;
- the separate climate-round background/reflection/progress scene branches.

Do not hardcode the following yet:
- final RGB/RGBA colors supplied through PBW external parameters or V4 color registries;
- live opacity, scroll-area fade parameters, `u_anim`, weather state weights, toolbelt movement/rotation/cutoff values;
- final blend/depth/cull state and render pass order for every delivery;
- screen-space projection/camera mapping and pixel parity against an OEM capture.

The V4 panel color registry recovery is tracked separately in [the V4 registry dependency map](../resources/oem-id8-panel-v4-colorregistry-resolution.md).

## 6. Source coverage and limitations

- The panel archive contains 22 delivery directories, not the complete 14,380-entry SWFK inventory or the complete 1,714-file widgetasset store.
- The filesystem inventory establishes two distinct resource stores: `id8/assetDB` (9,272 files) and `id8/widgetasset` (1,714 files). `assetDB` includes icons, Baukasten illustrations and high-detail assets; `widgetasset` contains scene-based widgets, panels, meshes, effects and bitmaps.
- This report does not claim that every PBA page background or every application-specific background in the complete filesystem has been decoded. In particular, the standalone `climatemenubackground` delivery and the full `assetDB` app illustration/background catalog still require their source payload joins.
- Some archive deliveries are partial or contain resource variants that the current generic decoder does not yet validate end-to-end. Treat a missing/failed decode as unresolved, not as evidence that the resource is unused.

## 7. Next steps

1. Join `PanelBackground.pbw` and each applet PBA to the exact selected delivery and external color-provider graph.
2. Recover the seven Climate Drawer colors and `u_anim` source from PBW bindings and the matching provider; then render its exact shader against a verified OEM capture.
3. Decode `climatemenubackground` and the generic blur/media background deliveries from the full widgetasset source.
4. Join `assetDB` background/illustration packages to applet references, including the relevant `wbitmaps.res` formats.
5. Recover blend/depth/cull and render-pass state for the background families before claiming final compositing parity.
