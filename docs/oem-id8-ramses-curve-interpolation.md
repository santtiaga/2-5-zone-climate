# RAMSES / BMW PBW curve interpolation — evidence and limits

## Public RAMSES implementation

The public BMW Car IT RAMSES Logic API defines animation channels with an interpolation mode. Its cubic mode accepts separate incoming and outgoing tangent arrays. This shows that the engine supports cubic channels, but the public API does not publish the private BMW PBW curve schema.

References:
- https://ramses-sdk.readthedocs.io/en/stable/examples/logic/08a_static_animation.html
- https://ramses-sdk.readthedocs.io/en/stable/classes/logic.html
- https://github.com/bmwcarit/ramses-composer/blob/7861761de439d0f7a02769a17cdfe2d3aa676668/components/libRamsesBase/src/ramses_base/EnumerationTranslations.cpp

## What the MGU22 PBW directly contains

The round climate asset `id8_climate_slider_round/widget.pbw` contains 16 curve records:
- 14 type-2 curves with explicit two-dimensional incoming/outgoing handle vectors (88 keys, 74 segments).
- 2 type-1 curves with points but no type-2 handle vectors.

Crucially, the second key coordinate is an **input-domain value**, not elapsed time. Fifteen curves read `SizeX`; `glow_rotateX` reads `revolvedSurface1_rotateX1`. The curve records are therefore SizeX-response mappings and a one-step derived mapping, not an animation timeline.

## Handle-coordinate convention: structural validation

The interpretation that type-2 handles are relative vectors is strongly supported by checking every segment's input-axis coordinate.

Using:

```text
C1 = P0 + P0.out_handle
C2 = P1 - P1.in_handle
```

the cubic input-coordinate function is non-decreasing for all 74 segments.

If the same handle components are treated as absolute control-point coordinates, 50 of 74 segments reverse their input axis. Such a curve would not be safely invertible by the input-to-parameter solve required by the evaluator.

This supports a candidate cubic-Bezier evaluator with an explicit input-axis solve. It does **not** prove that BMW's runtime uses this exact evaluator implementation or establish the parent widget's unit conversion for SizeX.

## Type-1 curves remain separate

The following curves have type-1 records and no in/out handle vectors:
- `divisions_Lieber_einzel_elemente_bauen_u_Scale`
- `move_Z`

Do not infer that type 1 means linear interpolation only from absence of type-2 handles. Their point records are preserved separately until the operation is cross-checked against the PBW schema or a known OEM output.

## Practical implementation boundary

- Preserve all source float32 point and handle values.
- Use relative-handle cubic model only for type-2 curves.
- Solve the input axis before evaluating output value; do not linearly interpolate output on the input domain.
- Do not interpret SizeX input values 0–320 as milliseconds or frame counts.
- Validate parent SizeX units, outputs and final transforms against a live OEM capture before claiming pixel-exact reproduction.
