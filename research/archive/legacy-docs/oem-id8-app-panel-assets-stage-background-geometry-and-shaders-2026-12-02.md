# MGU22 application panel and StageBackground asset, geometry and shader reconstruction — 2026-12-02

## Scope and evidence

This pass inspects the actual asset packages used by the common application page-shell contracts. The focus is limited to internal application panel surfaces, popup surfaces and the StageBackground imported by player/full-screen application shells. Launcher tile artwork and MenuDock/Toolbelt visuals are not used to define app styling.

Source artifact:
- successful extraction run: `46826041924`;
- archive digest: `sha256:a9be679a9655ce42dcb76a52e079f2293e8cdcbab39e5236f5be1c97dd0c6b07`;
- 28,319,237 bytes;
- extracted package set contains decoded meshes, bitmap resources and named vertex/fragment GLSL.

The report distinguishes direct source evidence (mesh counts, bitmap dimensions, GLSL equations and widget inputs) from unresolved runtime/theme inputs. No HMI screenshot was used.

## 1. Standard app panel is a shader-composed mask, not a finished bitmap

The package `id8/widgetasset/deliveries/panel/id8_panel_basic` identifies itself as `WIDGET_PANEL_BASIC` and uses a generated/model widget with a `scene.ptx` mesh scene. The scene separates seven shape/material branches:

| Scene shape | Vertices | Triangles | Purpose exposed by scene/material names |
|---|---:|---:|---|
| `panelShape` | 4 | 2 | scalable main panel surface |
| `trianglebotShape` | 7 | 3 | lower corner/edge geometry |
| `triangletopShape` | 7 | 3 | upper corner/edge geometry |
| `edgeRightLeftShape` | 16 | 8 | right/left edge strips |
| `shadowSidesShape` | 8 | 4 | left/right side shadows |
| `shadowEarsShape` | 8 | 4 | separate side/ear shadow geometry |
| `shadowselectionnaviShape` | 8 | 4 | navigation-selection shadow |

The main panel quad has a normalized local X/Z extent of approximately 0.156 × 0.152 before the vertex shader applies `SizeX` and `SizeZ`. The two corner geometries use seven vertices each and contain cut/anti-alias edge attributes; they are not simply rounded CSS corners. The edge geometry is built from sixteen vertices and eight triangles, with per-vertex channels controlling its X/Z growth. Shadows use separate quads and vertex attributes for direction and expansion.

### Main panel fragment logic

`fx_panel.frag` samples:
- `tex0`: the 256×256 RGB panel mask;
- `texNoise`: the 32×32 single-channel noise resource.

Its RGB channels are independent mask weights. The fragment program forms three color contributions:
- base = `ca × green`;
- middle = `mix(ca, cb, ContainerActive) × red`;
- highlight = `mix(ca, cc, ContainerActive) × blue`.

It sums those contributions and sums the three mask channels for alpha. Opacity and navigation transparency are then applied separately. The shader adds a small noise term, scaled by `2.118067 / 255`, before gamma correction with `2.2`.

The vertex program linearizes the three external colors with inverse gamma, scales the quad from the requested `SizeX/SizeZ`, and derives noise UVs from a fixed `noiseSize=2.361804`. The per-vertex green channel separately supplies navigation transparency.

This establishes that the bitmap is a three-channel material mask, not the visible final panel color. The final appearance depends on external color inputs `u_ColorA/B/C`, `ContainerActive`, opacity and navigation transparency. The precise ContentID-to-color values remain external to this asset package and are not claimed here.

### Edges, corners and shadows

- `fx_edge.frag` blends two externally supplied colors using the edge texture's green channel and adds a small red-channel contribution (`0.6 × red`). The pass is independently controlled by opacity.
- Top and bottom corner programs blend two colors from the corner texture's green channel, use red+green as alpha, and apply separate cut masks and anti-alias terms. Their alpha is reduced by a factor of 0.75. The top and bottom use different cut/UV equations.
- `fx_Shadow.frag` uses red and green texture channels with independent `u_right` and `u_left) multipliers. Side shadow widths are driven by a separate `u_ShadowWidth` vertex offset.
- `fx_shadowselectionnavi.frag` uses the green channel as alpha and has independent X/Z offsets.
- `fx_shadowmainmenu.frag` is the material name used for the optional `shadowEars` shape in this same panel package. Its shader uses independent left/right texture masks, per-side vertex flags and SizeX expansion. The historical shader/material name does not make the entire package a launcher visual reference: the branch is an optional shadow part inside the reusable panel asset.

The standard panel therefore has independent rendering controls for the face, two edges, two corner pieces, side/ear shadows and selection-navigation shadow. A faithful implementation should preserve these as separate layers/passes.

## 2. Popup panel has a different edge construction and material family

The `id8_panel_popup` package is a distinct `WIDGET_PANEL_POPUP` model, not just `id8_panel_basic` with a different corner radius.

Its five mesh shapes are:

| Shape | Vertices | Triangles |
|---|---:|---:|
| `panelShape` | 4 | 2 |
| `shadowShape` | 32 | 16 |
| `triangle_RShape` | 7 | 3 |
| `triangle_LShape` | 7 | 3 |
| `AllEdgesShape` | 36 | 18 |

The popup panel face is a normalized quad. The `AllEdgesShape` uses 36 vertices and 18 triangles, representing multiple edge segments in one mesh; the shader samples four separate textures for side, top, bottom and combined-edge mask roles.

### Popup panel tile shader

`fx_tile.frag` follows a related three-channel composition to the standard panel but uses the three supplied color varyings directly:
- green mask × base color;
- red mask × middle color;
- blue mask × highlight color.

It sums these for RGB and alpha, applies opacity and navigation transparency, then adds a separate 64×64 RGB noise texture. Unlike the basic panel shader, the source program does not contain a final gamma power operation in its fragment stage. It should therefore not be assumed pixel-identical to the standard panel.

### Popup edge shader

`fx_Edges.frag` samples four dedicated textures:
- left/right edge material mask;
- top edge material mask;
- bottom edge color mask;
- packed edge alpha/composition mask.

Each of the side/top textures provides three separate color weights through its RGB channels. The bottom blends two supplied colors. The fourth texture controls the final alpha/composition of edge regions. This shader is a multi-texture edge reconstruction, not one repeated border strip.

### Popup triangles and shadow

Both triangle surfaces use a two-texture color blend. The left/right branches have different cut/UV inputs and alpha behavior; they should not be collapsed into one static triangle image. The popup shadow is a distinct 32-vertex / 16-triangle mesh and samples the shadow bitmap's red channel for alpha, multiplied by opacity and 1.2.

Popup bitmap set includes 32×4 RGB narrow masks for tile/triangle sources, a 1067×864 RGB shadow texture, 3×128 and 128×3 RGB strips for side/top/bottom edges, a 3×3 RGB packed mask and a 64×64 RGB noise tile. The package's `.ids` sidecar contains multiple semantic aliases for a shared TOC resource; the bitmap decoder now preserves these aliases in the manifest instead of aborting the package extraction.

## 3. StageBackground is an independent full-screen environment layer

The StageBackground asset package is `id8/widgetasset/deliveries/background/Stage/id8_Background_Stage`, named `WIDGET_BACKGROUND`. Its scene has one four-vertex / two-triangle background quad with two independent UV channels.

The wrapper `StageBackground.pbw` exposes the asset through `StageType`, `StageVisible` and `StageSpotBrightness). The asset itself exposes Standard, MainMenu and Tablestack modes, SpotBrightness, Dimmed, six background Content references, SizeX and SizeZ. Only its use from BasicPlayer/full-screen app shells is in scope here; the MainMenu mode is not used as a model for app page style.

### Stage shader composition

`fx_background.frag` uses three RGBA textures:
- `tex_floorspot_bitmap` (1438×360): background glow alpha;
- `tex_floorspot1_bitmap` (1439×360): home-spot mask;
- `tex_floorspot2_bitmap` (1440×480): player-list spot mask.

The base is a vertical gradient between external `u_ColorB` and `u_ColorA`, mixed by `uv.y × 1.7). The first texture overlays a glow colored by `u_ColorGlow`, using its alpha as the blend weight.

The home and player-list spot maps are separate branches:
- home uses the green+blue channels of the first spot texture and `u_intensity);
- player-list uses the green channel of the second spot texture multiplied by `u_ListSpot`, plus `u_intensity).

`u_home` blends between those two spot results. A dim layer then composites `u_ColorA` at 0.45 alpha scaled by `u_dim`. Overall opacity and an independent geometry-derived fade are applied last.

The vertex shader uses the second UV set for the background glow and the two spot maps. It scales that UV differently (`×2` for the general glow, `×2.66` for home/list spots) and applies `u_uv_mul` to the player-list X coordinate. The background quad's Z expansion is tied to `SizeX`; its fade is derived from `SizeZ/960 - uv.y`. This is a true parameterized background material with separately authored regions/modes, not a single static gradient image.

The shader declares `u_Color_Spot_C`, but the recovered fragment program does not read it. This is noted as an unused declared uniform in this variant, not assigned an invented role.

## 4. IC panel and banner are specialized components, not the generic app panel baseline

`id8_IC_Panel_List` contains a panel face, one top-corner shape and one edge shape. It uses its own Content color inputs and focus/cursor opacity controls. Although its panel shader shares the same broad RGB-mask composition technique, it is an IC-specific widget package, so it is kept separate from the generic application-page panel baseline.

`id8_IC_Shadow_List` is a standalone 32-vertex / 16-triangle shadow surface with its own single RGB mask and shader.

`id8_panel_banner` is a dedicated shadow-only banner mesh with 100 vertices and 50 triangles. It exposes offset X/Z, two colors and opacity. It is not the common rectangular panel face.

## 5. Asset and source inventory

### Basic panel

- `widget.pbw`: `3057f5d948983f9e046dc1cc53a1ae1c25e7c5b2ae31d532e69447b10cd6977c`
- `scene.pbx`: `79599b1ef5dd6d9e12fd8fc191e0bd9ebba02c46bac66819bd3612392c2cbd52`
- `effects.res`: `76dd5a1112178d5d5be194a27521632302c9211ef0a60c5f0b323c08d54106f6`
- `effects.res.ids`: `f35be0255c129bebc4ed115da409caa456928d1f1857a2e0861b2509047a7f68`
- `bitmaps.res`: `2447eac2fec8b7373d3920ebd2feaed69ea2085511e9a400ca07b4af06c9a1dd`
- `bitmaps.res.ids`: `fbf3d0bc476dff84f409bbd65e6c43272196ea8308f7108b1391ea673952ca3d`

### Popup panel

- `widget.pbw`: `813596f9036a36a6027de6d7cbc13fbfd8701abaa86f85a24078dbee8c65ccdd`
- `scene.pbx`: `fd4484cbc53a479354c8616826fc7b6927eef1a6c1c1c0ac7314271739f8b18c`
- `effects.res`: `8c00b8c8cf0589999b852982f520694142c3e058b38acb3aca0b580d2ae55221`
- `effects.res.ids`: `ccdd8eac7e76763aedc80e34714f619f1394f995455f24f1c01ee1ac37f2bd04`
- `bitmaps.res`: `6a3a955f192b25eec49877aaa9ca67f4ad94afbe47828e370b49866aead66516`
- `bitmaps.res.ids`: `275f7d1fcf7e21d77d704a60903dcca2583cf3bc835b772a95b844ef0d9c6058`

### StageBackground

- `widget.pbw`: `4c1f08fc8a0b5c68c33f52432474097503a1872bd38daf6f969395e1374313e1`
- `scene.pbx`: `854f3a15c7e5e296dc8883efc6e3fb47056098075229e90335b42b47a2fb7da5`
- `effects.res`: `8ba5d0229b28e764884055c1e92c5d367091bd16236784f418fac77629c944f9`
- `effects.res.ids`: `39061df35aa784f6ef878d65aa8dbc9373932f6dcf3d5b55f7572b3b5901d3ca`
- `bitmaps.res`: `da0611cd4f26d13e7e99d7b1af8df010e18cc8f70211131d64bcceeceefd4ee1`
- `bitmaps.res.ids`: `acfbf896793290cc4f586f8e53a25c155058247f543438eda2f6c911d852abee`

### Additional package hashes

- `id8_panel_banner/widget.pbw`: `c34341a7f24748db0ba77da9ff997e049734ec5c37cb31d946b9f2a00f35f7c8`
- `id8_panel_banner/scene.pbx`: `a3e2823f5b9ca25711d9891ba2d069c1bd94f7764c81b0a87d3ccd715086232a`
- `id8_IC_Panel_List/widget.pbw`: `d0279171b11b8a141f0858a67d69b2a74c2386b69f4110a7460bc4e29abb6bb5`
- `id8_IC_Panel_List/scene.pbx`: `3e25e74200a4667b5322ea647a38950057fc822f396a684a1ce853bcbdddd12e`
- `id8_IC_Shadow_List/widget.pbw`: `e1aaef5dd364534d4bc8671ae072bd3bc215f7e380cd7317ff1058c352e4c2cf`
- `id8_IC_Shadow_List/scene.pbx`: `cd147654e12060168dc85a1d46aaa76697557311a4b778fe26edf7cb00028887`

## 6. Reusable implementation implications

1. Implement the standard panel face with an RGB mask and three external semantic color inputs; do not sample its RGB bitmap as final color.
2. Keep the 32×32 one-channel noise texture as a distinct material input and preserve its gamma/noise correction behavior.
3. Draw top/bottom corners, right/left edges, side shadows, optional ear shadows and selection-navigation shadow as independent mesh/material passes.
4. Use the separate popup panel shader and four-texture edge shader for popup containers; do not approximate popup as a Basic panel with a different corner radius.
5. Keep StageBackground separate from PanelBackground. Its gradient, glow, home spot and player-list spot are distinct shader composition branches controlled by different inputs.
6. Treat IC panel and banner shadow packages as specialised components until application PBA evidence proves a broader role.
7. Do not hardcode final panel or stage colors yet: the source widget receives external Content values, and the recovered base color registry is not a complete resolved theme palette.

## Limits

No runtime HMI screenshot, live theme registry resolution or on-car parameter capture was used. Exact displayed colors, final panel dimensions/radii and the parent PBA values for external Content IDs remain open. The package named `id8_panel_basic` is structurally consistent with the reusable default panel material contract, but the final registry-level join from every panel-type enum to a resource package remains to be verified.
