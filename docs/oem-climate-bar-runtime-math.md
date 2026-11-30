# ID8 horizontal climate bar — decoded runtime math

This note records the logic-node graph recovered directly from `id8_climatecontrol/widget.pbw` and the shader bindings in the same asset. It is intentionally limited to formulas proven by the serialized node types and connections.

## Proven node chain

`addDoubleLinear1.output` is node type **6** (`addDoubleLinear`) with two inputs:

- `SizeX`
- `animCurveTU1` (evaluated by the runtime animation-curve resource)

Therefore:

```text
addDoubleLinear1.output = SizeX + animCurveTU1
```

`multiplyDivide16.outputX` is node type **8** (`multDoubleLinear`) with two inputs:

- `Composition`
- `addDoubleLinear1.output`

Therefore:

```text
multiplyDivide16.outputX = Composition * (SizeX + animCurveTU1)
```

The `baseShape` material binds both `u_SizeX` and `u_angle` to `multiplyDivide16.outputX`. The same output is also connected to the base material's `u_gapOffset` binding. The horizontal bar therefore uses a single composition- and aspect-dependent scalar for its width/angle/gap geometry inputs; these are not independent hand-tuned constants.

## Shader-space consequence

The fragment shader computes both outer-edge masks from:

```glsl
(uv.x) + (uv.y * u_angle)
(1.0 - uv.x) + (uv.y * u_angle)
```

and normalizes the correction term using `v_SizeX`:

```glsl
(0.5 - u_HardnessX) / clamp(v_SizeX, 0.005, 2880.0)
```

The central cut masks also use `u_angle` and normalize `u_t_cut2 * u_gab_0` by `v_SizeX / 300.0`. This is why reproducing the shape with fixed CSS skew values will not match the OEM rendering across different parent widths.

## Bound parameters and remaining unknowns

Verified from `widget.pbw` / `scene.pbx`:

- `u_SizeX` ← `multiplyDivide16.outputX`
- `u_angle` ← `multiplyDivide16.outputX`
- `u_gapOffset` ← `multiplyDivide16.outputX`
- `u_gab_0` ← `CenterGap`
- `u_alphaframe` ← `CenterGap_inPixel`
- `u_SizeZ` ← `SizeZ`
- `u_opacity` ← `Opacity`
- `u_Color1` / `u_Color2` ← cold/hot theme colour parameters

The serialized asset exposes the `animCurveTU1` reference as an input to `addDoubleLinear1`, but the corresponding keyframe payload is not present as a standalone curve object in the extracted `widget.pbw` logic-node list. Consequently, its exact evaluated value versus `SizeZ` is not asserted here. Likewise, the binary's comparison-node operator enums and the exact implementation of `CenterGap_inPixel` are not yet independently established.

## Interpretation correction

The shader supports a 45-degree-looking edge when the runtime scalar and the rendered width/height ratio align accordingly. The binary graph proves the shared scalar and its formula, but without the runtime `SizeX`, `SizeZ`, `Composition`, and `animCurveTU1` evaluation it does **not** prove that every rendered instance is exactly 45 degrees. Treat 45 degrees as a conditional geometric result, not a hardcoded OEM constant.
