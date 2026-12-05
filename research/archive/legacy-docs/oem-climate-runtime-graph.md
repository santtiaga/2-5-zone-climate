# BMW ID8 round slider — recovered runtime graph

Source: original `id8_climate_slider_round/widget.pbw`, top-level repeated field 5 (logic nodes) and field 7 (scene-object bindings). The adjacent `id8_climate_slider_round_air/widget.pbw`, plus parent `LT_Slider_ClimateRound.pbw` and other climate PBWs, were used to cross-check operation semantics.

## Direct parameter and arithmetic nodes

| Output node | Type ID | Inputs | Recovered meaning |
|---|---:|---|---|
| `OPA_VIS.output` | 15 | `Opacity`, `0.0` | `Opacity > 0` visibility predicate |
| `SizeX.output` | 15 | `SizeX`, `0.0` | `SizeX > 0` visibility predicate |
| `WI_NumberCompare3.output` | 12 | `CurrentState`, `0.0` | `CurrentState == 0` |
| `ReflectionOpa.output` | 8 | `ReflectionOpacity`, `Opacity` | `ReflectionOpacity * Opacity` |
| `Opacity_Size.output` | 4 | `SizeX.output`, `OPA_VIS.output` | `(SizeX > 0) && (Opacity > 0)` |
| `WI_booleanOp3.output` | 4 | `OPA_VIS.output`, inline auto-mode gate, `SizeX.output` | `(Opacity > 0) && !AutomaticMode && (SizeX > 0)` |
| `WI_booleanOp4.output` | 4 | `OPA_VIS.output`, `WI_NumberCompare3.output`, `SizeX.output` | `(Opacity > 0) && (CurrentState == 0) && (SizeX > 0)` |
| `condition2.outColorR` | 18 | inline `Heating > 0`, `Heating`, `Cooling` | `(Heating > 0) ? Heating : Cooling` |

Operation mappings are cross-widget inferences; evidence is in `docs/mgu22-pbw-logic-node-types.md`.

## Automatic/manual state calculation — newly decoded

The parent `LT_Slider_ClimateRound.pbw` contains `CurrentStateComputed` (type 18). Its condition is `AutomaticMode`; its true/false branches contain nested arithmetic nodes.

### Automatic branch

- Type 19 receives `TargetLevel`, `0`, and `100`: a bounded/clamped target value.
- Type 8 multiplies that result by literal `0.01`.

```text
automatic_state = clamp(TargetLevel, 0, 100) * 0.01
```

### Manual branch

- Type 9 divides literal `1.0` by `NumSegments`.
- Type 8 multiplies that fraction by `ManualLevel`.

```text
manual_state = ManualLevel * (1.0 / NumSegments)
```

### Full parent-widget formula

```text
CurrentStateComputed =
    AutomaticMode
      ? clamp(TargetLevel, 0, 100) / 100
      : ManualLevel / NumSegments
```

This converts the automatic percentage target and manual segment index into a normalized state. The formula is source-derived from nested PBW nodes; the exact vehicle-side meaning/range of each parent input still depends on the parent widget's caller.

## Inline Boolean gate details

### Progress glow visibility

The second input of `WI_booleanOp3.output` is a nested type-18 condition:

```text
automatic_flag = AutomaticMode ? 1.0 : 0.0
not_automatic = (automatic_flag == 0.0)
WI_booleanOp3 = (Opacity > 0) && not_automatic && (SizeX > 0)
```

The resulting object visibility controls `progress_innerglowShape` and `progress_outerglowShape`. Their shader uniform `u_Glow` is separately bound to `IsEditMode`.

### Reflection frame/mid visibility

```text
WI_booleanOp4 = (Opacity > 0) && (CurrentState == 0.0) && (SizeX > 0)
```

This gate controls `reflection_frameShape` and `reflection_midShape`. Their shader's `u_vis` receives `condition2.outColorR`, which selects the heating value when positive and otherwise the cooling value.

## Other recovered object bindings

- `progress_innerglowShape` and `progress_outerglowShape`: `u_Glow <- IsEditMode`; visibility <- `WI_booleanOp3.output`.
- `reflectionShape`: `u_Opacity <- ReflectionOpa.output`; its scene transform/visibility wiring also references `ReflectionOpacity` and `SizeX.output`.
- `reflection_frameShape` and `reflection_midShape`: `u_vis <- condition2.outColorR`; visibility <- `WI_booleanOp4.output`.
- Background, progress-background, outline-round, progress-outline, outline-mid, outline-left/right and divisions have object-level bindings to `Opacity_Size.output` or `OPA_VIS.output` as recorded in their field-7 entries.

## Confidence boundary

Node identities, type IDs, port types, parameter names, constants and connection endpoints are read directly from serialized protobuf records. Arithmetic/Boolean meanings are inferred and cross-checked against named nodes in other MGU22 climate PBWs. The exact internal enum identifiers, operator implementation and live OEM rendering behavior have not been independently recovered. Keep equations labelled source-derived/inferred until an OEM runtime capture confirms evaluated values.
