# BMW MGU22 ID8 climate round — curve inputs and scene bindings

Source: original `id8_climate_slider_round/widget.pbw`, top-level field 19 (curve definitions) and field 7 (scene-object/material bindings).

## Important correction: these are SizeX response curves, not time animations

The curve record explicitly names its input source. Fifteen of the sixteen records use `SizeX`; `glow_rotateX` uses the output of `revolvedSurface1_rotateX1`.

Therefore the second component of the serialized point `[output_value, input_coordinate]` is an input-domain coordinate, not elapsed time. The 0–320 range is the source widget's `SizeX` input domain in the asset's own units. It is not a duration in milliseconds or frames.

The correct functional interpretation is:

```text
curve_output = f(SizeX)
```

for 15 curves, and:

```text
glow_rotateX = f(revolvedSurface1_rotateX1)
```

for the chained curve. The same cubic evaluator is valid mathematically, but its argument must be called `inputValue`, not `graphTime` or `time`.

## Direct shader-uniform bindings

These are explicit field-7 scene bindings. The curve output is assigned to the named material uniform:

| Scene object | Uniform | Curve source | Curve input |
|---|---|---|---|
| `progress_backgroundShape` | `u_Scale` | `revolvedSurface1_rotateX4` | `SizeX` |
| `progress_innerglowShape` | `u_Scale` | `progress_innerglow_u_Scale` | `SizeX` |
| `progress_outerglowShape` | `u_Scale` | `progress_outerglow_u_Scale` | `SizeX` |
| `progressShape` | `u_Scale` | `progress_u_Scale` | `SizeX` |
| `progress_outlineShape` | `u_Scale` | `progress_outline_u_Scale` | `SizeX` |
| `divisions_Lieber_einzel_elemente_bauenShape` | `u_Scale` | `divisions_Lieber_einzel_elemente_bauen_u_Scale` | `SizeX` |
| `outline_roundShape` | `u_Scale` | `outline_round_u_Scale` | `SizeX` |
| `outline_leftShape` | `u_Scale` | `revolvedSurface1_rotateX3.output` | `SizeX` |
| `outline_rightShape` | `u_Scale` | `revolvedSurface1_rotateX3.output` | `SizeX` |

The left/right outline shapes share the same source curve output.

## Scene transform/group bindings

Field 7 also contains transform/group connections separate from material uniforms:

| Scene group/object | Connected curve/node | Multiplier | Interpretation |
|---|---|---:|---|
| `Climate_Round_trs` | `move_X` | 57.29578 | Root transform channel; radians converted to degrees |
| `Climate_Round_trs` | `move_Z` | 57.29578 | Root transform channel; radians converted to degrees |
| `background` | `glow_rotateX2` | 57.29578 | Background transform channel; radians converted to degrees |
| `OutlineMid` | `pPlane1_scaleX` | none | Group scale X input |
| `OutlineMid` | `pPlane1_scaleZ` | none | Group scale Z input |
| `OutlineMid` | `pPlane1_translateZ` | none | Group translation Z input |
| `OutlineMid/outline_left` | `revolvedSurface1_rotateX3.output` | direct field-4 binding | Left outline input |
| `OutlineMid/outline_right` | `revolvedSurface1_rotateX3.output` | direct field-4 binding | Right outline input |
| `glow_reflectionglow` | `unitConversion1.output` | see below | Glow group transform |
| `Reflection` | `unitConversion1.output` | see below | Reflection group transform |

The logic node is directly decoded as:

```text
unitConversion1.output = glow_rotateX * 57.295780181884766
```

The `glow_rotateX` curve takes `revolvedSurface1_rotateX1` as its input:

```text
revolvedSurface1_rotateX1 = f(SizeX)
glow_rotateX = g(revolvedSurface1_rotateX1)
unitConversion1 = glow_rotateX * (180 / pi)
```

The multiplier is the float32 representation of approximately `180/pi`. The `move_*` outputs and `glow_rotateX2` use the same conversion constant in their scene transform connections.

## Remaining source-boundary questions

- Exact runtime units/scaling of the parent `SizeX` value remain unknown.
- The `move_X` and `move_Z` connection labels plus radians-to-degrees conversion strongly indicate rotation channels, but the PBX's transform property schema has not been fully decoded; keep that axis interpretation qualified.
- The type-1 curves `move_Z` and `divisions_Lieber_einzel_elemente_bauen_u_Scale` still lack a confirmed interpolation mode.
- None of the mappings above is a substitute for a live OEM capture of resulting object transforms.
