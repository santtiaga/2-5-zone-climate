# MGU22 ID8 PanelBasic, SelectionBar and Functionbar — color provenance and geometry extraction (2026-12-03)

## Scope

This pass resolves the source and mode variants for panel material colors, inspects the ColorRegistry and ConstRegistry web inspectors, decodes the three panel-delivery meshes and shader sources, and records the remaining runtime-only geometry inputs.

Target display profile: `config.bmw_id8_display12_3_1920x720_Rueko.pbr`.

Source deliveries:
- `id8_panel_basic`
- `id8_panel_selectionbar`
- `id8_panel_functionbar`

The display-specific PBR is a resource/package manifest. It selects the display's asset deliveries, but it does not contain the global PBW geometry constants.

## 1. ColorRegistry source and V4-key interpretation

### Runtime inspector

The HMI ColorRegistry inspector is under:

`/usr/share/hmi/data/ro/common/webserver/colorRegistry/`

Its source map identifies the WebSocket endpoint `ws://<headunit-host>:8079/ColorRegistryWS`. The client sends:
- `getColorGroups`
- `getColors`
- `changeColor`
- periodic `alive`

The UI exposes color-mode filtering and group metadata (`colorMode`, `isIC`), plus filters for text/IC/CID groups. Color entries are represented as normalized RGBA channels and displayed with `toHex8String()`. This confirms that the PTC values below are RGBA8 values rendered as `#RRGGBBAA`.

The inspector is a live runtime interface, not the static source of the color definitions. The static panel palette is supplied by the DIDUI PTC registry family.

### Update-service boundary

The filesystem contains `libde.bmw.infotainment.colorregistryupdateservice.stub.someip.so.3.2.3-54.1.1` and package metadata for the matching `.stub.someip` package. Its exported symbols describe generated CommonAPI/SOME-IP deployment types such as `ColorRegistryArray`, `ColorRegistryEntry`, `colorname` and `colorSet`. This is an interface stub, not the service implementation or a palette file. No separate provider implementation was found in the inspected filesystem paths.

Therefore:
- PTC files are the static color-definition source;
- ColorRegistryWS is the live inspector/update interface;
- the stub library defines the SOME/IP interface boundary but does not itself provide the values.

### Why the earlier exact-key search missed the colors

PBW shader inputs use typed names ending in `_V4`, for example `Content_Panel_P2_V4`. The logic graph binds that typed output to the PTC key `Content_Panel_P2`. The suffix is not part of the PTC registry key.

This is now confirmed in the decoded panel-delivery PBWs for the Functionbar and SelectionBar families. Do not search the PTC files only for the full `_V4` string.

## 2. Resolved panel palette

Source: `didui/bmw/id8/widget/colorregistry*.ptc`.

### Mode-dependent base colors

| Color mode | Content_Panel_P1 | Content_Panel_P2 | Content_Panel_P3 |
|---|---|---|---|
| Adaptive | `#151C25FF` | `#1B232EFF` | `#212B39FF` |
| Artmode_01 | `#151C25FF` | `#1B232EFF` | `#212B39FF` |
| Efficiency | `#161A1FFF` | `#1B232EFF` | `#212B39FF` |
| Joy | `#151C25FF` | `#1B232EFF` | `#212B39FF` |
| MPA | `#1B232EFF` | `#1B232EFF` | `#1B232EFF` |
| Relax | `#151C25FF` | `#1B232EFF` | `#212B39FF` |
| Silent | `#151C25FF` | `#1B232EFF` | `#212B39FF` |
| Sport | `#0A0A12FF` | `#1F2232FF` | `#272B45FF` |

### Shared material tokens

| PTC key | RGBA8 |
|---|---|
| `Content_Panel_Triangle_T1` | `#101317FF` |
| `Content_Panel_Triangle_T2` | `#161A20FF` |
| `Content_Panel_Edge_E1` | `#2C3137FF` |
| `Content_Panel_Edge_E2` | `#8093A6FF` |
| `Content_Panel_Edge_E3` | `#3B4E64FF` |
| `Content_Panel_Widget_W3` | `#161D26FF` |
| `Content_Panel_SelectionBar_S1` | `#1D2838FF` |
| `Content_Panel_SelectionBar_S2` | `#92A5BAFF` |
| `Content_Panel_SelectionBar_S3` | `#0E151EFF` |
| `Content_Global_Shadow` (base registry) | `#000000FF` |

The exact values are also recorded in [id8-panel-color-tokens-2026-12-03.json](id8-panel-color-tokens-2026-12-03.json).

### PBW bindings

**Functionbar**
- Base shader colors: P1/P2/P3.
- Triangle colors: Panel Triangle T1/T2.
- Edge colors: Panel Edge E1/E3.
- Shadow: Global Shadow.
- The V4 outputs resolve to the unsuffixed PTC keys.

**SelectionBar**
- Uses P1/P2/P3, Panel Triangle T1/T2, Panel Edge E1/E2/E3, Global Shadow, Widget W3 and SelectionBar S1/S2/S3.
- Its main tile shader colors are not simply three static uniform assignments: the PBW routes color inputs through `ColorFader_Player`, `WI_ColorFader5` and `WI_ColorFader6`. Preserve these dynamic fader paths in the renderer.
- The separate menubar tile has its own mask/material path.

**PanelBasic**
- The package declares P1/P2/P3, triangle T1/T2 and edge E1/E3 inputs.
- The decoded graph explicitly resolves `Content_Panel_P2_V4` to `Content_Panel_P2`, and the edge V4 outputs to their unsuffixed edge keys.
- The triangle path uses local `Content_Triangle_T1/T2` aliases while the package input list contains `Content_Panel_Triangle_T1/T2`. The parent-input alias join is still to be verified before hardcoding it; the corresponding PTC triangle values are present.

Do not replace any of these with generic system colors or similarly named ID8_2 tokens.

## 3. Geometry recovered from meshes and vertex shaders

All dimensions below are source mesh coordinates, not CSS pixels. Meshes are separate components and are expanded by their own vertex-shader uniforms.

### Mesh-space bounds

| Delivery | Mesh | X bounds | Z bounds |
|---|---|---:|---:|
| PanelBasic | panelShape | 0 … 0.15599 | 0 … 0.15156 |
| PanelBasic | top/bottom triangle meshes | 0 … 2 | 0 … 2 |
| PanelBasic | edge meshes | 0 … 5 | 0 … 1 |
| PanelBasic | shadowEars | -311 … 311 | 0 … 542 |
| PanelBasic | shadowSides | -1 … 1 | approximately 0 |
| PanelBasic | shadowselectionnavi | -80 … 80 | approximately 0 |
| SelectionBar | tile / menubar tile | 0 … 1 | 0 … 1 |
| SelectionBar | triangle meshes | -1 … 1 | 0 … 2 |
| SelectionBar | right edge | 0 … 3 | 0 … 1 |
| SelectionBar | outer shadow tile | 0 … 1 | 0 … 1 |
| SelectionBar | shadow edge | 0 … 50 | 0 … 1 |
| Functionbar | panel meshes | 0 … 2 | 0 … 1 |
| Functionbar | left shadow ear | -311 … 0 | 0 … 542 |
| Functionbar | second-level/left shadow quads | 0 … 1 | 0 … 1 |
| Functionbar | top/bottom triangle meshes | 0 … 2 | 0 … 2 |
| Functionbar | edge meshes | 0 … 7 | 0 … 1 |

### Vertex-shader transforms

**PanelBasic**
- Main panel expands from its UVs: `p.x += uv.x * u_SizeX`; `p.z += uv.y * u_SizeZ`.
- Edge strips use vertex-color channels to expand X/Z independently: `p.z += (u_SizeZ - 1) * a_Color.g + (u_SizeZ / 2) * a_Color.r`; `p.x += u_SizeX * a_Color.b`.
- Corner meshes use the `275/300` horizontal factor, `u_CornerSizeZ`, `u_SizeZ` and cut-right uniforms. Top and bottom corners use different cut-right expressions.
- Main-menu ears, side shadows and navigation-selection shadow are independent meshes/materials.

**SelectionBar**
- Tile geometry uses `p.x = u_SizeX * a_Color.b`; `p.z = u_SizeZ * a_Color.g`.
- Triangle geometry expands by `u_SizeX * 275/300` and `u_SizeZ - 1`, with cut-right controlled by `u_CornerSizeZ`.
- Edge and outer-shadow strips have independent vertex programs and masks.
- Tile and menubar tile must remain separate; do not merge them into one panel mask.

**Functionbar**
- Main/second-level panels use `p.x += (u_sizeX1 - 1) * a_Color.b + u_sizeX2 * a_Color.r`; `p.z += (u_sizeZ - 1) * a_Color.g`.
- Edge strips use `u_SizeZ` and `u_OffsetX` to expand along their own axes.
- Triangle/corner geometry uses the same family of `275/300` and `u_CornerSizeZ` cut-right expressions, but with Functionbar-specific shader variants.
- Shadow ears are not a generic scaled copy: the vertex shader derives first-level and second-level X extents from separate `-75` and `-100` offsets, and Z from `u_SizeZ`.

### Confirmed Functionbar PBW defaults

The decoded Functionbar widget exposes these source defaults:
- `SizeX=605`
- `SizeZ=60`
- `OffsetX=132`
- `CornerSizeZ=300`
- `Opacity=1`
- `ContainerActive=1`
- `Composition=0`
- `ShadowEarLeft=1`
- `ShadowLeft=1`
- `NavigationTransparency=0`
- `SecondLevel=0`

These values are widget source units, not browser CSS pixels.

## 4. Where the remaining geometry constants live

The HMI filesystem includes a separate **ConstRegistry WebInspector** under:

`/usr/share/hmi/data/ro/common/webserver/constRegistry/`

Its source map identifies:
- WebSocket endpoint `ws://<headunit-host>:8079/ConstRegistryWS`;
- read request `getConstRegistryEntries`;
- write request `changeConstEntry`.

The inspector obtains its entries from the live runtime. No static ConstRegistry data file or separate constregistry service library was found in the inspected filesystem. The display-specific PBR is only a resource manifest and does not provide these values.

The PBW graphs reference runtime constants including:
- `Global_Panel_ShadowWidth`
- `List_Panel_CornerSizeZ`
- `List_Panel_LeftCornerVisible_minSizeX`
- `List_Panel_LeftCornerVisible_minSizeZ`
- `List_Panel_RightCornerVisible_minSizeX`
- `List_Panel_RightCornerVisible_minSizeZ`
- `Functionbar_Width`
- `Functionbar_Width_SecondLevel`
- `Functionbar_SecondLevelBar_Width`
- `SelectionBar_TopMargin_1Element` … `SelectionBar_TopMargin_5Element`
- `SelectionBar_Spacing_2Element` … `SelectionBar_Spacing_5Element`
- `SelectionBar_Element_Height`
- `SelectionBar_Element_Height_5Elements`
- `SelectionBarCursorOffset`
- `Global_LineHeight_SelectionBar`

These values must be read from the live ConstRegistry or from a source that captures its runtime state. Do not invent replacements. The inspector supports writes, but this research uses only the read request.

## 5. Implementation boundary

The material source is now sufficiently resolved to implement three independent renderers:
1. PanelBasic: mask + noise + separate corner/edge/shadow geometry.
2. SelectionBar: tile and menubar masks, fader outputs, triangles, edge and outer shadow.
3. Functionbar: two panel layers, edge strips, navigation triangles and independent shadow ears.

The renderer must preserve mode-specific PTC colors and PBW fader paths. The unresolved runtime constants should remain explicit inputs until the live ConstRegistry values are available.

Do not transfer this into `work/mgu22-native-climate-shell` until the three research renderers are complete and validated against the source masks/shaders. The production Native Shell was not changed in this pass.

### Token and alias verification correction

A direct line-by-line cross-check of the decoded PTC mode files corrected the earlier SelectionBar edge-E2 transcription: `Content_Panel_Edge_E2` is `#8093A6FF` (RGBA 128,147,166,255), not `#CFE7FFFF`. The JSON palette was corrected accordingly. The token is mode-file stable in the inspected BMW ID8 variants.

PanelBasic's triangle graph has a different alias boundary from SelectionBar:
- PanelBasic output names are `Content_Triangle_T1_V4` / `Content_Triangle_T2_V4`, with graph inputs `Content_Triangle_T1` / `Content_Triangle_T2`.
- SelectionBar outputs are `Content_Panel_Triangle_T1_V4` / `Content_Panel_Triangle_T2_V4`, resolving directly to the PTC `Content_Panel_Triangle_T1` / `T2` entries.
- PanelBasic's package input list declares the `Content_Panel_Triangle_T1/T2` family, but the complete parent import/alias edge from those package inputs to the local `Content_Triangle_T1/T2` graph references is not yet demonstrated. Keep the PTC values available but do not hardcode the PanelBasic alias until that import edge is proven.

The browser material lab is now present on `work/mgu22-native-climate-shell` as a separate research page. Its first pass compiles the original main-surface vertex/fragment shaders against decoded masks and the exported main-surface mesh vertex arrays. It does **not** yet composite the auxiliary corner/edge/shadow/menubar meshes, SelectionBar fader outputs, or Functionbar's distinct second-level texture binding. It is not a final OEM comparison and does not change the Native Shell screen.

## 6. Read-only ConstRegistry WebSocket protocol recovered from the WebInspector bundle

The source map confirms the inspector's actual client protocol, not just the endpoint name:

- WebSocket URL is constructed as `ws://` + `window.location.host` + `/ConstRegistryWS`.
- On socket open, the client emits `getConstRegistryEntries` with an empty object.
- The outbound JSON envelope is `{"command":"getConstRegistryEntries","data":{}}`.
- The client listens for `sendConstRegistry`; its `data` payload is assigned to the table's entries.
- It sends `alive` with an empty object every five seconds.
- The inspector also contains an edit path: `changeConstEntry` with `{name, value}`. **Do not invoke this path** for our extraction.

Equivalent ColorRegistry client structure:
- WebSocket path `/ColorRegistryWS`;
- `getColorGroups` to enumerate groups, followed by color retrieval;
- the client displays normalized RGBA and uses `toHex8String()`;
- `changeColor` is an edit operation and is not required for extraction.

This gives a precise read-only capture route for the missing global geometry constants. It still requires a browser session that can reach the head unit's own WebInspector host; GitHub Pages cannot access the vehicle-local `ws://` endpoint. No live values were read in this pass.
