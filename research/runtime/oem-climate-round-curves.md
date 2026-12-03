# BMW ID8 climate round: source-derived curves

This branch adds a first executable part of the original BMW widget's SizeX animation logic.

## Source and extraction

The curves were decoded from the supplied MGU22 asset:
`id8_climate_slider_round/widget.pbw`.

Each key contains a value/time pair and relative incoming/outgoing Bezier handles. The graph's time domain runs to 320; it is not asserted to be milliseconds. A linear interpolation or CSS scale transform does not reproduce these curves.

## Implemented

- `progress_u_Scale`
- `outline_round_u_Scale`
- Tick-mark `divisions..._u_Scale` points were extracted, but its point records use a different tangent encoding; it is deliberately not exposed through the Bezier evaluator until that encoding is decoded.

The evaluator solves the cubic Bezier time coordinate with bisection and then evaluates the value coordinate. This preserves the easing encoded in the source handles.

## Extracted but not yet wired to UI

The research archive also contains all 16 decoded curve nodes, including inner/outer glow scale, progress outline, revolved-surface rotations, plane scale/translation and glow rotations, plus the original PBW/PBX/resource files and 14 effect-resource shader extracts.

## Explicit unresolved items

The dynamic outputs `Opacity_Size`, `OPA_VIS`, `ReflectionOpa`, `WI_booleanOp3` and `WI_booleanOp4` are separate logic nodes in top-level field 5 of `widget.pbw`, not members of the 16 SizeX animation curves. Their recovered connections and confidence limits are documented in [oem-climate-runtime-graph.md](oem-climate-runtime-graph.md).

The scene's semantic object/material/effect/texture names are decoded. The division shader is conclusively identified as TOC 8 by its `u_segments` and `subdivs()` signature. Remaining effect TOC ambiguities are documented separately; no alphabetical `.ids` ordering is used as a substitute for a binary cross-reference.

## Example

```js
const { evaluateSizeXCurve } = require('./oem_climate_round_curves');
const scale = evaluateSizeXCurve('progress_u_Scale', 200);
```


## Evaluator hardening and regression coverage

The shared evaluateCurve() helper now rejects non-finite graph times, malformed point/handle records, and non-increasing keyframe time coordinates instead of silently returning a misleading endpoint or NaN. The regression test samples both recovered SizeX curves at every integer graph-time value from 0 through 320 and checks finite, non-decreasing output, in addition to keyframe values, endpoint clamping and invalid-input behavior.

This hardens the source-derived animation data path; it does not add missing ring mesh or bitmap information. The browser preview still carries a local copy of the two curves and the SVG ring's scale-to-radius mapping remains provisional.
