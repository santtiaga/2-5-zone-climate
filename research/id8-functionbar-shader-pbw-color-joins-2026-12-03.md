# MGU22 Functionbar shader and PBW parameter joins (2026-12-03)

## Source and verification

Inspected the complete `mgu22-native-surfaces` artifact produced by successful workflow run `47047739846` (commit `06eafff618ebd2faebc89cd2b656c50d2764be74`). The nested source package is:

`widgetasset/deliveries/panel/id8_panel_functionbar/`

The package is present in the hydrated SWFK delivery. Its original PNGs are published in the work branch under `web-preview/assets/id8-panels/functionbar/`.

## Confirmed PBW contract

The package's `widget.pbw` identifies `WIDGET_PANEL_FUNCTIONBAR` and exposes these base inputs:

- `Opacity` = 1
- `SizeZ` = 60 (source float)
- `SizeX` = 605 (source float)
- `ContainerActive` = 1
- `Composition` = 0
- `ShadowEarLeft` = 1
- `ShadowLeft` = 1
- `CornerSizeZ` = 300 (source float)
- `NavigationTransparency` = 0
- `OffsetX` = 132 (source float)
- `SecondLevel` = 0

These are widget defaults, not browser CSS pixels. Geometry is further transformed by PBW logic and the generated mesh; do not copy them literally as CSS dimensions.

## Confirmed shader-to-color token joins

The Functionbar mesh uses `fx_panels.vert` + `fx_panels.frag`.

Vertex shader:
- `u_ColorA` is linearized to `ca`.
- `u_ColorB` and `u_ColorC` are linearized separately.
- `coMid = mix(ca, cb, u_ContainerActive)`.
- `coHigh = mix(ca, cc, u_ContainerActive)`.

Fragment shader:
- `tex0` and `tex1` each provide RGB mask channels.
- Green selects the base color `ca`.
- Red selects the mid color `coMid`.
- Blue selects the high color `coHigh`.
- The two sampled panel layers are selected using `uv2.x`.
- Alpha is multiplied by `u_opacity`, second-level opacity `u_opaSecPanel`, and navigation transparency.
- A small shader noise term is added before gamma correction.

The Functionbar PBW binds the uniforms directly to these exact registry keys:

| Shader uniform | PBW color key |
|---|---|
| `u_ColorA` | `Content_Panel_P1_V4` |
| `u_ColorC` | `Content_Panel_P2_V4` |
| `u_ColorB` | `Content_Panel_P3_V4` |
| `u_Color1` on edge meshes | `Content_Panel_Edge_E1_V4` |
| `u_Color` on edge meshes | `Content_Panel_Edge_E3_V4` |
| `u_Color1` / `u_Color` on navigation triangles | `Content_Panel_Triangle_T1_V4` / `Content_Panel_Triangle_T2_V4` |
| shadow color | `Content_Global_Shadow_V4` |

This is a concrete PBW resource join, unlike the earlier semantic-only candidate color names. The artifact's exported `COLORREGISTRY_STRINGS.txt` does not contain these V4 keys, so their final RGBA values remain unresolved in the currently hydrated `colorregistry.ptc` version. Do not substitute similarly named ID8_2 tokens or invent values.

## Geometry and supporting materials

The decoded mesh manifest contains separate shapes for the main panels, left shadow ear, second-level shadow, edge strips, top/bottom navigation triangles and shadow layers. This confirms the visible Functionbar is a multi-mesh composition, not one rounded rectangle.

Decoded original bitmap inputs include:
- `tex_panel_bitmap`
- `tex_panel_corner_bitmap`
- `tex_edge_bitmap`
- `tex_TriangleNavigation_bitmap`
- `tex_shadowmainmenu_bitmap`
- `tex_ShadowLeft_bitmap`
- two WI textures

The panel and corner bitmaps are RGB channel masks. Their vivid RGB appearance in an image viewer is data, not a finished rendered surface. `tex_shadowmainmenu_bitmap` is a shadow material and must not be used as the panel fill or as a cue to reproduce Start Menu tiles.

## Implementation guidance

The browser renderer should preserve separate layers:
1. panel base/mid/high color-mask composition;
2. independently tinted edge mesh;
3. top/bottom navigation triangles;
4. left shadow and optional left shadow ear;
5. second-level panel opacity and navigation transparency.

Keep Functionbar distinct from Toolbelt and Toolbelt 8.2. The real app chrome uses Controlbar/Functionbar as a separate panel assembly with second-level navigation; this does not justify converting the page into a Start Menu/Tiles layout.

## Next research step

Find the matching Color Registry delivery/version or alternate registry resource that defines the exact V4 keys and values. Then reconstruct the panel shader using those values and the decoded mask channels. In parallel, map mesh vertex data and widget PBW layout parameters to normalized browser geometry. Until the color values are recovered, treat any visual color approximation as provisional.


## Decoded mesh geometry cross-check

The Functionbar mesh manifest and decoded `a_Position` arrays were checked independently. The main panel shape is a unit-height strip with two adjacent unit-width quads (local X 0–2, Z 0–1); runtime `SizeX`/offset uniforms and the PBW scene transform determine its actual width. The edge mesh is split into repeated narrow strips spanning local X approximately 0–7 and Z 0–1. Navigation triangles are separate top and bottom shapes with local extents 0–2 on X and Z. The left shadow-ear mesh has explicit local extents X -311–0 and Z 0–542, which confirms it is a distinct geometry element rather than a CSS border-radius shadow. Second-level and left-shadow body meshes are normalized 0–1 quads and are scaled by their runtime transforms.

These are local mesh-space bounds, not screen pixel dimensions. They support a renderer built from independently positioned layers and rule out a single CSS card with a generic box-shadow.
