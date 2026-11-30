# ID8 horizontal climate bar — recovered animation curves

The first pass missed an important part of the PBW structure: animation curves are stored in repeated top-level field 19 records, not in the field-5 logic-node list. The three curves referenced by the horizontal climate bar are therefore recoverable directly from the same `id8_climatecontrol/widget.pbw`.

## Curve input and coordinate order

All three curves take `SizeZ` as their input. The serialized key coordinate pair is `[output value, input time]`; the recovered data is normalized to `[input time, output value]`. Tangent handles are also preserved in the full `climate_bar/runtime_curves.json` file in the research archive.

## animCurveTU1

Used by `addDoubleLinear1`, which feeds the common geometry scalar:

```text
addDoubleLinear1.output = SizeX + animCurveTU1(SizeZ)
multiplyDivide16.outputX = Composition * addDoubleLinear1.output
```

Recovered keyframes (SizeZ → output):

| SizeZ | Output |
|---:|---:|
| 1 | -5 |
| 6 | 0 |
| 100 | 86 |
| 200 | 183 |
| 300 | 280 |
| 400 | 377 |
| 500 | 474 |
| 600 | 571 |
| 700 | 668 |
| 800 | 764 |
| 900 | 862 |
| 960 | 919 |

## animCurveTU2

Recovered keyframes (SizeZ → output):

| SizeZ | Output |
|---:|---:|
| 6 | 2.5 |
| 50 | 2.23 |
| 100 | 2.24 |
| 200 | 2.165 |
| 300 | 2.135 |
| 400 | 2.12 |
| 500 | 2.115 |
| 600 | 2.10 |
| 700 | 2.096 |
| 800 | 2.095 |
| 900 | 2.09 |
| 960 | 2.09 |

## animCurveTU3

Recovered keyframes (SizeZ → output):

| SizeZ | Output |
|---:|---:|
| 1 | -0.007 |
| 6 | 0 |
| 50 | 0.062 |
| 100 | 0.141 |
| 150 | 0.220 |
| 200 | 0.301 |
| 250 | 0.381 |
| 300 | 0.462 |
| 350 | 0.542 |
| 400 | 0.623 |
| 450 | 0.702 |
| 500 | 0.782 |
| 550 | 0.864 |
| 600 | 0.947 |
| 650 | 1.027 |
| 700 | 1.108 |
| 750 | 1.188 |
| 800 | 1.268 |
| 850 | 1.349 |
| 900 | 1.430 |
| 960 | 1.526 |

## What remains

The keyframes and tangent coordinates are now recovered. The remaining work is to establish the engine's exact tangent/interpolation semantics and decode the remaining parameter connections (notably `CenterGap_inPixel`, `u_Hardness`, `u_HardnessX`, and `u_t_cut2`) before claiming pixel-exact output. Do not replace these curves with straight-line interpolation if matching the OEM widget.
