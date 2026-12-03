# ID8 horizontal climate bar — decoded runtime math

This note records direct material bindings and the arithmetic nodes recovered from the original `id8_climatecontrol/widget.pbw`.

## Common geometry scalar

`addDoubleLinear1.output` is node type 6 with inputs `SizeX` and `animCurveTU1(SizeZ)`:

```text
A = SizeX + animCurveTU1(SizeZ)
```

`multiplyDivide16.outputX` is node type 8 with inputs `Composition` and `A`:

```text
G = Composition * A
```

Direct material bindings:

- `baseShape.u_SizeX` ← `G`
- `baseShape.u_angle` ← `G`

## Central gap: intermediate operations now decoded

The two material connections previously described as unresolved inline arithmetic nodes are both node type 9 with two scalar operands. The serialized operands establish multiplication:

```text
baseShape.u_gapOffset = 4 * G
baseShape.u_alphaframe = CenterGap_inPixel(CenterGap) * G
```

This corrects two earlier inaccuracies:
- `u_gapOffset` is not directly equal to `G`; it is four times `G`.
- `u_alphaframe` is not directly equal to `CenterGap_inPixel`; it is the remapped gap multiplied by `G`.

The curve `CenterGap_inPixel` has 11 keyframes and Bezier tangent records in the original PBW. Its input is `CenterGap`.

## Other base-shape uniforms

Verified direct connections and scene defaults:

- `u_gab_0` ← `CenterGap`
- `u_SizeZ` ← `SizeZ`
- `u_opacity` ← `Opacity`
- `u_Color1` / `u_Color2` ← cold/hot theme colour parameters
- `u_t_cut2` ← `animCurveTU3(SizeZ)`
- `u_Hardness` has a scene default of approximately `0.995`; no dynamic connection is serialized for it.
- `u_HardnessX` is dynamically connected to a nested node-type-8 expression. Its graph contains `Composition`, `SizeX`, constants `300`, `1`, `0`, `animCurveTU2(SizeZ)`, and `addDoubleLinear1.output`. The nesting/opcode semantics have not yet been fully decoded, so no simplified formula is asserted.

## Shader-space consequence

The fragment shader computes both outer-edge masks from:

```glsl
uv.x + uv.y * u_angle
(1.0 - uv.x) + uv.y * u_angle
```

and normalizes the edge correction using `v_SizeX`:

```glsl
(0.5 - u_HardnessX) / clamp(v_SizeX, 0.005, 2880.0)
```

The central cut masks use `u_angle`, `u_t_cut2`, `u_gab_0`, `u_alphaframe`, and `u_gapOffset`. The central gap therefore depends on both the curve remap and the common composition/size scalar.

## Animation curve data

The curves are stored in repeated top-level field 19 records of `widget.pbw`. The normalized keyframes and the full Bezier tangent records are preserved in `climate_bar/runtime_curves.json` in the research archive. The keyframe export in the repository is a compact index, not a replacement for the original tangent data.

RAMSES publicly documents cubic animation channels with separate incoming and outgoing tangent arrays. That supports the likely interpolation family, but the proprietary PBW tangent-type-to-RAMSES mapping and time scaling remain unverified. Do not claim pixel-exact interpolation until validated against a known OEM output.

## 45-degree caveat

The shader supports slanted edges whose apparent angle depends on the runtime scalar and rendered aspect ratio. The binary proves that `u_angle` and `u_SizeX` share `G`; it does not prove a universal fixed 45-degree angle.
