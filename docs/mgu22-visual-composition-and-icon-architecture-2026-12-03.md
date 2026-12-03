# MGU22 visual composition and icon architecture — 2026-12-03

## Scope and evidence standard

This note consolidates the recovered ID8 StageBackground, PanelBackground, shared app-chrome PBW/PBA, shader/mesh, ColorRegistry and bitmap-icon findings for the browser Native Shell.

Target: the visual language of running MGU22 / iDrive 8 applications. Start Menu, launcher tiles and OS 8.5 QuickSelect are excluded. The browser implementation is a research renderer, not a claim of pixel-exact BMW reproduction.

Evidence labels used below:
- **Confirmed**: directly decoded shader, PBW/PBA contract, bitmap payload or exact registry key/value.
- **Partially joined**: source family and behavior are known, but runtime values or consumer binding are not.
- **Provisional**: project-side CSS/artwork used only as a visual approximation.

## 1. StageBackground: global stage composition

The recovered `id8_Background_Stage` fragment shader composes the application stage as a sequence of layers:

1. Base vertical gradient between `u_ColorB` and `u_ColorA`, driven by `uv.y * 1.7`.
2. Background glow tinted by `u_ColorGlow`, using only the alpha channel of `tex0`.
3. Home spot using `tex1.g + tex1.b` as the interpolation factor between `u_Color_Spot_B` and `u_Color_Spot_A`; alpha is `tex1.a * u_intensity`.
4. Player/List spot using `tex2.g * u_ListSpot` for color interpolation and `tex2.a * u_intensity` for alpha.
5. Home versus Player/List composition controlled by `u_home`.
6. Spot-over-gradient compositing.
7. Dim overlay from `u_ColorA`, alpha 0.45 scaled by `u_dim`.
8. Final `u_Opacity` and vertex-driven fade.

The stage mesh is one four-vertex normalized plane. Vertex data and shader UV projections position the apparent light pools; they are not independent CSS cards.

**Current browser state:** `mgu22-ui-oem-stage.css` uses the original `tex_floorspot_bitmap` only as a low-opacity alpha mask for a restrained glow. Home and Player/List textures are intentionally not drawn until the active StageType and runtime uniforms are joined. The gradient, dimmer and spot colors remain project-provisional.

## 2. PanelBackground: channel-mask materials and geometry

The common `PanelBackground.pbw` routes panel types to distinct deliveries:

| Panel type | Delivery |
|---|---|
| default / specialcharacters | `id8_panel_basic` |
| popup | `id8_panel_popup` |
| overlay | `id8_panel_widget_overlay_element` |
| toolbelt | `id8_panel_toolbelt` |
| toolbelt_8_2 | `id8_panel_toolbelt_8_2` |
| statusbar | `id8_panel_statusbar` |
| functionbar / functionbarNoShadowEars | `id8_panel_functionbar` |
| selectionbar | `id8_panel_selectionbar` |
| banner | `id8_panel_banner` |
| tiles | `id8_panel_tiles` |

The `PanelBasic` 256×256 panel bitmap is an RGB material mask, not a finished visible texture:
- green weights base color `u_ColorA`;
- red weights a middle layer interpolated from `u_ColorA` to `u_ColorB` by `u_ContainerActive`;
- blue weights a highlight layer interpolated from `u_ColorA` to `u_ColorC`;
- output alpha is derived from the sum of mask channels and then modified by opacity/navigation-transparency;
- a separate 32×32 single-channel noise texture adds material variation;
- output is gamma-adjusted at 2.2.

The panel is a mesh composition: body, top/bottom cut corners, edge strips, navigation-selection shadow, side shadows and main-menu ear shadows. Corner visibility is responsive to panel width/height and type-specific minimum-size logic. A single CSS rectangle with one border radius is not an equivalent implementation.

The SelectionBar, StatusBar, Toolbelt, Toolbelt 8.2, Popup, Overlay and Functionbar are separate material families. In particular:
- SelectionBar has its own tile/menubar masks, corner triangles, edge strip, outer shadow and noise.
- StatusBar has a panel mesh and independent shadow mesh/material.
- Toolbelt 8.2 is a separate procedural shader family, not a recolor of standard Toolbelt.
- Functionbar is a multi-mesh panel assembly; do not use the shadow-main-menu texture as panel fill.
- Tile panel assets are not in scope for the running application shell.

Original decoded panel bitmap inputs are published under `web-preview/assets/id8-panels/`. They are source shader inputs, not finished screenshots. The browser Native Shell does not yet render them through the original panel shaders.

## 3. Shared application composition

Cross-applet PBA evidence from Seat Settings and Equalizer confirms a reusable application structure:

1. Shared Titlebar area/proxy with a `LT_Titlebar_Regular` title child.
2. Applet content: table, list, graphic or controls.
3. Optional SelectionBar with independent background and back-area shared components.
4. Optional Controlbar/Functionbar with its own PanelBackground and second-level list.

Relevant PBW contracts:
- `LT_Titlebar`: title text class and separate horizontal/vertical text margins.
- `TitlebarSharedProxy`: redirection, visibility, active/focus, opacity, stack-consumer and override behavior.
- `LT_State_SelectionBar`: item list, background proxy, back-area proxy, cursor/focus, opacity and content visibility.
- `LT_Button_SelectionBar`: optional icon/graphic, text visibility, selected state and visible-item-count-dependent layout.
- `LT_State_Controlbar`: static/dynamic and second-level lists, focus, scroll fade and panel visibility.
- `LT_Button_Controlbar`: one-row, checkbox, radiobutton and OnOffSwitch variants with small/large layouts.

PBW logic confirms SelectionBar icon spacing changes when five items are visible. Controlbar button geometry depends on small/large size and selection type. These are stateful component contracts, not generic tab/button templates.

## 4. DirectTouchButton and control states

The decoded DirectTouchButton shader uses separate light/dark color pairs for small and large controls, selected through `u_large`, with opacity and scroll fading. Segmented indicators use multiple textures and independent segment, active, disabled, highlight, shadow and glow parameters.

The browser OEM Controls screen currently reproduces the component structure and interaction states with project CSS. It does not yet reproduce the original DirectTouchButton shader/material or exact geometry.

## 5. Icons: confirmed bitmap versus placeholders

### Confirmed original resources

The Fan family is currently the only icon family joined end-to-end to decoded bitmap payloads and rendered in the Native Shell:

| Resource | Payload | Dimensions | RAMSES sidecar identity |
|---|---|---:|---|
| `icon_Fan` / `icon_Fan_V01.png` | ARGB1555 | 84×84 | `f08c872a9b341c7db2d134e3881aa81c` |
| `icon_Fan_filled` / `icon_Fan_filled_V01.png` | RGBA8888 | 84×84 | `c45ceebfd0bafbec826366307f2886bf` |

The default and filled bitmaps are separate resources with different pixel formats. Their sidecar identities are RAMSES resource identities, **not PBA FIDs**. The Native Shell uses them in DirectTouchButton examples to demonstrate two appearances; the exact selected-state binding to that control family is still not proven by a consuming PBA state graph.

### Current project placeholders

The generic icons in `mgu22-ui-graphics.js` (settings, assist, lighting, seats, media, equalizer, efficiency, modes, doors, display, playback and chevron) are project-authored SVG placeholders. The asset catalogue marks them as `project-placeholder`, `not-oem`, with null resource IDs and source packages. They must not be presented as original BMW artwork.

Other climate bitmap packages exist in the hydrated export, but must be decoded, inventoried and joined to their PBW/PBA consumers and state branches before replacing any placeholder. A filename suffix such as `_filled` alone does not prove that the asset is the selected-state variant for a particular navigation control.

## 6. Color and typography provenance

The default ID8 ColorRegistry contains 948 definitions. Confirmed values include:
- `Content_Button_Background` = `#060D13` (used only for the OEM-control button material example);
- climate Hot1/Hot2 = `#EF1616` / `#FF3031`;
- climate Cold1/Cold2 = `#1871D7` / `#2D8BF7`;
- climate neutral slider background tokens = `#17191A` and `#3E4145`.

Climate tokens must not be generalized into global app-window or panel colors. Functionbar PBW/shader joins identify exact V4 keys for panel base/mid/high, edges, triangles and shadow, but their values are not yet present in the decoded default registry export. The additional system registry is the next source to inspect; do not substitute a similarly named token or a different registry variant.

Four BMWTNAutomotive font files were inspected in the extraction artifact: Light (300), Regular (400), Medium Condensed (500/width class 3) and Regular Condensed (400/width class 3). The browser preview does not load proprietary font binaries; use measured metrics for layout research, not a false claim that BMW Type Next is active.

## 7. Implementation boundary and next investigations

Current state:
- StageBackground: original alpha mask used as a CSS glow approximation; full shader uniforms unresolved.
- PanelBackground: original source masks/noise/geometry published; panel shader rendering not yet implemented.
- Functionbar: shader, PBW color-key joins and mesh geometry decoded; V4 registry values unresolved.
- Titlebar/SelectionBar/Controlbar: PBW/PBA component topology confirmed; some applet-level instance overrides and exact geometry remain unresolved.
- Fan icons: two original bitmap variants decoded and shown in examples; production navigation state binding not confirmed.
- Other generic icons: placeholders.

Next work, in order:
1. Decode `system_colorregistry.pbc` and verify whether it contains the exact Functionbar V4 keys; preserve registry provenance and precedence.
2. Join StageBackground and PanelBasic shader uniforms to runtime StageType/PBA/PBW values and exact registry keys.
3. Extend the PBA/PBW resource join to identify which original bitmap/icon resources are consumed by the common SelectionBar and Controlbar, including selected/default/disabled branches.
4. Decode the remaining climate icon bitmaps and publish a manifest containing source package, resource ID, sidecar ID, pixel format, dimensions, hash and confirmed consumer.
5. Port the StageBackground and PanelBasic/Functionbar shaders to a small browser WebGL renderer only after their inputs are joined. Keep the existing CSS stage approximation explicitly labelled until then.
6. Compare the preview against a real MGU22 application capture before claiming pixel-level fidelity.

## References

- `research/id8-stage-panel-shader-mesh-decode-2026-12-03.md`
- `research/id8-panelbackground-type-asset-joins-2026-12-03.md`
- `research/id8-shared-app-chrome-widget-contracts-2026-12-03.md`
- `research/id8-shared-widget-pbw-logic-joins-2026-12-03.md`
- `research/id8-functionbar-shader-pbw-color-joins-2026-12-03.md`
- `research/id8-application-pba-cross-check-2026-12-03.md`
- `docs/mgu22-native-shell-visual-refinement-2026-12-03.md`
- `docs/mgu22-oem-font-color-icon-resource-join.md`
