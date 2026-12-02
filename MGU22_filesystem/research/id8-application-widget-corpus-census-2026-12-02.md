# MGU22 / ID8 application widget corpus — census 2026-12-02

## Scope

This pass resumes the ID8 application-interface investigation. Start Menu / launcher tile design is explicitly out of scope. The target is the reusable visual and interaction system used inside applications: buttons, stateful controls, tables, labels, preview tables, sliders, lists, title bars, overlays, touch feedback, and their resource dependencies.

## Source and verification

- Local source archive: `mgu22-id8-all-applet-pbas.zip`
- Nested archive: `mgu22-global-id8.zip`
- Nested ZIP entries: 6,406
- PBW entries: **1,872**
- ZIP integrity: verified by opening and enumerating the nested archive; no extraction errors observed in this pass.
- A second supplied archive, `mgu22-id8-seat-assets.zip`, contains the same nested global archive filename and also reports 1,872 PBW entries, but a smaller PBA count. Use the all-applet-PBAs archive as the primary source for broad applet coverage.

## PBW distribution

| Location group | PBW count |
|---|---:|
| `ivi/common/id8/assetDB/icons` | 1,192 |
| `ivi/common/id8/widget` | 653 |
| `ivi/common/id8/widgetasset` | 24 |
| `ivi/common/id8/assetDB/high` | 3 |
| **Total** | **1,872** |

The earlier working figure of 1,861 should be treated as a previous partial census, not the current count for this archive.

## Reusable common widget families

The 653 PBWs in `ivi/common/id8/widget` include these prominent families:

| Family | Count |
|---|---:|
| `LT_Button` | 124 |
| `LT_State` | 86 |
| `LT_Table` | 78 |
| `LT_Label` | 41 |
| `LT_PreviewTable` | 24 |
| `LT_StartmenuWidget` | 18 |
| `eWidgetType` | 18 |
| `LT_Tile` | 13 |
| `LT_Slider` | 8 |
| `LT_TouchLabel` | 7 |
| `LT_List` | 7 |
| `LT_Titlebar` | 6 |
| `LT_Keyboard` | 5 |
| `LT_Bar` | 5 |
| `LT_Coverflow` | 5 |

This naming distribution is direct evidence of a shared component vocabulary. It is not yet a complete screen taxonomy: names alone do not prove runtime composition or visual state behavior.

## Format observation

Sample PBW payloads begin with protobuf-style wire data (length-delimited fields and nested messages), rather than plain XML/JSON. Readable identifiers embedded in samples include:

- widget names such as `LT_Button_ClimateDrawer`, `LT_Table_AlexaPlayer`, and `eWidgetType_IconWithCounter`
- component/class references such as `LT_IconClass_Standard`, `LT_TextClass_General_Header_Mid`
- property names such as `UseExternalColor`, `SegmentsActive`, and `HeadLineText`

This makes schema-aware or generic protobuf-wire parsing the next high-value step. Avoid treating printable strings as a full decode: nested message boundaries and field semantics still need to be established.

## Research conclusions

1. The shared ID8 widget layer is substantial: 653 reusable widget definitions in the common widget directory, separate from the 1,192 icon asset definitions.
2. Buttons, states, and tables dominate the common widget vocabulary. These should be the first families decoded and visually catalogued for app-interface reconstruction.
3. `LT_Slider`, `LT_List`, `LT_Titlebar`, `LT_PreviewTable`, and overlay/touch-feedback widgets are additional high-value families for understanding interaction patterns.
4. Start Menu-specific widgets are present in the corpus but are excluded from the current research target.
5. The supplied corpus is sufficient to continue analysis without waiting for a new upload. The count discrepancy with 1,861 is resolved for this archive: 1,872 PBW entries were enumerated.

## Next steps

1. Build a generic protobuf wire decoder and determine the PBW message structure from multiple representative widget families.
2. Extract each widget's class references, property names, default values, nested child definitions, and resource-ID references.
3. Join those references against RES/IDS/PBX/attributes and decoded graphics assets.
4. Prioritize non-Start-Menu app components: buttons, states, tables, preview tables, labels, sliders, lists, title bars, overlays, and touch feedback.
5. Produce a visual catalogue with source path and confidence labels; distinguish directly extracted OEM assets from inferred behavior.
6. Record each research pass and commit derived inventories/notes to this research branch, keeping production `main` and `work/mgu22-native-climate-shell` untouched.
