# ID8 horizontal climate bar — exact effect and GLSL mapping

Source: original `id8_climatecontrol/effects.res`, `effects.res.ids`, `scene.pbx`.

## Exact effect identity chain

The effect semantic IDs join to the main TOC hashes exactly. Each effect metadata record contains a second, embedded shader-resource hash. That inner hash joins to the independent shader payload index. The index position is called `data_resource_index`; it is not the main `toc_index`.

| Main TOC | Effect name | Data-resource index | Semantic shader files |
|---:|---|---:|---|
| 0 | `fx_heat_gradient_touch` | 1 | `fx_heat_gradient_touch.vert/.frag` |
| 1 | `fx_heat_gradient` | 4 | `fx_heat_gradient.vert/.frag` |
| 2 | `fx_cold_gradient3` | 0 | `fx_cold_gradient3.vert/.frag` |
| 3 | `fx_cold_gradient` | 3 | `fx_cold_gradient.vert/.frag` |
| 4 | `WI_HwShader8` | 2 | `WI_HwShader8.vert/.frag` |

The previous numeric shader filenames `effect_00` … `effect_04` denoted payload order. The exact payload-to-effect association is:
- `effect_00` → `fx_cold_gradient3` (main TOC 2)
- `effect_01` → `fx_heat_gradient_touch` (main TOC 0)
- `effect_02` → `WI_HwShader8` (main TOC 4)
- `effect_03` → `fx_cold_gradient` (main TOC 3)
- `effect_04` → `fx_heat_gradient` (main TOC 1)

The source package contains a semantic copy of all five vertex/fragment pairs under `climate_bar/shaders/semantic/`.

## Shader roles from source

- `WI_HwShader8`: the central horizontal bar. Its fragment shader samples the G/B channels of `WI_Texture2d7_bitmap`, blends cold/hot colours, applies the slanted end masks, and cuts the center gap.
- `fx_cold_gradient` and `fx_heat_gradient`: separate two-texture gradient layers. Both use `tex0` and `tex1`; their vertex transforms differ, including opposite X expansion and different UV rotation angles.
- `fx_cold_gradient3` and `fx_heat_gradient_touch`: touch overlays using `tex3`. Their fragment shader source is byte-identical; their vertex shader variants differ.

## Sampler join

The material scene's sampler values are parsed as protobuf field 9 strings. The byte `0x32` after the string is field 6's next tag, not a trailing `2`. Exact sampler strings across the two widgets match the shader declarations:
- horizontal bar: `tex0`, `tex1`, `tex3`
- round slider: `tex0`

No `tex02`/uniform mismatch exists.

## Boundaries

The hash chain proves which extracted GLSL pair belongs to each named effect. It does not imply the complete rendered output has been validated against a live OEM capture; remaining work is in the PBW runtime graph, curve interpolation and end-to-end rendering validation.
