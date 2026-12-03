# ID8 climate round: named scene bindings

Decoded from the supplied `id8_climate_slider_round/scene.pbx`. These are named object/material/effect/texture relationships in the scene graph; they do not by themselves prove the numeric TOC index of each resource in `effects.res` or `bitmaps.res`.

| Scene object | Material | Effect | Texture |
|---|---|---|---|
| `backgroundShape` | `mat_background` | `fx_background` | `tex_background_bitmap` |
| `reflectionShape` | `mat_reflectionSG` | `fx_reflection` | `tex_reflection_bitmap` |
| `reflection_frameShape` | `mat_reflection_frame` | `fx_reflection_frame` | `tex_reflection_frame_bitmap` |
| `reflection_midShape` | `mat_reflection_mid3SG` | `fx_reflection_mid` | `tex_reflection_mid_bitmap` |
| `progress_backgroundShape` | `mat_progress_backgroundSG` | `fx_progress_background` | `tex_progress_background_bitmap` |
| `outline_roundShape` | `mat_outline_roundSG` | `fx_outline_round` | `tex_outline_round_bitmap` |
| `glow_reflectionglowShape` | `mat_glowSG` | `fx_glow` | `tex_glow_bitmap` |
| `progress_outerglowShape` | `mat_progress_outerglowSG` | `fx_progress_outerglow` | `tex_progress_outerglow_bitmap` |
| `progress_innerglowShape` | `mat_progress_innerglowSG` | `fx_progress_innerglow` | `tex_progress_innerglow_bitmap` |
| `progressShape` | `WI_HwShader1SG` | `fx_progress` | `tex_progress_bitmap` |
| `progress_outlineShape` | `fx_progress_outlineSG` | `fx_progress_outline` | `tex_progress_outline_bitmap` |
| `divisions_Lieber_einzel_elemente_bauenShape` | `mat_divisions_Lieber_einzel_elemente_bauen` | `fx_divisions_Lieber_einzel_elemente_bauen` | `tex_divisions_Lieber_einzel_elemente_bauen_bitmap` |
| `outline_midShape` | `mat_outline_mid` | `fx_outline_mid` | `tex_outline_mid_bitmap` |
| `outline_leftShape` | `mat_outline_left` | `fx_outline_left` | `tex_outline_left_bitmap` |
| `outline_rightShape` | `mat_outline_left` | `fx_outline_left` | `tex_outline_left_bitmap` |

## Confirmed division effect

The serialized effect resource containing uniforms `u_progress`, `u_segments`, `u_Scale`, function `subdivs()` and alpha subtraction `u_Opacity - div` is the tick-mark shader. Its resource TOC index is 8 in this asset build. The named scene binding above independently identifies the tick-mark effect as `fx_divisions_Lieber_einzel_elemente_bauen`.

## Remaining binary-link task

The scene gives the semantic names, while the resource files contain hashed IDs and RAMSES serialized material records. The remaining step is to resolve the hash/reference chain so each named effect and bitmap is assigned its exact TOC index and payload. Do not infer this from alphabetical `.ids` order.
