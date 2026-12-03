# MGU22 PanelBackground type-to-asset joins and navigation surfaces (2026-12-03)

## PanelBackground PBW asset routing

The hydrated `PanelBackground.pbw` contains an `ImportPanelBackgroundPanelType` routing table. Its string/resource pairs include:

| PanelType | Asset delivery |
|---|---|
| `default` | `panel/id8_panel_basic` |
| `specialcharacters` | `panel/id8_panel_basic` |
| `popup` | `panel/id8_panel_popup` |
| `overlay` | `panel/id8_panel_widget_overlay_element` |
| `toolbelt` | `panel/id8_panel_toolbelt` |
| `toolbelt_8_2` | `panel/id8_panel_toolbelt_8_2` |
| `tiles` | `panel/id8_panel_tiles` |
| `banner` | `panel/id8_panel_banner` |
| `statusbar` | `panel/id8_panel_statusbar` |
| `functionbar` | `panel/id8_panel_functionbar` |
| `functionbarNoShadowEars` | `panel/id8_panel_functionbar` |
| `selectionbar` | `panel/id8_panel_selectionbar` |
| `welcomegoodbye` | `panel/id8_panel_welcome_goodbye` |

The `id8_panel_functionbar` path is referenced by the common PBW but is not present in the current `swfk_0000a6b1_007_023_004` panel directory listing. This is an unresolved delivery-version/resource join, not evidence that the asset is absent from every MGU22 package.

## Decoded panel packages

The following packages were decoded from the current SWFK delivery:

- `id8_panel_basic`
- `id8_panel_popup`
- `id8_panel_selectionbar`
- `id8_panel_statusbar`
- `id8_panel_toolbelt`
- `id8_panel_toolbelt_8_2`
- `id8_panel_banner`
- `id8_panel_tiles`
- `id8_panel_widget`
- `id8_panel_widget_overlay_element`
- `id8_panel_welcome_goodbye`
- `id8_panel_superstack_stage_configuration`
- `id8_panel_superstack_widget`

### SelectionBar surface

The SelectionBar scene is a multi-mesh assembly:
- base selectionbar tile;
- separate menubar tile;
- normal and menubar cut-corner triangles;
- right edge strip;
- outer shadow.

The shader family includes `fx_tile`, `fx_tileMenubar`, `fx_triangle`, `fx_triangleMenubar`, `fx_edge`, `fx_shadow_outer`, and `WI_HwShader2`.

The base tile uses a three-channel texture mask: green weights `ca`, blue weights `cb`, red weights `cc`; noise is applied as a separate material perturbation. Menubar tile has its own mix order and alpha from the source texture. Triangles and edges use independent color uniforms and mask channels. This is not a flat CSS tab bar.

Original decoded SelectionBar inputs include:
- `tex_tile_bitmap` (32×4);
- `tex_ManubarMask_bitmap` (128×4);
- `tex_edge_bitmap` (4×32);
- `tex_shadow_outer_bitmap` (64×4);
- `tex_noise_tile_bitmap` (64×64);
- `WI_Texture2d1_bitmap` (325×480);
- `WI_Texture2d2_bitmap` (4×128).

### StatusBar surface

The StatusBar scene has a panel mesh and a separate 32-vertex shadow mesh. Its panel fragment shader blends `u_color` and `u_color1` horizontally using `uv.x`, applies opacity, and adds a small noise perturbation. It has a dedicated shadow shader and texture. This is a distinct panel type from the main app page panel.

### Toolbelt surfaces

The standard Toolbelt package has a panel body, top/bottom triangle shapes, edge geometry and a bottom line, with separate panel/edge/triangle/line shaders.

The `toolbelt_8_2` package is a different material family. Its shader has 14 color uniforms, three textures, multiple gradient ramps, cutoff masks, glow layers, shadow and movement controls. Do not treat it as a color tweak to the standard Toolbelt: it is a separate procedural material implementation.

### Widget overlay surface

The widget overlay element has independent top/bottom navigation triangles, edge geometry, noise, triangle masks and overlay-element texture inputs. It is an overlay/transition component, not the general app background.

## Generic app shell implications

- `selectionbar`, `statusbar`, `toolbelt` and `toolbelt_8_2` are relevant shared app-chrome surfaces.
- `tiles` belongs to the separate tile family and must not be used to turn the app shell into Start Menu.
- `popup` and `overlay` are independent overlay surfaces.
- `default` maps to `id8_panel_basic`; the PanelBasic RGB mask and shader must be reconstructed as a material, not drawn as a finished texture.
- Original StageBackground PNGs and decoded panel/direct-touch bitmap inputs are now committed under `web-preview/assets/id8-stage/` and `web-preview/assets/id8-panels/`. The browser currently uses only the StageBackground `tex0` alpha-mask approximation; the panel materials are published as source assets but are not yet rendered as panel surfaces.

## Next steps

1. Complete the PBW logic export after copying/hydrating the common PBW files; use it to inspect references/default values for PanelBackground, SelectionBar and Controlbar.
2. Find the missing `id8_panel_functionbar` delivery in another SWFK version or identify the exact replacement package through the PBR/resource-ID join.
3. Join the selectionbar and toolbelt shader uniforms to Color Registry tokens and applet parameter values.
4. Publish original panel masks/noise textures to the preview asset folder.
5. Build each panel as a separate CSS/SVG/WebGL layer stack; retain the distinct selectionbar, statusbar, toolbelt and popup contracts.


## Follow-up correction: Functionbar package confirmed in the hydrated delivery

A review of the complete `mgu22-native-surfaces` workflow artifact from run `46986767319` (artifact `15663806854`) resolves the earlier missing-package ambiguity. The hydrated source export does contain:

`source/widgetasset/deliveries/panel/id8_panel_functionbar/`

Its Ramses 27 manifest identifies the package as an eight-entry bitmap collection. Decoded inputs include `tex_panel_bitmap` (128×128 RGB888), `tex_panel_corner_bitmap` (8×128 RGB888), `tex_edge_bitmap` (8×256 RGB888), `tex_TriangleNavigation_bitmap` (502×548 RGB888), `tex_shadowmainmenu_bitmap` (327×494 RGB888), and two WI textures. This confirms the PBW route to `id8_panel_functionbar` is valid for this delivery; the earlier absence was a limitation of the inspected package-directory listing, not a missing resource.

The export workflow previously decoded meshes for the common panel families but omitted `panel/id8_panel_functionbar` from the mesh/shader decode list and omitted `functionbar` from the browser PNG publish loop. The work branch workflow has now been corrected to decode its mesh/shader resources and publish its original PNG inputs under `web-preview/assets/id8-panels/functionbar/`.

This does **not** make the Functionbar panel equivalent to the standard Toolbelt. Keep it as its own PanelBackground type/material. The app-chrome evidence still distinguishes Controlbar/functionbar from Toolbelt and from the separate Toolbelt 8.2 shader family.

### Next

1. Run the surface-export workflow and verify that Functionbar PNGs and decoded mesh/effect files are present.
2. Inspect the Functionbar shader uniforms and corner/edge mesh topology alongside the existing Controlbar PBW parameters.
3. Only then compose its browser surface; do not use the shadow-main-menu bitmap as the panel fill or introduce Start Menu styling.
