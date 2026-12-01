# RAMSES / BMW PBW animation interpolation — evidence and limits

## Public RAMSES implementation

The public BMW Car IT RAMSES Logic API defines animation channels with an interpolation mode. Its cubic mode accepts separate incoming and outgoing tangent arrays. The official static-animation example constructs a cubic channel with timestamps, keyframe values, tangents-in, tangents-out and `EInterpolationType::Cubic`.

References:
- https://ramses-sdk.readthedocs.io/en/stable/examples/logic/08a_static_animation.html
- https://ramses-sdk.readthedocs.io/en/stable/classes/logic.html
- https://github.com/bmwcarit/ramses-composer/blob/7861761de439d0f7a02769a17cdfe2d3aa676668/components/libRamsesBase/src/ramses_base/EnumerationTranslations.cpp

## What the MGU22 PBW directly contains

The round climate asset `id8_climate_slider_round/widget.pbw` contains 16 curve records:
- 14 type-2 curves with explicit two-dimensional incoming/outgoing handle vectors (88 keys, 74 segments).
- 2 type-1 curves with points but no type-2 handle vectors.

Each point is serialized as output value plus graph time. Type-2 handles are two-component values and adjacent key records share the same segment handle vectors.

## Handle-coordinate convention: strong structural result

The interpretation that type-2 handles are relative vectors is strongly supported by checking every segment's time coordinate.

Using:

```text
C1 = P0 + P0.out_handle
C2 = P1 - P1.in_handle
```

the cubic graph-time coordinate is non-decreasing for all 74 segments.

If the same handle components are treated as absolute control-point coordinates, 50 of the 74 segments reverse their graph-time coordinate. Such a curve would not be safely invertible by the time-to-parameter search required by the evaluator.

This supports a candidate cubic-Bezier evaluator with an explicit time-axis solve. It does **not** prove that BMW's runtime uses this exact evaluator implementation or that its frame scheduling is captured by graph time alone.

## Type-1 curves remain separate

The following curves have type-1 records and no in/out handle vectors:
- `divisions_Lieber_einzel_elemente_bauen_u_Scale`
- `move_Z`

Do not infer that type 1 means linear interpolation only from the absence of type-2 handles. Preserve the points separately until the operation is cross-checked against the PBW schema or a known OEM runtime output.

## Practical implementation boundary

- Preserve source float32 point and handle values.
- Use the relative-handle cubic model only for type-2 curves.
- Solve graph time before evaluating output value; do not linearly interpolate the output axis.
- Do not interpret graph-time values as milliseconds without external evidence.
- Validate the parent parameter-to-graph-time schedule and final output against a live OEM frame capture before claiming pixel-exact reproduction.
