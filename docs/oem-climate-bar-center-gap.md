# ID8 climate bar — central gap pixel remap

The horizontal climate asset contains a field-19 remap curve named `CenterGap_inPixel`. Its input is the parent parameter `CenterGap`, and the base material binds its output to `u_alphaframe`.

The recovered keyframe pairs are normalized as `[CenterGap input, pixel-remap output]`:

| CenterGap | CenterGap_inPixel |
|---:|---:|
| 0 | -2 |
| 2 | 5 |
| 10 | 9 |
| 20 | 14 |
| 100 | 53 |
| 200 | 102 |
| 400 | 201 |
| 1000 | 500 |
| 1500 | 752 |
| 2000 | 1000 |
| 2880 | 1441 |

The original Bezier in/out tangent coordinates are preserved in `climate_bar/runtime_curves.json` in the research archive. This is a nonlinear remap, not a direct `CenterGap * scale` operation. The exact in-between result requires the original runtime's tangent interpolation semantics.

The shader uses `u_alphaframe` as part of the central-gap masks, so this remap directly affects the visible width/softness of the central cut. Do not replace it with a guessed CSS pixel multiplier.
