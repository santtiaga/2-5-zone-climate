# MGU22 application widgets: list rows, value selectors and settings tables — 2026-12-02

## Scope

This pass inspects application-level PBWs from the recovered ivi/common/id8/widget library. It deliberately excludes Start Menu, launcher tile, Toolbelt and MenuDock compositions. Evidence below comes from decoded PBW string/field inventories; it establishes widget composition and named contracts, not pixel-exact rendering or every runtime default.

## Generic application rows

### LT_Button_1Row

Observed variants include LT_Button_1Row_1IconLeft, LT_Button_1Row_Dropdown, LT_Button_1Row_Dynamic and LT_Button_1Row_Centered. The regular row composes Text using LT_TextClass_List_Primary_Activated, optional Icon using LT_IconClass_Standard, and optional Graphic. Icon visibility and text layout are independent. Layout variants expose separate horizontal margins for border-to-icon, icon-to-text, border-to-text and vertical top/text/bottom spacing. The widget imports scroll-area content animation/bindings, click handling, value-list/dropdown controller behaviour and speedlock handling.

### LT_Button_2Row

The two-row pattern composes primary text through LT_TextClass_List_Primary and secondary text through LT_TextClass_List_Secondary. It has optional left icon/graphic variants, separate primary/secondary text layout, icon-to-text spacing, border margins and independent vertical top/text/text-to-text/bottom spacing. The presence of separate text classes is direct evidence that hierarchy is semantic, not just a smaller font chosen ad hoc by each page.

## Value selection and dropdowns

### LT_Button_ValueList

The row contains TextTop (primary text class) and TextBottom (secondary value text class), plus a child ValueList widget. The child exposes Enabled, Opacity, Opened, SizeX and SizeZ. The parent derives a value-opener width, height and position, with separate top/bottom text layout and spacing. This is a composite row/control, not merely a text label with a chevron.

### LT_Button_Dropdown

The dropdown row composes optional left/right icons and graphics, left-side text, an InputFieldDropdown child, right-side text and a ValueList child. Opened state is shared into the input/value-opener composition. Layout supports explicit left/right stretch ratios (including 1:1, 2:1, 1:2, 3:7, 7:3, 2:8 and 8:2), plus right-side size/margin and input-field bottom-margin controls. This points to a reusable adaptive two-sided layout rather than a fixed-width label/value split.

### LT_State_Popup_Dropdown

The popup uses BasicPositionPopup with LT_List_Regular_Popup, a touch-area separator, a background overlay/dimmer, panel opacity and maximum-height/position constraints. It exposes right/top placement and location flags plus input-field minimum size. The popup is a distinct state composition layered over the page.

## List/table infrastructure

### LT_List_Regular

The generic list uses a vertical scroll-area widget with or without a scrollbar. Its contract includes scrollbar offset/top/bottom offsets, content top/bottom margins, opacity, spacing, raster, minimum button height, separator element template/height, drag-and-drop state and overdrag offset. Popup variants add top/bottom glow extensions and scrollbar glow cutoff. The same file also contains Start Menu-specific variants; those are explicitly excluded from the application UI model.

### LT_State_ListTable

The state composes an optional StaticHeader, a List, optional PreviewMap/ContentPreview layout and page-up/page-down direct-touch buttons. It has content-area entrypoints, list width/height inputs, content height tokens, preview min/max width and height tokens, and a navigation POI variant with map/list/back-panel visibility and auto-focus alignment. This is a generic application list/table state with optional preview content; it is not the launcher tablet scene.

## Real application table exemplars

### LT_Table_Equalizer

The table contains an Equalizer child with a FocusedSlider input, nine labels and nine slider value inputs (Slider1_Value through Slider9_Value), plus per-slider description text and visibility/selection state. This is a strong non-climate app example for a dense settings/control surface. The PBW evidence confirms a multi-control equalizer table, but does not by itself establish the exact on-screen arrangement, scale geometry or live audio values.

### LT_Table_SeatSettings

The table composes driver-seat and co-driver-seat assets, optional co-driver visibility, mirrored/LHD state, focused-point state and a shared seat-setting button group. It has separate driver/co-driver layouts, left/right position and size parameters, focus state and a dedicated seat-switch touch area. This is a graphical settings page rather than a generic list; it demonstrates that app pages can combine illustration, hit regions and standard setting controls.

## Design-system deductions supported by these PBWs

1. Application screens use a semantic row hierarchy: primary/secondary text classes are explicitly distinct.
2. Rows are composition hosts. Icons, graphics, text, value openers, dropdown inputs and controls are separate children with independently controlled visibility/state.
3. Geometry is token-driven and has multiple layout variants. Do not copy one row's measured spacing into every context without resolving its token values and variant.
4. Lists own scrolling, separators, raster/spacing, overdrag and scrollbar behaviour; these are not properties of individual row artwork alone.
5. Dropdowns are stateful overlays with positioning, dimming, size constraints and a separate list composition.
6. Application pages are heterogeneous: Equalizer is a dense control table; SeatSettings is a graphical spatial layout. A single generic page template cannot represent all app types.

## Limitations and next work

- This pass does not decode original RAMSES assets referenced by all these widgets; the current decoded control-artifact covers a selected set of control packages only.
- Numeric values for most global layout/font tokens are not yet joined to the complete registry.
- PBW string extraction reveals named parameters and composition labels but does not replace full recursive semantic parsing of every nested field.
- No runtime screenshot has yet validated final colours, typography, spacing or animations.

Next: run the existing recursive PBW inspector over these exact application widgets and export machine-readable component trees; then follow imports/asset IDs for generic rows, dropdown popup, Equalizer and SeatSettings into their source graphics/effects. Compare at least two non-climate app pages before defining shared app-level page tokens.
