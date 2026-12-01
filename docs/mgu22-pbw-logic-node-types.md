# MGU22 ID8 PBW logic node map

This document records high-confidence semantic mappings inferred by comparing named nodes and their input signatures across the supplied MGU22 climate widgets. It is not a decoded BMW protobuf schema.

## Sources compared

- `LT_Slider_ClimateRound.pbw` — parent round climate slider.
- `id8_climate_slider_round/widget.pbw` — round visual asset.
- `LT_Slider_ClimateBar.pbw` — horizontal climate bar.
- `LT_Bar_ClimatePlayer.pbw` — climate player bar.

Node parser: `tools/inspect_mgu_pbw_logic_graph.py`. It preserves raw node bytes and nested inline nodes so unknown operations are not silently assigned meanings.

## Node type cross-reference

| Node type ID | Likely operation | Confidence | Cross-widget evidence |
|---:|---|---|---|
| 4 | Boolean AND | High | `PulsatingAnimationCondition` requires `PulsatingAllowed`, `IndicatorState == Idle`, and `Progress`; the round asset uses the same type for multi-input visibility gates |
| 5 | Boolean OR | High | `ButtonPressed` combines `HeatPressed` and `CoolPressed` |
| 8 | Scalar multiplication | High | `ReflectionOpa` multiplies `ReflectionOpacity` by `Opacity`; also used in the round slider's current-state calculation |
| 9 | Scalar division | High | `eParam_NumberOfElements` in the climate player divides scroll content size by button width; the round slider uses it for (1/NumSegments) |
| 12 | Equality comparison | High | `ReverseScrolling` compares `steering_type` with `right`; the round asset compares `CurrentState` with `0` |
| 15 | Numeric positive/greater-than comparison | Strong | `Opacity` and `SizeX` are compared with `0` before visibility gates; the parent uses the same type for selection-state checks |
| 18 | Conditional selector (condition ? A : B) | High | `Temperature_FontSize` selects between two font sizes using `ButtonPressed`; `CurrentStateComputed` selects automatic or manual state |
| 19 | Clamp / bounded scalar | Strong | In `CurrentStateComputed`, the node receives `TargetLevel`, lower bound `0`, and upper bound `100` |

## Evidence limits

- These operation meanings are inferred from named input/output behavior and repeated usage, not from an official BMW node-enum definition.
- Type 15's exact comparison strictness is not recovered from a public schema. In the round asset it functions as a positive-value gate for `Opacity` and `SizeX`; `> 0` is the best-supported interpretation.
- Type 19's three inputs are ordered as value, minimum, maximum in the observed parent graph. “Clamp” is a strong structural interpretation, not a byte-for-byte recovered function name.
- Unmapped node IDs remain intentionally unmapped. Do not extrapolate these meanings to every PBW build without checking inputs and consumers.

## Reproducing the extraction

```bash
python3 tools/inspect_mgu_pbw_logic_graph.py widget.pbw --summary
python3 tools/inspect_mgu_pbw_logic_graph.py widget.pbw --json graph.json
```

The parser's JSON includes raw node hex, nested inline-node trees, references, port-type IDs and scalar/string candidates.
