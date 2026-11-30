# ID8 horizontal climate bar — decoded runtime math

This note records the logic-node graph and animation-curve data recovered from the original `id8_climatecontrol/widget.pbw`, plus the original shader bindings.

## Proven node chain

`addDoubleLinear1.output` is node type **6** (`addDoubleLinear`) with inputs `SizeX` and `animCurveTU1`:

```text
addDoubleLinear1.output = SizeX + animCurveTU1(SizeZ)
```

`multiplyDivide16.outputX` is node type **8** (`multDoubleLinear`) with inputs `Composition` and `addDoubleLinear1.output`:

```text
multiplyDivide16.outputX = Composition * (SizeX + animCurveTU1(SizeZ))
```

The `baseShape` material binds `u_SizeX`, `u_angle`, and `u_gapOffset` to this same output. Thus the bar's width/angle/gap geometry inputs share one composition- and aspect-dependent scalar.

## Recovered animation curves

The three curves are stored in repeated top-level field 19 records of `widget.pbw`; they are not in the field-5 logic-node list. All three use `SizeZ` as input. The serialized key coordinate pair is `[output value, input time]`; the exported research JSON normalizes it to `[input time, output value]` and preserves the Bezier tangent coordinates.

- `animCurveTU1`: 12 keys, from `SizeZ=1 → -5`, `6 → 0`, `100 → 86`, then near-linear growth to `960 → 919`. This is the correction added to `SizeX`.
- `animCurveTU2`: 12 keys, from `6 → 2.5` and settling near `2.09` by `SizeZ=900–960`.
- `animCurveTU3`: 21 keys, from `1 → -0.007`, `6 → 0`, rising to `960 → 1.526`.

The complete keyframes and handles are in `climate_bar/runtime_curves.json` in the research archive. Do not substitute straight-line interpolation: the original Bezier tangent coordinates are part of the asset.

## Shader-space consequence

The fragment shader computes both outer-edge masks from:

```glsl
(uv.x) + (uv.y * u_angle)
(1.0 - uv.x) + (uv.y * u_angle)
```

It also normalizes the edge correction by `v_SizeX`:

```glsl
(0.5 - u_HardnessX) / clamp(v_SizeX, 0.005, 2880.0)
```

The central cut masks use `u_angle` and normalize `u_t_cut2 * u_gab_0` by `v_SizeX / 300.0`. Fixed CSS skew values will therefore not reproduce the OEM geometry across different parent widths.

## Other verified bindings

- `u_gab_0` ← `CenterGap`
- `u_alphaframe` ← `CenterGap_inPixel`
- `u_SizeZ` ← `SizeZ`
- `u_opacity` ← `Opacity`
- `u_Color1` / `u_Color2` ← cold/hot theme colour parameters

The exact engine tangent-evaluation semantics and the remaining parameter connections (notably `CenterGap_inPixel`, `u_Hardness`, `u_HardnessX`, and `u_t_cut2`) still need independent decoding before claiming pixel-exact output.

## 45-degree caveat

The shader supports a 45-degree-looking edge when the runtime scalar and rendered width/height ratio align accordingly. The binary proves the shared scalar and its formula, but it does **not** prove that every rendered instance is exactly 45 degrees. Treat 45 degrees as a conditional geometric result, not a hardcoded OEM constant.
