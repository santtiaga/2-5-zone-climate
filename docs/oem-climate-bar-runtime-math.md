# ID8 horizontal climate bar — decoded runtime math

This note separates direct material bindings from intermediate arithmetic nodes. That distinction matters: the horizontal bar does not feed every geometry uniform directly from the same scalar.

## Proven geometry scalar

`addDoubleLinear1` is node type 6 with inputs `SizeX` and `animCurveTU1`:

```text
addDoubleLinear1.output = SizeX + animCurveTU1(SizeZ)
```

`multiplyDivide16` is node type 8 with inputs `Composition` and `addDoubleLinear1.output`:

```text
G = multiplyDivide16.outputX
  = Composition * (SizeX + animCurveTU1(SizeZ))
```

Direct material bindings:

- `baseShape.u_SizeX` ← `G`
- `baseShape.u_angle` ← `G`

Important correction: `u_gapOffset` is **not** directly bound to `G`. It is fed by an inline arithmetic node whose inputs include the constant `4` and `G`. The available decoded connection record establishes those operands, but not a verified operator/output expression; do not silently replace it with `G` or assume `G+4` until the inline node opcode is decoded.

Likewise, `u_alphaframe` is **not** a direct binding of `CenterGap_inPixel`. It is fed by an inline arithmetic node combining the `CenterGap_inPixel` result with `G`. The exact operator and operand order still require binary-level confirmation.

## Recovered animation curves

The curve records are repeated top-level field 19 entries in `widget.pbw`. Their serialized coordinate pair is `[output value, input time]`; the keyframe export normalizes it to `[input time, output value]`.

- `animCurveTU1`: 12 keys; input `SizeZ`; output starts at -5 for SizeZ=1, reaches 0 at 6, and 919 at 960.
- `animCurveTU2`: 12 keys; input `SizeZ`; output starts at 2.5 at 6 and settles near 2.09 by 900–960. No consumer binding is confirmed yet.
- `animCurveTU3`: 21 keys; input `SizeZ`; output starts at -0.007 at 1, reaches 0 at 6, and 1.526 at 960. It is bound to `baseShape.u_t_cut2`.
- `CenterGap_inPixel`: 11 keys; input `CenterGap`; nonlinear remap from -2 at 0 to 1441 at 2880.

The complete keyframe coordinates are in `assets/oem_id8/climate_bar_animation_curves.json`. The separate research archive contains the full Bezier tangent records; the checked-in keyframe JSON does **not** include tangent vectors. Do not claim pixel-accurate intermediate curve values until the original tangent interpolation semantics are implemented.

## Shader-space consequence

The original fragment shader computes both outer-edge masks from:

```glsl
(uv.x) + (uv.y * u_angle)
(1.0 - uv.x) + (uv.y * u_angle)
```

The edge correction is normalized by `v_SizeX`:

```glsl
(0.5 - u_HardnessX) / clamp(v_SizeX, 0.005, 2880.0)
```

The central cut masks use `u_angle`, `u_t_cut2`, `u_gab_0`, `u_alphaframe`, and `u_gapOffset`. The shader therefore depends on the full upstream parameter graph, not just the visible temperature progress.

## Other direct bindings

- `u_gab_0` ← `CenterGap`
- `u_SizeZ` ← `SizeZ`
- `u_opacity` ← `Opacity`
- `u_Color1` / `u_Color2` ← cold/hot theme colour parameters

## Still unresolved

The remaining work is to decode the inline arithmetic nodes for `u_gapOffset` and `u_alphaframe`, then recover the source graph for `u_Hardness` and `u_HardnessX`. The exact Bezier evaluator semantics also remain to be verified. Until then, this is a source-faithful partial reconstruction, not a pixel-exact implementation.

## 45-degree caveat

The shader supports slanted edges whose apparent angle depends on the runtime scalar and rendered aspect ratio. The binary proves that `u_angle` and `u_SizeX` share `G`; it does not prove a universal fixed 45-degree angle.
