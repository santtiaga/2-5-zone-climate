# MGU22 StageBackground bitmap extraction and first browser application (2026-12-03)

## Source retrieval

A focused GitHub Actions workflow hydrated the LFS-backed common-widget and widgetasset delivery packages without requiring a user upload.

- Workflow: `.github/workflows/mgu22-surface-export.yml`
- Initial export run: `46983919094`
- Artifact: `mgu22-native-surfaces` (31.9 MB)
- Artifact SHA-256: `cdc91d37b01dae66b1ecf0af4ebf35e5909979072d1540388152e4169a1edbde`
- Decoder: repository tool `tools/decode_ramses_27_bitmaps.py`
- RAMSES bitmap version: `27.0.140`

The export includes original widget PBW definitions, widgetasset bundles (scene PBX, effect resources, mesh resources and attributes, bitmap resources and ID sidecars), plus decoded bitmap PNGs where the format is supported.

## StageBackground: confirmed source contract

Common widget definition:
`ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/StageBackground.pbw`

Asset delivery:
`swfk_0000a6b1_007_023_004/rootfs/id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/`

PBW vocabulary confirms:
- widget type `eWidgetType_StageBackground`;
- stage types `MainMenu`, `Home`, `Tablestack`, `List`, `Standard`, `Player`, and `Dimmed`;
- `StageSpotBrightness` / `eParam_StageSpotBrightness`;
- `StageVisible` / `eParam_StageVisible`;
- `StageType` / `eParam_StageType`;
- a shared/proxy contract named `stageBackgroundControl`.

The stage scene has one authored background shape, `BackgroundShape`, using `fx_background1SG`. Its shader interface includes `u_SizeX`, `u_SizeZ`, `u_uv_mul`, `u_Opacity`, `u_ListSpot`, `u_intensity`, `u_home`, `u_dim`, `u_ColorA`, `u_ColorB`, `u_ColorGlow`, `u_Color_Spot_A`, and `u_Color_Spot_B`.

### Original StageBackground bitmaps

| Bitmap | Dimensions | Pixel format |
|---|---:|---|
| `tex_floorspot_bitmap` | 1438 × 360 | RGBA8888 |
| `tex_floorspot1_bitmap` | 1439 × 360 | RGBA8888 |
| `tex_floorspot2_bitmap` | 1440 × 480 | RGBA8888 |

These are real full-color light-spot maps, not generic dark background images. They are intended to be composed with the StageBackground shader and its stage-type/intensity/color parameters. Their appearance in isolation is not the final rendered scene.

## Distinguish ColorBackground from StageBackground

`ColorBackground.pbw` is a separate widget family. It exposes `ColorA`, `ColorA2`, `ColorB`, widget width/height, opacity and the color-card asset. The `id8_colorbackground` delivery contains a single `tex_colorcard_RUEKO_bitmap` at 800 × 375, format code 1 (one byte per pixel in the current decoder metadata). This is a color-card/color-picker surface, not evidence for the global application stage background. Do not substitute it for StageBackground.

## PanelBackground: confirmed multi-layer material construction

Common widget definition: `PanelBackground.pbw`.

The PBW exposes independent controls for:
- panel type and composition;
- width/height adjustments and opacity;
- left/right corner visibility and corner size;
- container-active and navigation-transparency state;
- second-level-bar width;
- shadow visibility/strength/width and separate right/left/ear/navigation shadows.

The `id8_panel_basic` scene separates navigation-selection shadow, side shadow, main-menu-ear shadow, main panel, top/bottom corner shapes and left/right edge geometry. The main panel uses `mat_panel` with `u_ColorA/B/C`, opacity, container-active and navigation-transparency uniforms. Corner and edge treatments have their own geometry/materials and parameters.

Its bitmap manifest includes a 256×256 panel texture, 311×542 shadow texture, 256×256 navigation-selection shadow, 4×64 corner/edge strips, 128×4 shadow strip, and a 32×32 one-byte panel-noise texture. The RGB textures are material inputs; they should not be used as finished panel fills without reproducing the material/shader composition.

The `id8_panel_popup` scene likewise has a separate shadow, main tile, left/right triangle assemblies and an all-edges surface. It has dedicated noise/tile/edge/corner/shadow textures.

## DirectTouchButton: confirmed surface and feedback layers

Common widget definition: `DirectTouchButton.pbw`.

The scene contains:
- a separate shadow shape;
- a background shape with light/dark color and size/opacity inputs;
- a translated segmented-indicator branch with segment count, angle, spacing, glow, shadow, enabled/disabled opacity and color controls.

Original bitmap inputs include 120×33 RGBA one/two/three-segment textures and a 239×236 RGB shadow texture. This confirms that the native button family is not a plain filled rectangle; the feedback/indicator layer is separately authored.

## Browser implementation

Added `web-preview/mgu22-ui-oem-stage.css` and linked it from `web-preview/mgu22-native-shell.html`. The CSS uses the three unmodified StageBackground PNGs as subtle screen-blended ambient layers over the existing dark stage base.

This is deliberately marked as a browser approximation: the proprietary shader, mesh projection, `StageType` switching, exact uniform values and runtime opacity/intensity behavior have not been reconstructed. The actual OEM bitmaps are reused; the final composition is not claimed to be pixel-identical.

A follow-up workflow run is configured to copy the three original PNGs into `web-preview/assets/id8-stage/` and push them to the implementation branch. The run must finish successfully before the live Pages deployment can be considered updated.

## Next technical pass

1. Verify the three PNGs have been committed to the preview asset folder and the Pages deployment serves them.
2. Decode the StageBackground and PanelBasic mesh CTM data to obtain quad geometry and UVs.
3. Inspect the effect resource records and shader bindings to recover blend modes and parameter-to-texture roles.
4. Parse PBW/PBA fields and applet instances to determine the StageType used by ordinary application pages (as distinct from Start Menu).
5. Reconstruct PanelBackground as separate base panel, corner, edge, shadow and navigation-selection layers. Keep all values and assumptions labelled by evidence level.
