# MGU22 Native Shell — source-backed material renderer checkpoint (2026-12-03)

## Branch boundary

- Work branch: `work/mgu22-native-climate-shell`.
- The existing `main`, old working climate app and research branches were not modified.
- This is a browser research renderer. It does not issue vehicle commands or claim native-runtime pixel equivalence.

## Integrated in this checkpoint

### PanelBasic — main material pass

Mounted by `web-preview/mgu22-ui-native-materials.js` into the active applet `.workspace`.

Inputs loaded at runtime from the decoded delivery:

- `assets/id8-panel-materials/id8_panel_basic/shaders/fx_panel.vert`
- `assets/id8-panel-materials/id8_panel_basic/shaders/fx_panel.frag`
- `assets/id8-panel-materials/id8_panel_basic/geometry.json`, selecting the decoded `panelShape.ctm` attribute set
- `bitmaps/tex_panel_bitmap.png` (256 × 256 RGB mask)
- `bitmaps/tex_panelNoise_bitmap.raw` (32 × 32 single-channel noise)
- `assets/id8-panel-materials/palette.json`, Adaptive `Content_Panel_P1/P2/P3` keys

The original shader is executed in WebGL; the mask is not flattened into a pre-colored screenshot. Its red/green/blue channels remain the material weights, and the 32 × 32 noise remains a separate texture input. The original source shader's linearization, `u_ContainerActive`, opacity and navigation-transparency terms are retained.

The canvas is placed behind applet content. Its width/height uniforms are currently derived from the browser applet content box so the decoded mesh can be exercised at responsive sizes. These CSS-pixel values are **not** asserted to be the MGU runtime ConstRegistry defaults.

### SelectionBar — independent tile material base pass

Mounted by `web-preview/mgu22-ui-native-selectionbar.js` into the shared `.appnav.selectionbar` surface.

Inputs:

- `id8_panel_selectionbar/shaders/fx_tile.vert` and `fx_tile.frag`
- `id8_panel_selectionbar/geometry.json`, selecting `selectionbarShape.ctm`
- `tex_tile_bitmap.png` and `tex_noise_tile_bitmap.png`
- Adaptive `Content_Panel_P1/P2/P3` palette entries

This is a distinct shader/material path from PanelBasic. The browser navigation buttons retain their existing selected/focus interaction states above the material canvas. The separate menubar mask, triangle, edge and outer-shadow meshes/materials, plus the PBW ColorFader_Player / WI_ColorFader5/6 state chain, are not yet composed into this base pass.

## Remaining work — not represented as complete

### PanelBasic auxiliary composition

The base `panelShape` is rendered, but the complete panel is not yet assembled. Still to add from the same decoded geometry/effect delivery:

- top/bottom corner meshes and their separate shaders;
- edge strips;
- navigation-selection shadow mesh/material;
- side shadows;
- main-menu ear shadows.

Do not substitute `tex_shadowmainmenu_bitmap` as panel fill. Keep the shadow and body materials separate.

### Functionbar

The decoded delivery includes `fx_panels`, corner shaders, left-shadow shaders, a two-level mesh and a bitmap manifest. The PBW default geometry values recorded in the material lab are `OffsetX=132`, `SizeX=605`, `SizeZ=60`, `ContainerActive=1`.

The complete renderer is intentionally not mounted yet: the two sampler bindings and auxiliary material branches must be resolved from the source scene/PBW join before choosing which decoded texture is bound to `tex0` and `tex1`. The current standalone material lab explicitly labels its duplicate base-mask binding as provisional; this checkpoint does not promote that shortcut into the Native Shell.

### StageBackground

The recovered shader composition is documented in `docs/mgu22-visual-composition-and-icon-architecture-2026-12-03.md`: base gradient, alpha glow, Home spot, Player/List spot, stage-type selection, dim overlay, opacity and vertex fade. The three original floor-spot bitmap inputs are present under `web-preview/assets/id8-stage/`.

The exact fragment shader source and runtime StageType/uniform/color bindings are not yet in the browser bundle. The existing CSS alpha-mask layer remains a labelled approximation; no replacement shader with guessed colors/uniforms is presented as OEM-exact.

## Geometry and evidence limits

- Geometry arrays are decoded from the RAMSES 27 mesh delivery and retained in `geometry.json`; mesh names and attribute sets remain explicit.
- Functionbar PBW defaults are source-derived; PanelBasic and SelectionBar browser dimensions are responsive preview inputs until the corresponding runtime ConstRegistry values are joined.
- PBW/PBA establish component contracts and source parameter names, but serialized child order is not assumed to be draw order.
- ColorFader outputs, full registry precedence, exact runtime dimensions, auxiliary mesh placement and physical-device comparison remain open.
- No universal CSS panel radius, card fill or generic shadow is used as a substitute for these materials.

## Next implementation order

1. Complete PanelBasic auxiliary meshes/materials and responsive corner visibility.
2. Resolve and compose SelectionBar menubar/triangle/edge/shadow materials and PBW state transitions.
3. Join Functionbar scene sampler slots to the exact two textures, then compose both panel levels and their separate shadow/corner meshes using PBW geometry defaults.
4. Port StageBackground from the recovered GLSL and bind the actual StageType, spot textures, color registry values, dim and opacity inputs.
5. Join shared applet PBA instances and ConstRegistry dimensions, then validate the browser composition against an MGU22 capture.
