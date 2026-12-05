# ID8 PBW wire-format and component-property reconnaissance — 2026-12-02

## Method

A generic Protocol Buffers wire-format walker was applied to representative PBW files in the 1,872-entry global ID8 archive. The walker decodes wire tags, varints, and length-delimited nested messages, then collects printable UTF-8 strings with their nested field-number paths. No generated protobuf schema was available in the archive, so this is a structural reconnaissance pass, not a fully typed decode.

## Confirmed structure

The sampled PBW files use protobuf wire encoding. At the outer level, the sampled files contain a length-delimited field 1. Its nested message contains a widget identifier in field 1 and repeated nested structures in subsequent fields.

Examples:

- `LT_Button_ClimateDrawer.pbw` (4,116 bytes): widget identifier `LT_Button_ClimateDrawer`; nested references include `Icon`, `LT_IconClass_Standard`, `Button_BG`, `eWidgetType_Asset`, `TouchFeedback`, and `eWidgetType_TouchFeedback`.
- `LT_Table_AlexaPlayer.pbw` (1,881 bytes): widget identifier `LT_Table_AlexaPlayer`; nested references include `HeadLineText`, `CommandsText`, `LT_TextClass_General_Header_Mid`, `LT_TextClass_List_Info`, `eParam_Text`, `eParam_MaxLines`, and layout/margin parameter names.
- `IconWithCounter.pbw` (1,122 bytes): widget identifier `eWidgetType_IconWithCounter`; nested references include `LT_IconClass_Regular`, `eWidgetType_NotificationElement`, `CountVisible`, `Count`, and layout identifiers.

The exact semantics of each numeric field remain provisional until corroborated across more messages or matched with a schema/runtime implementation.

## Property vocabulary frequency

String occurrences across the 653 common widget PBWs show recurring cross-component contracts. Most frequent examples:

| String | Occurrences |
|---|---:|
| `eParam_Visible` | 1,420 |
| `Icon` | 791 |
| `eParam_Text` | 788 |
| `Graphic` | 690 |
| `Text` | 656 |
| `default` | 641 |
| `eParam_Opacity` | 560 |
| `ListEntryInterface` | 479 |
| `ListEntryBindings` | 461 |
| `Delay` | 380 |
| `eParam_AssetId` | 371 |
| `eWidgetType_Asset` | 351 |
| `eParam_Enabled` | 304 |
| `Opacity` | 277 |
| `LT_IconClass_Standard` | 272 |
| `eParam_TextAlignment` | 263 |
| `eParam_InputSubWidgetFocusId` | 225 |
| `eParam_WidgetWidth` | 218 |
| `eParam_WidgetHeight` | 218 |
| `eParam_Focused` | 188 |
| `eParam_Selected` | 159 |
| `eParam_Color` | 151 |
| `eParam_Pressed` | 108 |
| `eParam_NightMode` | 72 |
| `TouchFeedback` | 69 |

Counts are string occurrences, not unique-widget counts. Repeated references inside one PBW contribute multiple occurrences.

## Interpretation for application UI reconstruction

The corpus exposes a reusable state-and-binding model, not just static visual templates:

- Visibility, opacity, enabled, focused, selected, and pressed are recurring parameters.
- Text, icon, graphic, color, dimensions, and alignment form a shared presentation vocabulary.
- `ListEntryInterface` and `ListEntryBindings` recur in list-oriented widgets and likely describe a reusable list-entry contract; their precise runtime semantics still need validation.
- `eParam_InputSubWidgetFocusId`, touch-input names, and `TouchFeedback` show that focus and touch behavior are represented in widget definitions.
- `eParam_NightMode` appears in the shared vocabulary, supporting the need to inspect theme-aware resource bindings rather than assuming a single static palette.

These are direct string-level observations. They do not yet establish exact animation timing, rendering order, state transitions, or all default values.

## Next decode targets

1. Establish the nested message grammar by comparing PBWs from several independent families: `LT_Button`, `LT_State`, `LT_Table`, `LT_PreviewTable`, `LT_Slider`, and `LT_List`.
2. Decode field 3/4/5/9/14/15 nested structures in detail, preserving field-number paths and raw scalar values.
3. Build a machine-readable inventory mapping widget name → class refs → parameter names → binding names → asset IDs → layout names.
4. Join `eParam_AssetId` and asset widget references to RES/IDS/PBX and decoded delivery assets.
5. Produce visual component sheets for app-level controls; exclude Start Menu-only families from the priority set.
