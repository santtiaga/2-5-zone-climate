# MGU22 application PBW recursive inspection — list/table, selectors and non-climate pages — 2026-12-02

## Source and method

Inspected nine exact PBWs from the recovered 653-file common widget library under `ivi/common/id8/widget/`:
`LT_State_ListTable`, `LT_Button_1Row`, `LT_Button_2Row`, `LT_Button_ValueList`, `LT_Button_Dropdown`, `LT_List_Regular`, `LT_Table_Equalizer`, `LT_Table_SeatSettings` and `LT_State_Popup_Dropdown`.

Each file was unwrapped from the PBW outer field-1 length-delimited envelope and recursively decoded as protobuf wire data. A machine-readable snapshot with source file sizes, SHA-256, root field counts, printable tokens and decoded trees is committed as `research/oem_id8_application_widgets_recursive_inventory.json`. This remains a schema-agnostic decode: nested field numbers are preserved, but unknown field numbers are not assigned undocumented meanings.

## New structural findings

### Equalizer: explicit nine-channel layout model

`LT_Table_Equalizer` is substantially richer than a list of nine generic slider references:

- It instantiates an `eWidgetType_Equalizer` child.
- Nine separate internal text-class children (`Label1`…`Label9`) each receive a `SliderN_DescText` input and expose selection/visibility state.
- Nine independent float inputs `Slider1_Value`…`Slider9_Value` are present. Their authored defaults in this PBW are all 0.0; this is a descriptor default, not evidence of live audio values.
- `Slider2_Offset`…`Slider8_Offset` are additional float inputs, also defaulting to 0.0. No Slider1/Slider9 offset inputs appear in the same list.
- A `FocusedSlider` input and `eParam_CustomCursorVisible` / `eParam_TabletFocused` controls connect the page to focus/navigation state.
- Geometry is explicitly split into a label-column layout and nine individual vertical label layouts. Tokenized inputs include `Equalizer_LabelColumns_MarginTop`, `Equalizer_LabelColumns_MarginLeft`, `Equalizer_LabelColumns_Width`, `Equalizer_LabelBass_OffsetLeft` and `Equalizer_LabelTreble_OffsetRight`.
- The nine labels are laid out independently in `Layout_Labels_Vertical`, `Layout_Label1_Vertical`…`Layout_Label9_Vertical`, while the control area uses `Layout_Equalizer_Vertical`.

This confirms an application-specific, fixed nine-channel equalizer composition with independently addressable labels, values, offsets and focus. It does not reveal the slider drawing shader/mesh or final screen dimensions by itself.

### SeatSettings: graphical spatial page with explicit interaction region

`LT_Table_SeatSettings` contains:
- Two asset children: `DriverSeat` and `CoDriverSeat`, each with AssetId/size/opacity-related inputs.
- Co-driver visibility, LHD mirroring and focused-point state.
- A shared `seatSettingButtons` child with selected/pressed focus states.
- Separate driver-seat, co-driver-seat and seat-switch touch-area layouts.
- Explicit left/right seat focus, position and size parameters.
- A dedicated `switchSeatTouchArea` child of type `eWidgetType_Empty`, proving that the touch target is represented independently from the visible seat artwork.

The PBW establishes the page's composition and interaction model, but the concrete seat asset IDs are not literal strings in this descriptor; they must be joined through the parent app/PBA or asset database.

### ListTable: list and preview are sibling page regions

`LT_State_ListTable` contains an optional static header, a list region and a separate preview region. The preview can resolve as either `PreviewMap` or `ContentPreview`, with a right-aligned min/max layout. It exposes independent list width/height and preview min/max width/height token inputs. The page also contains tablet focus, visibility and content-visibility state.

This is an app page template with a list-plus-preview architecture, not a Start Menu tile composition.

### Dropdown: row, input field and value list are separate children

The recursive tree confirms a dropdown row contains independent left icon, graphic, left text, dropdown input-field, right icon/text and ValueList children. The opener/list child exposes Enabled, Opened, Opacity, SizeX/SizeZ and scroll-area fade/direction parameters. The parent has separate left/right sizing policies, margins, bottom margin and multiple stretch-ratio choices (1:1, 2:1, 1:2, 3:7, 7:3, 2:8, 8:2).

`LT_State_Popup_Dropdown` separately composes `BasicPositionPopup`, `LT_List_Regular_Popup`, a touch-area separator and a dimming/background overlay. It exposes maximum height, position offsets, right/top placement and panel/dimmer opacity. This confirms the opened dropdown is a page overlay state, not just an expanded row child.

### 1Row / 2Row / Regular List: important decode boundary

The current 1Row and 2Row PBWs are compact descriptors: they identify their widget variants and expose only a small number of root fields. Their detailed visual structure is supplied through imports/shared widget composition and cannot be reconstructed by reading these two PBWs alone. Similarly, `LT_List_Regular` is a compact wrapper descriptor; its complete scrolling contract must be joined to imported list modules and the relevant state/table parent.

The previous report's high-level description of primary/secondary text classes and list scrolling is therefore retained as a shared-library contract, but this pass does not claim that all of those properties are encoded directly in these small wrapper files.

## Reusable app-level design rules supported by the evidence

1. A page may be a composition of semantic subregions (header, list, preview, artwork, touch target), not one monolithic panel.
2. Interactive state is explicit and independently addressable: focus, selected, pressed, visible, opened, enabled and opacity are separate inputs.
3. Text hierarchy is expressed through role-specific text-class children; it should not be approximated by ad hoc font-size changes.
4. Geometry is mostly token/layout driven. The PBWs identify token names and layout branches, but token values must be resolved from registries or parent app overrides before pixel measurements can be asserted.
5. The same application design system supports both conventional list pages and specialized spatial/control pages. SeatSettings and Equalizer are two different page archetypes.
6. Overlay state (dropdown) is structurally separate from the row that opens it.

## Next steps

- Resolve the parent app/PBA instances for Equalizer and SeatSettings to obtain actual child overrides, resource IDs and runtime value bindings.
- Follow `LT_Table_Equalizer` to the Equalizer widget's scene/mesh/effect assets and shader uniforms.
- Follow `LT_Table_SeatSettings` AssetId bindings to original seat artwork and focus-region resources.
- Decode the imports of 1Row/2Row/Regular List to identify the real shared row and scrolling implementation.
- Compare a third unrelated application page (e.g. MediaPlayer or Efficiency) to validate which tokens/layout rules are global rather than page-specific.

## Limits

No runtime screenshot was used. No final pixel colours, exact font family, absolute row heights, global margin values or easing semantics are claimed here. The JSON snapshot is an evidence index, not a formally complete PBW schema.
