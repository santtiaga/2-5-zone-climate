# BMW ID8 round slider — recovered runtime graph

Source: original `id8_climate_slider_round/widget.pbw`, top-level repeated field 5 (logic nodes) and field 7 (scene-object bindings). The adjacent `id8_climate_slider_round_air/widget.pbw` was used as a cross-check for the multiply/boolean node family.

## Direct parameter and arithmetic nodes

| Output node | Serialized node type | Inputs | Recovered meaning |
|---|---:|---|---|
| `OPA_VIS.output` | 15 | `Opacity` | Direct pass-through of the widget Opacity parameter |
| `ReflectionOpa.output` | 8 | `ReflectionOpacity`, `Opacity` | Multiply: `ReflectionOpacity * Opacity` |
| `Opacity_Size.output` | 4 | `SizeX.output`, `OPA_VIS.output` | Boolean gate combining size state and opacity state |
| `WI_booleanOp3.output` | 4 | `OPA_VIS.output`, inline condition, `SizeX.output` | Boolean gate used by both progress glow objects |
| `WI_booleanOp4.output` | 4 | `OPA_VIS.output`, `WI_NumberCompare3.output`, `SizeX.output` | Boolean gate used by both reflection frame/mid objects |
| `WI_NumberCompare3.output` | 12 | `CurrentState`, constant `0.0` | Numeric comparison against zero; comparison operator is not yet identified |
| `condition2.outColorR` | 18 | `Heating`, `Heating`, `Cooling` | Condition output used for reflection-frame colour/visibility path; exact condition operator remains unresolved |

Node type 8 is independently corroborated by the adjacent air-distribution widget: `multDoubleLinear4.output` has the two explicit inputs `ReflectionOpacity` and `Opacity`, and the same serialized type-8 structure.

## Inline condition inside WI_booleanOp3

The second input is an inline type-18 condition node with:
- source: `AutomaticMode`
- branch value: `1.0`
- alternate value: `0.0`

It supplies the automatic-mode gate to `WI_booleanOp3`. The PBW serializes the condition's branch values, but the operation enum is not yet decoded; do not silently substitute an equality/greater-than rule.

## Object bindings recovered from field 7

- `progress_innerglowShape` and `progress_outerglowShape`: `u_Glow <- IsEditMode`; their object visibility is driven by `WI_booleanOp3.output`.
- `reflectionShape`: `u_Opacity <- ReflectionOpa.output`; its scene transform/visibility wiring also references `ReflectionOpacity` and `SizeX.output`.
- `reflection_frameShape` and `reflection_midShape`: `u_vis <- condition2.outColorR`; object-level visibility is gated by `WI_booleanOp4.output`.
- Background, progress-background, outline-round, progress-outline, outline-mid, outline-left/right and divisions have object-level bindings to `Opacity_Size.output` or `OPA_VIS.output` as recorded in their individual field-7 entries.

## Confidence boundary

The node identities, node type numbers, parameter names, constants, and connection endpoints above are read directly from the serialized protobuf records. The arithmetic meaning of the type-8 node is confirmed by its explicit two-input `multDoubleLinear` instance and by the adjacent air widget. Boolean gate roles are confirmed by node type 4 and their use as object-visibility controls; the precise boolean truth table and the type-12/type-18 operator enums are not yet independently decoded.
