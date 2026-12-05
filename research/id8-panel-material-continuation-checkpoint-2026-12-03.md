# MGU22 panel material continuation checkpoint (2026-12-03)

## Scope and isolation

This checkpoint continues the material reconstruction in the research track only. Do not edit `work/mgu22-native-climate-shell`, `main`, the legacy climate app, or the Native Shell renderer until all three material families and their auxiliary branches are verified.

Execution order:
1. PanelBasic: corners, edge strips, side shadows and navigation-selection shadows.
2. SelectionBar: menubar, triangles, edges, outer shadow and ColorFader/WI fader outputs.
3. Functionbar: second-level panel, left shadow ear, navigation triangles, edge strips and shadow layers.

The existing browser material lab remains a diagnostic harness, not a production shell component.

## Audit of the current material lab

The work-branch lab currently loads only one main mesh per family:
- PanelBasic: `panelShape`, `fx_panel.vert/frag`, base RGB mask and 32x32 noise.
- SelectionBar: `selectionbarShape`, `fx_tile.vert/frag`, base tile mask and 64x64 noise.
- Functionbar: `panelsShape`, `fx_panels.vert/frag`, with both sampler slots temporarily bound to the same base mask.

It does not yet draw the auxiliary meshes or independent effects. SelectionBar currently bypasses the PBW ColorFader_Player and WI_ColorFader5/6 stages. Functionbar currently draws only the first level and has no verified second-level texture sampler join. PanelBasic's corners, edges and shadows are also omitted. The lab's SizeX/SizeZ sliders are explicitly preview inputs for PanelBasic and SelectionBar, not recovered runtime values.

Do not mistake these omissions for missing source assets: the research extraction reports already confirm separate meshes/effects and source masks for these branches.

## PanelBasic: confirmed source structure and remaining work

The decoded `id8_panel_basic` scene contains distinct meshes/effects for:
- main panel body;
- top and bottom cut-corner shapes;
- left/right edge strips;
- navigation-selection shadow;
- side shadows;
- main-menu ear shadows.

The main body is a four-vertex mesh; each cut-corner mesh has seven vertices. Edge and shadow geometry is separate. The source fragment shader is a three-channel RGB-mask material: green weights base color, red weights the active-dependent middle color, blue weights the active-dependent highlight color. A separate 32x32 single-channel noise input perturbs the material; alpha incorporates opacity and navigation-transparency state; output uses gamma 2.2.

The PBW logic graph establishes that left/right corner visibility depends on widget width/height, per-panel-type minimum SizeX/SizeZ values and explicit corner-visible flags. Therefore, corners cannot be represented by a fixed CSS radius.

### PanelBasic next extraction tasks

1. Enumerate every PanelBasic mesh/effect pair from the decoded geometry manifest and preserve its original mesh identifier.
2. Extract each auxiliary mesh's complete vertex attributes, indices, local bounds and UV ranges: top/bottom corners, left/right edges, navigation-selection shadow, side shadows and main-menu shadow ears.
3. Inspect each corresponding vertex/fragment shader and sampler manifest; distinguish RGB material masks from alpha-only shadow masks.
4. Join PanelBackground PBW inputs to exact ColorRegistry keys for `u_ColorA/B/C`, opacity, container-active and navigation-transparency. Keep semantic candidates separate from confirmed joins.
5. Recover the named ConstRegistry minimum-size constants and corner-size inputs used by `CornerLeft`/`CornerRight`; retain source units and transformations.
6. Record the runtime geometry equations and branch conditions before building a browser composite.

## SelectionBar: queued after PanelBasic

The decoded SelectionBar is a multi-mesh assembly: base tile, menubar tile, normal/menubar cut-corner triangles, right edge and outer shadow. Its shader families include `fx_tile`, `fx_tileMenubar`, `fx_triangle`, `fx_triangleMenubar`, `fx_edge`, `fx_shadow_outer` and `WI_HwShader2`.

Source masks include `tex_tile_bitmap` (32x4), `tex_ManubarMask_bitmap` (128x4), `tex_edge_bitmap` (4x32), `tex_shadow_outer_bitmap` (64x4), `tex_noise_tile_bitmap` (64x64), and two WI textures (325x480 and 4x128).

The shared SelectionBar PBW contract separates background and back-area proxies. Its background supports a dynamic override path (`UsedBGPanel` selects override/overriding/base background). Button layout also depends on visible element count, including a distinct five-element branch.

Next, after PanelBasic is complete: decode the menubar and both triangle mesh branches; recover all per-material uniform defaults; trace ColorFader_Player and WI_ColorFader5/6 through PBW logic and output channels; then implement the fader stage without replacing the source colors with guessed static values.

## Functionbar: queued third

The Functionbar package is confirmed in the hydrated SWFK delivery. Its PBW defaults include Opacity=1, SizeZ=60, SizeX=605, ContainerActive=1, Composition=0, ShadowEarLeft=1, ShadowLeft=1, CornerSizeZ=300, NavigationTransparency=0, OffsetX=132 and SecondLevel=0. These are source widget units/defaults, not CSS pixels.

Its shader uses two RGB mask samplers and independent base/mid/high colors. Exact PBW key joins are established:
- `u_ColorA` <- `Content_Panel_P1_V4`
- `u_ColorC` <- `Content_Panel_P2_V4`
- `u_ColorB` <- `Content_Panel_P3_V4`
- edge uniforms <- `Content_Panel_Edge_E1_V4` and `Content_Panel_Edge_E3_V4`
- navigation triangle uniforms <- `Content_Panel_Triangle_T1_V4` and `Content_Panel_Triangle_T2_V4`
- shadow <- `Content_Global_Shadow_V4`

The V4 runtime values are not yet present in the inspected default DIDUI PTC registry or the generic HMI system PBC. Do not substitute similarly named ID8_2 tokens or the base registry's unversioned tokens until the provider/version is proven.

The decoded Functionbar geometry has separate main panel, left shadow-ear (local X -311..0, Z 0..542), second-level shadow, edge strips, top/bottom navigation triangles and shadow layers. These are local mesh-space bounds, not screen dimensions.

## Evidence and completion criteria

A material branch is complete only when:
- every relevant mesh/effect is enumerated and independently addressable;
- all source textures are identified by sampler and channel semantics;
- geometry is tied to PBW inputs and ConstRegistry constants, with source units distinguished from screen pixels;
- color values are tied to exact PBW keys and the correct registry/provider/version;
- the browser test harness renders each submesh/material independently and then as a composite;
- unresolved values are visibly labelled as unresolved, never silently approximated.

Only after PanelBasic, SelectionBar and Functionbar meet these criteria should their renderer be considered for transfer into the Native Shell.
