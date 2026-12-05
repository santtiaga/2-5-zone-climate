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


## Exact main-TOC indices recovered from the original `.ids` sidecars

The semantic IDs in `bitmaps.res.ids` and `effects.res.ids` were joined to the main TOC by reversing the bytes in each uint64 half of the 128-bit ID. The embedded shader-resource hash in each effect TOC metadata record then links to the extracted GLSL pair. The numeric fields below are main-TOC indices, not payload sequence positions.

| Scene object | Effect | Effect TOC | Texture | Bitmap TOC |
|---|---|---:|---|---:|
| `backgroundShape` | `fx_background` | 11 | `tex_background_bitmap` | 1 |
| `reflectionShape` | `fx_reflection` | 13 | `tex_reflection_bitmap` | 13 |
| `reflection_frameShape` | `fx_reflection_frame` | 2 | `tex_reflection_frame_bitmap` | 4 |
| `reflection_midShape` | `fx_reflection_mid` | 0 | `tex_reflection_mid_bitmap` | 0 |
| `progress_backgroundShape` | `fx_progress_background` | 8 | `tex_progress_background_bitmap` | 7 |
| `outline_roundShape` | `fx_outline_round` | 3 | `tex_outline_round_bitmap` | 8 |
| `glow_reflectionglowShape` | `fx_glow` | 5 | `tex_glow_bitmap` | 6 |
| `progress_outerglowShape` | `fx_progress_outerglow` | 6 | `tex_progress_outerglow_bitmap` | 11 |
| `progress_innerglowShape` | `fx_progress_innerglow` | 10 | `tex_progress_innerglow_bitmap` | 9 |
| `progressShape` | `fx_progress` | 12 | `tex_progress_bitmap` | 5 |
| `progress_outlineShape` | `fx_progress_outline` | 1 | `tex_progress_outline_bitmap` | 12 |
| `divisions_Lieber_einzel_elemente_bauenShape` | `fx_divisions_Lieber_einzel_elemente_bauen` | 7 | `tex_divisions_Lieber_einzel_elemente_bauen_bitmap` | 3 |
| `outline_midShape` | `fx_outline_mid` | 4 | `tex_outline_mid_bitmap` | 2 |
| `outline_leftShape` | `fx_outline_left` | 9 | `tex_outline_left_bitmap` | 10 |
| `outline_rightShape` | `fx_outline_left` | 9 | `tex_outline_left_bitmap` | 10 |

This replaces the earlier caveat in this document that the exact named effect/bitmap TOC index was still unresolved. The complete mapping, including TOC hashes, data indices and extracted shader hashes, is in `docs/mgu22-resource-index-mapping.md`.


## Scene sampler strings — protobuf boundary verification

The texture input names stored in the scene are exact protobuf field-9 strings, not `tex0` plus a numeric suffix. Tag `0x4A` is followed by a one-byte length and the string bytes. In the common byte pattern `4a 04 74 65 78 30 32 ...`, the name is the four-byte string `tex0`; `0x32` is the next field's protobuf tag (field 6, wire type 2).

All 14 texture bindings in this round-slider PBX decode to sampler name `tex0`, consistent with the effect shader interfaces. The apparent `tex02` mismatch is closed.
