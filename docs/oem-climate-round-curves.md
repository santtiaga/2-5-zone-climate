# BMW ID8 climate round: source-derived SizeX response curves

Source: original `id8_climate_slider_round/widget.pbw`. The curve records are repeated top-level field 19 entries.

## Critical input-domain correction

These records are **not elapsed-time animations**. The PBW stores an explicit input reference for each curve:
- 15 curve records take the parent `SizeX` parameter.
- `glow_rotateX` takes the output of `revolvedSurface1_rotateX1`.

Each key is serialized as `[output_value, input_coordinate]`. The second coordinate is the curve's input domain, not time in milliseconds or frames. The 0–320 ranges are source `SizeX` input values in the asset's units.

Use the evaluator as:

```text
output = f(inputValue)
```

For the chained curve:

```text
revolvedSurface1_rotateX1 = f(SizeX)
glow_rotateX = g(revolvedSurface1_rotateX1)
```

The older phrase “graph time” in previous notes is incorrect and superseded by this document.

## Complete curve inventory

The round asset contains 16 curve records:
- 14 type-2 curves with incoming/outgoing two-component handles: 88 keyframes and 74 segments.
- 2 type-1 point-only curves without type-2 handle vectors: their interpolation mode is unresolved.

| Curve | Input source | Keys | Input-domain range | Output range | Record |
|---|---|---:|---:|---:|---|
| `move_X` | `SizeX` | 2 | 0–320 | 0–2.79252672 rad | Type 2 |
| `outline_round_u_Scale` | `SizeX` | 8 | 0–320 | 0–1 | Type 2 |
| `revolvedSurface1_rotateX3` | `SizeX` | 11 | 0–320 | 0–0.01745329 rad | Type 2 |
| `pPlane1_scaleZ` | `SizeX` | 3 | 0–320 | 1 | Type 2 |
| `pPlane1_scaleX` | `SizeX` | 9 | 0–320 | 0–1 | Type 2 |
| `pPlane1_translateZ` | `SizeX` | 7 | 0–320 | 0 to −71 | Type 2 |
| `revolvedSurface1_rotateX4` | `SizeX` | 8 | 0–320 | 0–0.01745329 rad | Type 2 |
| `glow_rotateX2` | `SizeX` | 6 | 0–320 | 0–0.01745329 rad | Type 2 |
| `progress_u_Scale` | `SizeX` | 9 | 0–320 | 0–1 | Type 2 |
| `progress_outline_u_Scale` | `SizeX` | 8 | 0–320 | 0–1 | Type 2 |
| `progress_innerglow_u_Scale` | `SizeX` | 7 | 0–320 | 0–1 | Type 2 |
| `progress_outerglow_u_Scale` | `SizeX` | 6 | 0–320 | 0–1 | Type 2 |
| `divisions_Lieber_einzel_elemente_bauen_u_Scale` | `SizeX` | 11 | 10–320 | 0.05–1 | Type 1 |
| `revolvedSurface1_rotateX1` | `SizeX` | 2 | 0–320 | 0–0.01745329 rad | Type 2 |
| `glow_rotateX` | `revolvedSurface1_rotateX1` | 2 | 0–1 | 0–0.01745329 rad | Type 2 |
| `move_Z` | `SizeX` | 2 | 0–320 | 0–2.25147462 rad | Type 1 |

## Type-2 handle interpretation

Each type-2 key stores:
- `point = [output_value, input_coordinate]`
- `in_handle = [delta_output, delta_input]`
- `out_handle = [delta_output, delta_input]`

Across adjacent key records, previous-key outgoing handle vector matches next-key incoming handle vector. Interpreting them as relative vectors gives:

```text
P0 = current key point
P1 = P0 + current.out_handle
P2 = next.point - next.in_handle
P3 = next key point
```

The input-coordinate cubic is non-decreasing for all 74 type-2 segments under this interpretation. Treating the same stored vectors as absolute control-point coordinates makes 50 of 74 segments reverse their input axis. This supports a candidate cubic evaluator that solves the input coordinate before evaluating output value.

It remains a source-structure conclusion, not an on-device pixel-validation result. The public RAMSES animation API supports cubic channels with separate in/out tangents, but does not publish the private BMW PBW schema.

## Curve-to-scene bindings

Exact scene-object and uniform assignments, plus transform connections, are listed in `docs/oem-climate-round-curve-bindings.md`.

Already confirmed material bindings include:
- `progressShape.u_Scale <- progress_u_Scale`
- `progress_outlineShape.u_Scale <- progress_outline_u_Scale`
- `progress_innerglowShape.u_Scale <- progress_innerglow_u_Scale`
- `progress_outerglowShape.u_Scale <- progress_outerglow_u_Scale`
- `outline_roundShape.u_Scale <- outline_round_u_Scale`
- `divisions...Shape.u_Scale <- divisions..._u_Scale`

The round widget also has parent transform channels and a radians-to-degrees conversion chain. They are source bindings, not a time scheduler.

## Remaining work

1. Confirm the type-1 interpolation mode and point interpretation for `move_Z` and the divisions scale.
2. Determine the runtime mapping/units for the parent `SizeX` input.
3. Validate resulting curve outputs and object transforms against an OEM runtime capture before calling the recreation pixel-exact.

## Evaluated source-curve samples

The following values are calculated from the source type-2 relative-handle curves with an input-axis Bezier solve. They are engineering reference values, not screenshot-derived estimates. Values are rounded to four decimals.

| SizeX | Progress | Round outline | Inner glow | Outer glow | OutlineMid scale X | OutlineMid translate Z |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 50 | 0.2200 | 0.2171 | 0.4105 | 0.3000 | 0.0850 | -6.192 |
| 100 | 0.4250 | 0.4175 | 0.5252 | 0.4526 | 0.2700 | -19.600 |
| 150 | 0.5980 | 0.5930 | 0.6400 | 0.5800 | 0.4400 | -32.907 |
| 200 | 0.7490 | 0.7450 | 0.7550 | 0.7060 | 0.6250 | -44.444 |
| 250 | 0.8730 | 0.8702 | 0.8604 | 0.8267 | 0.7859 | -56.635 |
| 300 | 0.9740 | 0.9720 | 0.9640 | 0.9520 | 0.9376 | -68.000 |
| 320 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | -71.000 |

The move_X type-2 curve is linear in its source coordinates: 0–2.79252672 radians over SizeX 0–320. Its PBX scene connection applies the float32 factor 57.29578018 (radians-to-degrees), yielding a 0–160 degree source output. The target transform property and final rendered interpretation still need an OEM runtime comparison.
