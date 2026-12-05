# ID8 climate round: named scene bindings and exact resource joins

Decoded from the supplied id8_climate_slider_round/scene.pbx. The object/material/effect/texture names are direct scene-graph relationships. The numeric effect and bitmap TOC indices below are joined separately from the exact .ids → main-TOC hash maps documented in [the exact resource TOC map](../resources/oem-climate-effect-toc-map.md).

## Complete scene bindings

| Scene object | Material | Effect | Effect main TOC | Texture | Bitmap main TOC |
|---|---|---|---:|---|---:|
| backgroundShape | mat_background | fx_background | 11 | tex_background_bitmap | 1 |
| reflectionShape | mat_reflectionSG | fx_reflection | 13 | tex_reflection_bitmap | 13 |
| reflection_frameShape | mat_reflection_frame | fx_reflection_frame | 2 | tex_reflection_frame_bitmap | 4 |
| reflection_midShape | mat_reflection_mid3SG | fx_reflection_mid | 0 | tex_reflection_mid_bitmap | 0 |
| progress_backgroundShape | mat_progress_backgroundSG | fx_progress_background | 8 | tex_progress_background_bitmap | 7 |
| outline_roundShape | mat_outline_roundSG | fx_outline_round | 3 | tex_outline_round_bitmap | 8 |
| glow_reflectionglowShape | mat_glowSG | fx_glow | 5 | tex_glow_bitmap | 6 |
| progress_outerglowShape | mat_progress_outerglowSG | fx_progress_outerglow | 6 | tex_progress_outerglow_bitmap | 11 |
| progress_innerglowShape | mat_progress_innerglowSG | fx_progress_innerglow | 10 | tex_progress_innerglow_bitmap | 9 |
| progressShape | WI_HwShader1SG | fx_progress | 12 | tex_progress_bitmap | 5 |
| progress_outlineShape | fx_progress_outlineSG | fx_progress_outline | 1 | tex_progress_outline_bitmap | 12 |
| divisions_Lieber_einzel_elemente_bauenShape | mat_divisions_Lieber_einzel_elemente_bauen | fx_divisions_Lieber_einzel_elemente_bauen | 7 | tex_divisions_Lieber_einzel_elemente_bauen_bitmap | 3 |
| outline_midShape | mat_outline_mid | fx_outline_mid | 4 | tex_outline_mid_bitmap | 2 |
| outline_leftShape | mat_outline_left | fx_outline_left | 9 | tex_outline_left_bitmap | 10 |
| outline_rightShape | mat_outline_left | fx_outline_left | 9 | tex_outline_left_bitmap | 10 |

## Confirmed division effect

The serialized effect resource containing uniforms u_progress, u_segments, u_Scale, function subdivs() and alpha subtraction u_Opacity - div is the tick-mark shader. Its **main effect TOC index is 7** (not 8). Its extracted shader payload is data_resource_index 8. The bitmap used by this effect is tex_divisions_Lieber_einzel_elemente_bauen_bitmap at main bitmap TOC 3; its payload is a 4×64 single-channel mask (256 raw bytes).

## Index namespace correction

An earlier candidate table incorrectly labelled data_resource_index as the main effect TOC index. The earlier shader-pair extraction was valid, but the numeric labels were payload-order indices. The corrected mapping is:
- fx_background: main effect TOC 11; shader payload index 5.
- fx_divisions_Lieber_einzel_elemente_bauen: main effect TOC 7; shader payload index 8.
- All 14 effect and 14 bitmap names now have exact main-TOC joins. See [the full mapping and source hashes](../resources/oem-climate-effect-toc-map.md).

## Remaining binary and runtime work

Exact semantic effect/bitmap identity is now closed for this build. Still unresolved:
- mesh attribute-ID → packed mesh payload identity and exact exported-array-to-attribute mapping;
- exact object transforms after parent hierarchy evaluation, draw order, blend/depth state and live uniform values as used by the target runtime;
- pixel parity against an OEM capture.

Do not infer these remaining values from resource names, TOC order or the existence of decoded bitmap payloads.
