# BMW ID8 climate round: source-derived curves

Source: original `id8_climate_slider_round/widget.pbw`. Curve records are repeated top-level field 19 entries. Values below are extracted from source bytes, not estimated from screenshots.

## Complete curve inventory

The round asset contains **16 curve records**:
- **14 type-2 curves** with per-key incoming/outgoing two-component handles: 88 keyframes and 74 segments.
- **2 type-1 point-only curves** with no type-2 handle vectors. Their interpolation mode is not independently established.

| Curve | Keys | Input-time range | Output range | Tangent record |
|---|---:|---:|---:|---|
| `move_X` | 2 | 0–320 | 0–2.79253 | Type 2 |
| `outline_round_u_Scale` | 8 | 0–320 | 0–1 | Type 2 |
| `revolvedSurface1_rotateX3` | 11 | 0–320 | 0–0.0174533 | Type 2 |
| `pPlane1_scaleZ` | 3 | 0–320 | 1 | Type 2 |
| `pPlane1_scaleX` | 9 | 0–320 | 0–1 | Type 2 |
| `pPlane1_translateZ` | 7 | 0–320 | 0 to −71 | Type 2 |
| `revolvedSurface1_rotateX4` | 8 | 0–320 | 0–0.0174533 | Type 2 |
| `glow_rotateX2` | 6 | 0–320 | 0–0.0174533 | Type 2 |
| `progress_u_Scale` | 9 | 0–320 | 0–1 | Type 2 |
| `progress_outline_u_Scale` | 8 | 0–320 | 0–1 | Type 2 |
| `progress_innerglow_u_Scale` | 7 | 0–320 | 0–1 | Type 2 |
| `progress_outerglow_u_Scale` | 6 | 0–320 | 0–1 | Type 2 |
| `divisions_Lieber_einzel_elemente_bauen_u_Scale` | 11 | 10–320 | 0.05–1 | Type 1 |
| `revolvedSurface1_rotateX1` | 2 | 0–320 | 0–0.0174533 | Type 2 |
| `glow_rotateX` | 2 | 0–1 | 0–0.0174533 | Type 2 |
| `move_Z` | 2 | 0–320 | 0–2.25147 | Type 1 |

Graph time is not asserted to be milliseconds. Most curves end at graph time 320, while `glow_rotateX` uses 0–1.

## Type-2 handle interpretation — strengthened by structural validation

Each type-2 key stores:
- `point = [output_value, graph_time]`
- `in_handle = [delta_output, delta_graph_time]`
- `out_handle = [delta_output, delta_graph_time]`

Across adjacent key records, the previous key's outgoing handle vector matches the next key's incoming handle vector. Interpreting them as relative vectors gives cubic control points:

```text
P0 = current key point
P1 = P0 + current.out_handle
P2 = next.point - next.in_handle
P3 = next key point
```

The graph-time coordinate is non-decreasing for **all 74 segments** under this interpretation. Treating the same serialized vectors as absolute control-point coordinates makes **50 of 74** segment time axes reverse direction. This strongly supports the relative-handle interpretation needed for a time-invertible cubic evaluator.

It remains a source-structure conclusion, not an on-device pixel-validation result. The public RAMSES animation API supports cubic channels with separate in/out tangents, but does not publish the private BMW PBW schema.

## Implemented/extracted subset

The existing browser research lab originally evaluated only:
- `progress_u_Scale`
- `outline_round_u_Scale`

The additional 12 type-2 curves are decoded in the current research working set. The tick divisions and `move_Z` curves are retained as point-only records and are not passed through the type-2 cubic evaluator.

## Remaining work

1. Confirm the type-1 interpolation mode and point interpretation for tick divisions and `move_Z`.
2. Wire all 14 type-2 curves to the appropriate round scene objects and parent parameters.
3. Recover the exact graph-time playback schedule and relation to input `SizeX` / interaction state.
4. Compare evaluated intermediate values and final frames against an OEM runtime capture before calling the recreation pixel-exact.
