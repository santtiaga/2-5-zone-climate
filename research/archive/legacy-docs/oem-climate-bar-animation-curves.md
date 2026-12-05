# OEM climate bar — decoded animation curves and shader parameter graph

Source: original `LT_Slider_ClimateBar.pbw`. All curve keyframes below were read from top-level field 19, not estimated from screenshots.

## Keyframe data

The serialized keyframe coordinate is stored as output value first and input time second. The JSON file `assets/oem_id8/climate_bar_animation_curves.json` normalizes this to `[input, output]`.

| Curve | Input | Keyframes | Output range |
|---|---|---:|---:|
| `animCurveTU1` | `SizeZ` | 12 | -5 to 919 |
| `animCurveTU2` | `SizeZ` | 12 | 2.09 to 2.5 |
| `animCurveTU3` | curve input parameter | 21 | -0.007 to 1.526 |
| `CenterGap_inPixel` | `CenterGap` | 11 | -2 to 1441 |

`animCurveTU1` is explicitly connected to `addDoubleLinear1`:
- input 1 = `SizeX`
- input 2 = `animCurveTU1.output`

`addDoubleLinear1.output` and `Composition` feed `multiplyDivide16`. Its output X is bound to both `baseShape.u_SizeX` and `baseShape.u_angle`. This is the source of the aspect-aware edge slope. The node is serialized as a multiply/divide node with those two inputs; its operation enum/default is not explicitly present in the decoded message, so the exact arithmetic operation is not asserted here.

## Other base-shader connections

- `baseShape.u_Color1` = `Content_Climate_Cold2_V4`
- `baseShape.u_Color2` = `Content_Climate_Hot2_V4`
- `baseShape.u_gab_0` = `CenterGap`
- `baseShape.u_SizeZ` = `SizeZ`
- `baseShape.u_SizeX` = `multiplyDivide16.outputX`
- `baseShape.u_gapOffset` = an inline arithmetic node combining constant 4 and `multiplyDivide16.outputX`
- `baseShape.u_alphaframe` = `CenterGap_inPixel.output` multiplied by `multiplyDivide16.outputX`
- `baseShape.u_HardnessX` = a nested node graph using `Composition` and `WI_NumberCompare3`; its full arithmetic expression still needs decoding
- `baseShape.u_angle` = `multiplyDivide16.outputX`
- `baseShape.u_t_cut2` = `animCurveTU3.output`

## Important distinction

The curve keyframes and connection endpoints are source-decoded. The keyframes also carry incoming/outgoing tangent records. Their serialized tangent type is `2`; each record contains a two-component vector (delta output, delta input). These are now identified in the binary, but the full tangent arrays have not yet been added to the normalized JSON or used by a browser evaluator. Likewise, `multiplyDivide16`'s operation enum and the nested `u_HardnessX` graph must be decoded before using these connections as a fully numerical runtime formula. No guessed values are included.
