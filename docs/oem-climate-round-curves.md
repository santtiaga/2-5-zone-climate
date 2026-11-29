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

The output references `Opacity_Size`, `OPA_VIS`, `ReflectionOpa`, `WI_booleanOp3` and `WI_booleanOp4` occur in the PBW graph, but their owning node definitions are not present among the 16 SizeX curve nodes. They must not be replaced with guessed formulas.

The shader resource containing `u_segments`, `subdivs()` and `u_Opacity - div` is confirmed as the tick-mark shader. Exact object-to-effect and object-to-bitmap assignment still needs the RAMSES material reference chain to be fully resolved.

## Example

```js
const { evaluateSizeXCurve } = require('./oem_climate_round_curves');
const scale = evaluateSizeXCurve('progress_u_Scale', 200);
```
