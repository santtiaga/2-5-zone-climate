# OEM round-slider button cursor asset — geometry and state graph

Source asset: `id8/widgetasset/deliveries/climatesliderbuttoncursor/`, referenced by `LT_Slider_ClimateRound.pbw` from the `ClimateRoundSliderButtonIncrease` and `ClimateRoundSliderButtonDecrease` controls (`ButtonTop` and `ButtonBottom`). The central round control is a separate `id8_climate_slider_round` asset with its own `ClimateRoundTouchArea`; this button mesh must not be mistaken for the central dial's progress indicator.

## Exact mesh geometry

All four scene objects reuse the same quad arrays:

- position vertices: `(-130, 0, +52)`, `(+130, 0, +52)`, `(+130, 0, -52)`, `(-130, 0, -52)`
- UV vertices: `(0,1)`, `(1,1)`, `(1,0)`, `(0,0)`
- indices: `[0,1,3, 1,2,3]`
- mesh dimensions: `260 × 104` scene units
- widget `Width` default: `260`
- parent `scale` transform: `0.8769230247` on all axes
- each state group has `translateZ = +50`; with local half-height 52, the bottom edge is at Z=-2 before parent scaling.

The scaled default quad is approximately `227.99999 × 91.2` units. The lower edge protrudes about `1.75385` units past the local Z=0 baseline. The trapezoid silhouette is texture-defined, not vertex-defined: all four states use the same quad.

## Four state layers

| Scene layer | Material/effect | Texture inputs | State gate | Colour content |
|---|---|---|---|---|
| `frameShape` | `WI_HwShader1SG` / `WI_HwShader1` | `WI_Texture2d1` → `tex0` | always present | `Content_Climate_Slider_Bright_V4` |
| `activeShape` | `WI_HwShader4SG` / `WI_HwShader1` | `WI_Texture2d7` → `tex0` | `IsSelected` | `Content_Climate_Slider_Bright_V4` |
| `pressedShape` | `WI_HwShader2SG` / `WI_HwShader2` | `WI_Texture2d2` → `tex0` | `IsPressed` | `Climate_Cursor_Pressed_P1_V4`, `Climate_Cursor_Pressed_P2_V4` |
| `cursoredShape` | `WI_HwShader2SG1` / `WI_HwShader3` | `WI_Texture2d5` → `tex0`; `WI_Texture2d10` → `tex1` | `Cursored` | `Content_CursorA1_V4`, `Content_CursorA2_V4`, `Content_CursorA3_V4` |

All four layers receive the widget `Opacity`. The `Width` parameter is connected to the parent `scale` transform through `addDoubleLinear1.output`.

## Original shader behavior

Full extracted vertex/fragment source is committed under `assets/oem_id8/cursor/effect_00.vert/.frag` through `effect_02.vert/.frag`.

- `WI_HwShader1`: one sampler; uses sampled red as output alpha and `u_Color1` as colour. Its source contains the optimized constant `u_Selected = 0`.
- `WI_HwShader2`: one sampler; blends `u_Color1` and `u_Color2` using sampled green, and uses sampled blue as alpha. Its source contains optimized constant `u_Pressed = 0`.
- `WI_HwShader3`: two samplers; sampled alpha from `tex0` gates opacity, while the RGB channels of `tex1` weight `u_Color1`, `u_Color2`, and `u_Color3`.

The cursor asset's three effect TOC entries map uniquely by shader interface:
- TOC 0: `WI_HwShader3` (two samplers, three colours)
- TOC 1: `WI_HwShader1` (one sampler, selected variant)
- TOC 2: `WI_HwShader2` (one sampler, pressed variant)

## Bitmap TOC candidates

The five bitmap resources decode to:
- TOC 0: 260×104 RGBA, rectangular red/green/blue gradient mask
- TOC 1: 260×78 RGBA, sparse three-channel pattern; RGB channels are weakly anticorrelated and therefore suitable as separate colour masks
- TOC 2: 260×78 RGBA, denser patterned mask
- TOC 3: 260×104 RGBA, trapezoid-shaped gradient mask
- TOC 4: 260×78 RGBA, patterned opacity mask

High-confidence semantic assignment from dimensions, scene sampler order and shader channel use:
- `WI_Texture2d1` → TOC 0 (frame)
- `WI_Texture2d7` → TOC 3 (active trapezoid)
- `WI_Texture2d2` → TOC 2 (pressed)
- `WI_Texture2d5` → TOC 4 (cursored tex0 opacity mask)
- `WI_Texture2d10` → TOC 1 (cursored tex1 RGB colour masks)

The PBX semantic IDs and `.ids` sidecar names match exactly, but the RAMSES TOC content hashes are a separate identity layer. The five bitmap assignments above are therefore documented as high-confidence image/shader-role matches, not as a direct hash join.

## Relevance to the UI recreation

This is the actual OEM artwork and state layering for the round slider's increase/decrease button controls. The protrusion below the local baseline follows directly from its mesh Z extents and group translation. It is not evidence for the geometry of the central dial's progress indicator. The browser implementation should preserve these four button layers and their separate state gates instead of collapsing them into one CSS polygon.
