# MGU22 PanelBasic, SelectionBar and Functionbar material reconstruction — 2026-12-03

## Scope and evidence

This report consolidates decoded scene graphs, GLSL, bitmap manifests and common PBW logic into a renderer-oriented specification for the visual surfaces of running ID8 applications. It excludes Start Menu/Tiles as a design target.

Evidence sources:
- `id8-panel-geometry-materials-applet-joins-2026-12-02.md`
- `id8-panelbackground-type-asset-joins-2026-12-03.md`
- `id8-stage-panel-shader-mesh-decode-2026-12-03.md`
- `id8-shared-app-chrome-widget-contracts-2026-12-03.md`
- `id8-shared-widget-pbw-logic-joins-2026-12-03.md`
- `id8-functionbar-shader-pbw-color-joins-2026-12-03.md`

The report distinguishes shader behavior that is decoded from material inputs whose exact runtime values are not yet joined. It does not claim pixel parity before those values and reference captures are available. The static mesh → material → effect → sampler → bitmap resource chain is now fully joined for the 21 target meshes; see [the exact TOC and sampler map](oem-id8-panel-mesh-material-sampler-bitmap-joins.md). Runtime PBW graph evaluation, V4 registry values and final render state remain separate unresolved stages. The PBW uniform-source join is now complete for all 21 mesh objects (130 material bindings, 67 graph connections, zero active unresolved shader uniforms); see [the PBW uniform-source report](oem-id8-panel-pbw-uniform-source-joins.md). Graph outputs themselves are not yet numerically evaluated.

## 1. PanelBackground routing: choose the correct material first

The common `PanelBackground.pbw` routes panel types to distinct deliveries:

| PanelType | Delivery | Renderer family |
|---|---|---|
| default / specialcharacters | `id8_panel_basic` | PanelBasic |
| selectionbar | `id8_panel_selectionbar` | SelectionBar |
| functionbar / functionbarNoShadowEars | `id8_panel_functionbar` | Functionbar |
| statusbar | `id8_panel_statusbar` | StatusBar |
| popup | `id8_panel_popup` | Popup |
| overlay | `id8_panel_widget_overlay_element` | Overlay |
| toolbelt / toolbelt_8_2 | separate deliveries | Toolbelt variants |
| banner / welcome-goodbye | separate deliveries | Banner / welcome-goodbye |

Do not use one generic panel CSS class with different colors. The delivery choice changes mesh topology, masks, edge treatment, corner assembly and shader family. Functionbar is not Toolbelt; Toolbelt 8.2 is not a recolor of standard Toolbelt.

## 2. PanelBasic: shader and render graph

### 2.1 Render branches

The decoded `id8_panel_basic` scene contains independent branches:

1. main `panelShape` using `mat_panel`;
2. top cut-corner shape;
3. bottom cut-corner shape;
4. left/right edge geometry;
5. navigation-selection shadow;
6. side shadows;
7. main-menu ear shadows.

The main panel is a four-vertex quad. Top and bottom cut corners are separate seven-vertex meshes. Edge and shadow branches have their own geometry/effects. The main panel, corners, edge and shadows must be independently positioned and independently switchable. The "ear" shadows are a distinct geometry branch, not a generic box-shadow setting.

### 2.2 Main panel shader: decoded behavior

Source: `fx_panel.frag`.

The 256×256 panel bitmap is an RGB material mask, not a finished visible panel texture. For each sampled pixel:

- green channel weights base color `u_ColorA`;
- red channel weights the middle layer;
- blue channel weights the highlight layer;
- middle color is `mix(u_ColorA, u_ColorB, u_ContainerActive)`;
- highlight color is `mix(u_ColorA, u_ColorC, u_ContainerActive)`;
- output alpha is derived from the sum of the three mask channels;
- opacity and navigation-transparency reduce the resulting alpha;
- a separate 32×32 single-channel noise texture adds subtle material variation;
- final color is gamma-adjusted with gamma 2.2.

Conceptual layer equation (notation only; retain source shader's exact normalization and ordering when porting):

```text
middle = mix(ColorA, ColorB, ContainerActive)
highlight = mix(ColorA, ColorC, ContainerActive)
rgb = maskGreen * ColorA
    + maskRed * middle
    + maskBlue * highlight
alpha = (maskGreen + maskRed + maskBlue)
        * Opacity
        * NavigationTransparencyFactor
rgb = applyNoiseAndGamma(rgb, noise, 2.2)
```

The equation above communicates the channel roles. It is not a replacement for the original GLSL's precise clamp, precision, gamma and alpha operations. Port the original shader expression rather than implementing the pseudocode literally.

### 2.3 Geometry and PBW behavior

PanelBackground exposes panel type, composition, dimensions, opacity, container-active, navigation transparency, corner size, corner visibility, second-level width and shadow controls.

PBW logic confirms left/right corner regions depend on widget width/height, per-panel minimum-size X/Z thresholds and the corresponding corner-visible flags. Therefore:
- corner visibility is conditional, not a static CSS radius;
- the corner profile is a separate mesh/material;
- the left and right sides can differ;
- shadow, ear-shadow and navigation-selection shadow are separate features.

### 2.4 Required browser component tree

Recommended semantic render tree:

```text
PanelBasic
├── ShadowSelectionNavigation
├── ShadowSides
├── ShadowEars [conditional]
├── PanelBody [RGB mask material]
├── CornerTop [conditional]
├── CornerBottom [conditional]
└── EdgeLeftRight
```

Each child receives the same normalized panel geometry context but its own visibility, transform, mask, opacity and material inputs. Do not flatten these children into one pseudo-element.

### 2.5 Inputs: confirmed versus unresolved

**Confirmed inputs/contracts:** ColorA/B/C, ContainerActive, opacity, navigation transparency, dimensions, corner size/visibility, shadow flags/strength/width.

**Confirmed asset dimensions:** panel mask 256×256; noise 32×32; navigation-selection shadow 256×256; side-shadow texture 311×542; corner/edge strips include 4×64 and related small strip assets.

**Not yet joined:** exact applet-specific RGBA values for PanelBasic ColorA/B/C; runtime provider/version for the corresponding V4 keys; exact PBW-transformed screen dimensions and corner thresholds for the target running app.

Do not substitute candidate PTC colors or climate-specific values without a verified provider join.

## 3. SelectionBar: layered navigation material

### 3.1 Scene graph

The decoded SelectionBar scene contains:
- main tile surface (`mat_tile`);
- separate menubar tile (`fx_tileMenubar`);
- normal and menubar triangle/cut-corner assemblies;
- right edge strip;
- outer shadow;
- separate shadow edge.

This is a dedicated navigation surface, not a standard PanelBasic panel with buttons placed on top.

### 3.2 Shader and bitmap inputs

The base tile shader exposes size, noise size, three colors, opacity and navigation transparency. Its mask channels are independently assigned to three material colors; a separate noise texture perturbs the result.

The menubar tile uses its own mask and alpha. Triangle and edge materials expose independent color uniforms and masks. The scene uses dedicated inputs:
- `tex_tile_bitmap` 32×4;
- `tex_ManubarMask_bitmap` 128×4;
- `tex_edge_bitmap` 4×32;
- `tex_shadow_outer_bitmap` 64×4;
- `tex_noise_tile_bitmap` 64×64;
- WI textures 325×480 and 4×128.

The narrow dimensions are intentional mask/strip data. Do not stretch them as finished visible artwork.

### 3.3 State and layout are separate from material

The SelectionBar PBW owns `Opacity`, `SizeX`, `SizeZ`, `CornerSizeZ`, `ContainerActive`, `NavigationTransparency`, `List`, `MenubarLeft` and `MenubarRight`.

Shared widget logic adds:
- background override selection between override/overriding/default panel references;
- back-area mode-dependent left arrow width and border offset;
- arrow visibility based on focus distance and navigation state;
- statusbar back-arrow visibility/geometry;
- Default/List/Player background modes;
- five-element layout branch based on visible item count.

Recommended render tree:

```text
SelectionBar
├── OuterShadow
├── MainTile
├── MenubarTile [optional]
├── Triangle [optional]
├── MenubarTriangle [optional]
├── RightEdge
├── ShadowEdge
├── BackArea [independent shared component]
├── NavigationCursor [independent state]
└── Items [count-aware layout]
```

Do not conflate active, focused and selected. Do not infer that the filled icon file is necessarily the OEM selected state; the standard icon child does not expose a proven selected-image input.

### 3.4 Unresolved values

The decoded material graph establishes the separate shader families and inputs, but exact applet-level runtime colors, background override values, focus/cursor animation curves and the selected-state icon provider remain unresolved. Keep these as explicit inputs, not guessed hardcoded colors.

## 4. Functionbar: distinct material and multi-level geometry

### 4.1 Confirmed PBW defaults

The hydrated Functionbar delivery's widget PBW identifies `WIDGET_PANEL_FUNCTIONBAR` and exposes:
- Opacity = 1
- SizeZ = 60
- SizeX = 605
- ContainerActive = 1
- Composition = 0
- ShadowEarLeft = 1
- ShadowLeft = 1
- CornerSizeZ = 300
- NavigationTransparency = 0
- OffsetX = 132
- SecondLevel = 0

These are source widget units/defaults, not browser CSS pixels. Apply the PBW transforms and mesh-space geometry before deriving screen-space dimensions.

### 4.2 Shader channel composition

The Functionbar mesh uses `fx_panels.vert` and `fx_panels.frag`.

Vertex shader:
- linearizes ColorA/B/C;
- derives middle color by mixing A→B using ContainerActive;
- derives highlight color by mixing A→C using ContainerActive.

Fragment shader:
- samples two RGB mask textures;
- green selects base color;
- red selects middle color;
- blue selects highlight color;
- `uv2.x` selects between the two panel layers;
- alpha is multiplied by opacity, second-level opacity and navigation transparency;
- shader noise is added before gamma correction.

Confirmed PBW token bindings:

| Uniform | Registry key |
|---|---|
| `u_ColorA` | `Content_Panel_P1_V4` |
| `u_ColorC` | `Content_Panel_P2_V4` |
| `u_ColorB` | `Content_Panel_P3_V4` |
| edge `u_Color1` | `Content_Panel_Edge_E1_V4` |
| edge `u_Color` | `Content_Panel_Edge_E3_V4` |
| triangle `u_Color1` / `u_Color` | `Content_Panel_Triangle_T1_V4` / `Content_Panel_Triangle_T2_V4` |
| shadow color | `Content_Global_Shadow_V4` |

This is a confirmed shader-uniform-to-token-name join. The actual RGBA values for these V4 keys were not present in the hydrated color-registry export checked so far. Do not substitute similarly named ID8_2 or non-V4 keys.

### 4.3 Geometry branches

The decoded mesh resources contain separate:
- main panel body/layers;
- left shadow ear;
- second-level shadow;
- edge strips;
- top and bottom navigation triangles;
- shadow layers.

The left shadow-ear mesh has local extents X -311…0 and Z 0…542. These are mesh-space bounds, not display pixels. The main panel uses adjacent normalized quads; PBW SizeX/OffsetX and scene transforms determine final width. Exact position, UV, color and index payloads for all 21 panel meshes are now decoded; see [OEM ID8 panel mesh payloads and local transforms](../geometry/oem-id8-panel-mesh-geometry-and-transform-joins.md).

### 4.4 Functionbar / Controlbar state contract

The common Controlbar logic selects panel types including ParkPlayer, WeatherView, functionbar and functionbarNoShadowEars; has MapView/VideoPlayer transparency modes; changes width for second-level activation; and transitions the second level using Functionbar_SecondLevelBar_Width and MainScene_Width.

Button logic separately selects small/large size and Checkbox/Radiobutton/OnOffSwitch variants.

Recommended tree:

```text
Functionbar
├── MainPanel [two mask layers]
├── SecondLevelPanel [conditional, independent opacity]
├── LeftShadowEar [conditional]
├── LeftShadow
├── EdgeStrips
├── NavigationTriangles
├── ShadowLayers
└── ControlbarItems [small/large + selection type]
```

Functionbar must not be implemented as Toolbelt or Toolbelt 8.2. It is the panel material owned by the Controlbar component.

## 5. Shared material model and renderer architecture

Use one renderer abstraction but distinct per-family material definitions:

- `PanelMaterialBasic`: 3-channel RGB mask + noise + alpha/transparency + gamma.
- `PanelMaterialSelectionBar`: tile/menubar masks + noise + independent triangle/edge/shadow materials.
- `PanelMaterialFunctionbar`: two mask layers + active-state color mixing + second-level alpha + edge/triangle/shadow materials.

Shared low-level utilities may handle texture sampling, color-space conversion, alpha compositing, geometry transforms and device-pixel scaling. Do not share one material shader across these families unless the source proves the same shader/effect is used.

Keep the global StageBackground renderer separate from every panel surface.

## 6. Implementation order and validation gates

1. **PanelBasic geometry:** build body, top/bottom corners, edge, side shadows, ear shadows and selection shadow as independent nodes.
2. **PanelBasic shader:** port original GLSL with the original 256×256 RGB mask and 32×32 noise; no guessed colors. Validate with isolated channel passes (R, G, B, alpha).
3. **PanelBasic palette join:** resolve exact V4 color registry and applet instance values before claiming visual parity.
4. **SelectionBar geometry/material:** add tile, menubar, triangles, edge and shadows as separate nodes; then attach independent back-area/cursor/item layout.
5. **Functionbar geometry/material:** use its own masks, V4 token bindings and two-level layout; do not borrow Toolbelt visuals.
6. **Reference compare:** compare each layer independently at the target display ratio, scale and pixel density; capture material-only, geometry-only and full-composite views.

Acceptance criteria:
- source mask RGB channels produce visibly distinct A/mid/highlight contributions;
- ContainerActive changes mid/highlight interpolation without replacing the panel texture;
- corner visibility responds to widget dimensions/minimum-size thresholds;
- navigation transparency affects panel alpha independently of base opacity;
- SelectionBar and Functionbar use their own material families;
- optional shadow/edge/triangle/second-level elements can be toggled independently;
- no Start Menu tile styling leaks into the application chrome.

## 7. Evidence ledger

**Confirmed:** PanelBasic RGB mask channel roles, separate noise input, gamma correction, separate body/corner/edge/shadow meshes, corner threshold logic; SelectionBar mesh branches and mask assets, background override path and five-item layout; Functionbar shader mask-channel roles, exact PBW V4 token-name bindings, separate geometry and Controlbar second-level logic.

**Partially joined:** applet-specific panel colors, exact runtime RGBA for V4 keys, screen-space projection/scaling, exact SelectionBar cursor/focus animation and selected-icon resource.

**Provisional:** any browser color palette not joined to the exact runtime registry; CSS approximation of OEM noise/shadow/edge; using generic gradients or one rounded rectangle in place of the source mesh composition.

## 8. Next research task

Resolve the actual LFS payloads and provider precedence for the V4 keys. The exact PBW token dependencies and currently missing registry objects are now documented in [ID8 Panel V4 color-token resolution](../resources/oem-id8-panel-v4-colorregistry-resolution.md). The PBX local transforms and serialized shader defaults are now decoded; the remaining layout task is to join PBW graph inputs and applet-specific state to the target screen-space projection. Once source RGBA values and graph defaults are joined, port the three material families to WebGL (or a mathematically equivalent canvas/SVG stack) and add isolated debug modes for each mask channel.


## 8. Geometry payload correction — 2026-12-05

The earlier panel material notes relied on the .attributes manifests and had not yet decoded the packed meshes.res arrays. That gap is now closed for PanelBasic, SelectionBar and Functionbar: all 21 mesh objects have exact position, UV, color and UInt16 index arrays joined through the attribute-ID → main TOC hash → data-hash → payload-index chain. All index buffers validate against their vertex counts. Local scene-node transforms are also decoded; final world matrices and render-state ordering remain open.

Functionbar panelsShape has four named UV slots, but a_TextureCoordinate and a_TextureCoordinate1 share the same 128-bit attribute ID and same payload (main TOC 13 / data index 11). Only three unique UV arrays back those four named slots; UV2 and UV3 are distinct. Preserve this alias rather than duplicating a second buffer. The shader's use of the named UV slots remains separate from the underlying buffer alias.

The UInt16Array resource prefix is 53 bytes in this build because its metadata includes GFXIDENTIFIER_INVALID; ordinary float-vector arrays use a 32-byte prefix. The decoder now derives the prefix from the serialized total size and payload size rather than assuming a fixed 32 bytes.

See the [mesh geometry and transform join report](../geometry/oem-id8-panel-mesh-geometry-and-transform-joins.md) for all 21 mesh mappings, local bounds, main TOC/data-index pairs and source hierarchy transforms.
