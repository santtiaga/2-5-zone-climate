# MGU22 PBW curve tangent types — binary structure and remaining semantics

## Binary structure observed

The curve records are top-level PBW field 19. Each record contains a curve name, an input reference, and a repeated key list.

Each key contains a point record and two tangent records (incoming and outgoing). The tangent record has its own one-byte protobuf field-1 enum-like value:

- **Type 2:** field 1 is `2`; field 2 contains a 12-byte vector payload with two float32 components. In the extracted curves these components are `[delta_output, delta_input]`.
- **Type 1:** field 1 is `1`; there is no field-2 vector payload. It therefore carries no explicit two-component tangent vector in the decoded record.

This describes the bytes. It does not by itself reveal the private runtime interpolation operation associated with type 1 or type 2.

## Type-2 relative-handle interpretation

For the 14 type-2 curves in the round climate widget, adjacent keys share the same handle vector: the preceding key's outgoing vector matches the next key's incoming vector. Interpreting them as relative handle vectors gives:

```text
P0 = current point
C1 = P0 + current.out_handle
C2 = next.point - next.in_handle
P3 = next point
```

All **74 of 74** input-axis cubic segments are non-decreasing under this interpretation. An analytic minimum check of the quadratic derivative finds no negative derivative. Every segment has a zero input-axis derivative at t=0.5, but does not reverse direction. This creates a flat tangent at the midpoint and makes simple Newton inversion less attractive; bisection remains stable.

Treating the serialized handle components as absolute control-point coordinates instead produces a backwards input axis in **50 of 74** segments. This is strong structural support for the relative-vector interpretation.

## Type-1 cross-widget evidence

The same horizontal climate-bar PBW contains two type-1 curves:

| Curve | Input | Key points `[output, input]` |
|---|---|---|
| `heat_static_gradient_translateX` | `Pulse` | `[1, 0]` → `[-1, 1]` |
| `heat_static_gradient_translateX1` | `Pulse` | `[0, 0]` → `[2, 1]` |

Both are attached to the static cold/heat gradient UV/translation paths. A smooth response to Pulse makes piecewise-linear interpolation a plausible candidate for these type-1 curves. However, the available PBW does not prove that type 1 means linear rather than another default/automatic tangent mode.

## Consequences for the round widget

The round climate widget has two type-1 curves:
- `divisions_Lieber_einzel_elemente_bauen_u_Scale` — 11 points, SizeX input 10–320.
- `move_Z` — 2 points, SizeX input 0–320.

Do not silently treat either as linear. A candidate linear evaluator can be used for offline comparison, but production/UI code continues to mark the interpolation as unverified until there is either a schema definition or an OEM runtime output to compare.

## Next evidence needed

1. Recover the private PBW tangent-type enum definition or an official decoder.
2. Capture known intermediate values from a running OEM widget while varying `SizeX` or `Pulse`.
3. Compare linear and alternative candidate evaluations for the type-1 curves against those values.
