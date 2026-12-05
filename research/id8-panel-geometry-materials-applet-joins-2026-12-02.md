# ID8 panel geometry, material and applet-use evidence (2026-12-02)

## Scope

Inspected the extracted binary payloads directly: PBW widget definitions, PBX scene graphs, resource ID manifests, mesh attribute manifests, and representative applet PBA string tables. This is stronger than generic string inventories: scene graph paths identify authored render nodes and their material/shader bindings. Numeric dimensions and exact color values are not yet decoded.

## Selectionbar: authored render structure

The `id8_panel_selectionbar` scene graph contains these render branches:

- `shadow_t/shadow/shadowShape` using `WI_HwShader2SG` and a dedicated shadow mesh.
- `panel/selectionbar/selectionbarShape` using `mat_tile`.
- `panel/selectionbarMenubar/selectionbarMenubarShape` using `fx_tileMenubarSG`.
- `panel/triangle_t/triangle/triangleShape` using `mat_triangle`.
- `panel/triangle_t/triangleMenubar/triangleMenubarShape` using `fx_triangleMenubarSG`.
- `edge/edge_right_t/edge_right_t2/edge_right/edge_rightShape` using `mat_edge_right1`.
- `shadow_edge/shadow_edge/shadow_edgeShape` using `mat_shadow_outer`.

This is a layered authored component, not a single flat rounded rectangle. It has a tile-like main surface, a separate menubar surface, a separate triangle/cut-corner assembly, an edge treatment and two shadow treatments.

### Selectionbar shader/material inputs

The selectionbar scene exposes the following distinct uniforms:

- Main tile: `u_SizeX`, `u_SizeZ`, `noiseSize`, `u_ColorA`, `u_ColorB`, `u_ColorC`, `u_Opacity`, `u_NavigationTransparency`.
- Triangle: `u_SizeX`, `u_SizeZ`, `u_cutright`, `u_CornerSizeZ`, `u_NavigationTransparency`, `u_Opacity`, `u_Color`, `u_Color2`.
- Right edge: `u_SizeZ`, `u_Opacity`, `u_Color`, `u_Color2`, `u_Color3`.
- Outer shadow: `u_SizeZ`, `u_Opacity`, `u_Color`.

The resource IDs confirm dedicated effects: `fx_edge`, `fx_triangleMenubar`, `fx_triangle`, `fx_shadow_outer`, `fx_tile`, `fx_tileMenubar`, plus `WI_HwShader2`.

Dedicated textures include `tex_edge_bitmap`, `tex_noise_tile_bitmap`, `tex_ManubarMask_bitmap`, `tex_tile_bitmap`, and `tex_shadow_outer_bitmap`, as well as two WI texture slots.

### Selectionbar PBW widget contract

`widget.pbw` identifies `WIDGET_PANEL_SELECTIONBAR` as a generated/model widget. It exposes `Opacity`, `SizeX`, `SizeZ`, `CornerSizeZ`, `ContainerActive`, `NavigationTransparency`, `List`, `MenubarLeft`, and `MenubarRight`. The PBW also contains paired V4 content entries for major panel parts, indicating multiple authored content variants; their exact activation conditions need a structured PBW decode.

**Implementation consequence:** do not recreate the selected state as only a CSS fill. Preserve separate main tile, menubar, triangle, edge and shadow layers. Keep navigation transparency and container activity as independent state inputs.

## Basic panel: authored geometry/material families

The `id8_panel_basic` scene graph includes:

- Navigation-selection shadow: `shadowselectionnavi`.
- Side shadow geometry: `shadowSides`.
- Main-menu shadow/ears geometry: `shadowEars`.
- Main panel: `panelShape` using `mat_panel`.
- Top and bottom corner geometry: `triangletop`, `trianglebot`.
- Left/right edge geometry: `edgeRightLeft`.

The main panel material uses `u_SizeX`, `u_SizeZ`, `u_ColorA`, `u_ColorB`, `u_ColorC`, `u_Opacity`, `u_ContainerActive`, and `u_NavigationsTransparency`. Corner materials expose size, cut direction, corner size, opacity and navigation-transparency controls. Edge material has its own size and color inputs.

Resource manifests confirm separate panel, corner, edge and shadow effects, with separate panel/noise/corner/edge/shadow textures. The panel appearance is therefore assembled from several render resources rather than one bitmap.

## Popup panel: edge and directional cut-corner structure

The `id8_panel_popup` scene contains:

- Main panel surface using `mat_tile`.
- Separate right and left triangle/cut-corner shapes.
- An `AllEdgesShape` with five color uniforms.
- Dedicated shadow shape.

The edge effect binds distinct top, bottom, side and all-edge textures. The popup also has a tile/noise material and independent left/right triangle textures. This supports a real layered edge-and-corner construction, not a generic box-shadow approximation.

## Stage background: dynamic light pools

The `id8_Background_Stage` scene contains one background shape using `fx_background1SG`. Its shader interface includes:

- `u_SizeX`, `u_SizeZ`, `u_uv_mul`, `u_Opacity`
- `u_ListSpot`, `u_intensity`, `u_home`, `u_dim`
- `u_ColorA`, `u_ColorB`, `u_ColorGlow`
- `u_Color_Spot_A`, `u_Color_Spot_B`

Its textures are `tex_floorspot_bitmap`, `tex_floorspot1_bitmap`, and `tex_floorspot2_bitmap`. This is a parameterized multi-spot lighting/background treatment, not merely a static dark gradient. The shader source/binary still needs decoding to determine exact blend equations and spot placement.

## DirectTouchButton: button surface and segmented indicator

The `id8_direct_touch_button` scene includes:

- Shadow shape with offset and color controls.
- Background shape with `u_large`, light/dark colors and two color inputs.
- A translated segment-bar branch with angle, spacing, segment count, glow, shadow, enabled/disabled opacity and several color inputs.

The segment bar references dedicated one-, two- and three-segment textures plus a shadow/highlight texture. This is evidence of a reusable segmented feedback/indicator visual inside the direct-touch button family.

## Cross-check against real application PBAs

String-table checks across the representative applets show:

- Equalizer: `LT_Titlebar_Regular`, `Titlebar`.
- Live Car: `LT_Titlebar_Regular`, `Titlebar`.
- My Modes: `LT_Titlebar_Regular`, `Titlebar`, `OnOffSwitch`.
- Seat settings: `LT_Titlebar_Regular`, `LT_Button_OnOffSwitch`, `LT_Button_SelectionBar`, `LT_State_SelectionBar`, `Titlebar`.
- Seat list: `LT_Titlebar_Regular`, `Titlebar`.
- Media SuperStack: `GraphicFrameBackgroundColorPickerMode`.

This is useful evidence that the titlebar and switch families appear in actual non-climate applets, and that selectionbar/on-off-switch control families are used in seat settings. The PBA string scan alone does not reconstruct the full parent-child hierarchy or prove which exact shared PBW definition each applet instance resolves to.

## What remains unresolved

1. Decode CTM mesh binary coordinates to recover exact panel/selectionbar dimensions and corner profiles.
2. Decode PBW/PBA protobuf/wire structures to join content IDs, variant IDs and parameter values.
3. Decode effects/shader payloads to recover exact gradient/noise/edge blend equations and animation curves.
4. Join applet-level references to shared-widget definitions and asset delivery IDs.

## Design guidance for the native application shell

For the web recreation, represent the UI as a small scene graph with independent panel surface, selectionbar tile, triangle, menubar, edge, shadow, stage background, titlebar and statusbar layers. The user-facing app should keep the native application visual language distinct from Start Menu/Tiles. Use actual OEM icons and textures where available; use CSS/SVG only for geometry that can be grounded in decoded source assets.
