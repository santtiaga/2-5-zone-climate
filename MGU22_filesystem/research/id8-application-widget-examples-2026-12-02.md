# ID8 application widget examples — nested bindings and visual behavior clues (2026-12-02)

This pass samples common widgets outside the launcher/start-menu family to identify the kinds of data encoded in reusable application components. It is based on protobuf-wire string extraction from the global ID8 PBW archive. Identifiers below are observed in PBW payloads; interpretations are explicitly marked as such.

## Representative component observations

### Navigation/search row button — `LT_Button_1Row_NaviSearch.pbw`

Observed identifiers:
- `eWidgetType_Button_1Row_FixedSize`
- `IconVisible`
- `eParam_IsDecoratedByNBest`
- `ButtonWidth`, `ButtonHeight`
- layout parameters `Button_InputField_NaviSearch_Width` and `Button_InputField_NaviSearch_Height`

Interpretation: the row button is not merely a bitmap and label; its PBW exposes sizing and visibility parameters plus a decoration-related state. Exact behavior of `IsDecoratedByNBest` needs cross-reference with its applet usage.

### Overlay state — `LT_State_Overlay_VolumeIndicator.pbw`

Observed identifiers:
- `eWidgetType_OverlayBasic`
- `Content`, `eWidgetType_StaticArea`
- `ContentPreferredSize`
- `Entrypoint_ContentArea`
- `VolumeIndicator_State_Width`, `VolumeIndicator_State_Height`

Interpretation: overlay content is represented as a named content area with preferred dimensions, suggesting a reusable shell/state pattern rather than a single flattened graphic.

### Round slider — `LT_Slider_ClimateRound.pbw`

Observed identifiers include:
- child/control names: `ButtonTop`, `IconTop`, `CentralIcon`, `ClimateRoundSlider`
- state parameters: `eParam_Selected`, `eParam_Enabled`, `eParam_Focused`, `eParam_InputSubWidgetFocusId`
- state values: `AutomaticMode`, `IsEditMode`, `CurrentState`, `CurrentStateComputed`
- animation/appearance values: `Opacity`, `ReflectionOpacity`, `Darken`, `activeAnimated`, `dimAnimationValue`
- asset reference: `deliveries/climatesliderround/id8_climate_slider_round`
- visual modes: `Heating`, `Cooling`, `Active`

Interpretation: the round slider combines nested touch targets, focus/selection/enabled state, dynamic visual modes, and a separately referenced 3D/graphic delivery asset. This is a useful interaction-pattern specimen, but climate-specific graphics must not be generalized as the universal ID8 style.

### Seat settings table — `LT_Table_SeatSettings.pbw`

Observed identifiers:
- shared composition: `eWidgetType_Shared`, `eParam_SharedWidgetName`, `seatSettingButtons`
- left/right/driver/co-driver layout identifiers
- mirroring and vehicle-layout state: `Mirrored`, `IsLeftHandDrive`
- focus and touch identifiers: `FocusedPoint`, `focusedButton`, `TouchInputClickTrigger`, `ListEntryInterface`

Interpretation: table-like application screens can compose shared child widgets, adapt left/right layout for market/vehicle configuration, and expose explicit touch/focus targets.

### Ambient-light preview table — `LT_PreviewTable_AmbientLight.pbw`

Observed identifiers:
- preview asset: `deliveries/ambientColorPreview/id8_AmbientColorPreview`
- brightness inputs and final values: `BrightnessBackground`, `BrightnessBackgroundFinal`, `BrightnessAccent`, `BrightnessAccentFinal`
- color-set identifiers: `ColorSet`, `ColorSetMyMode`, `ColorSet01` … `ColorSet08`
- content visibility and opacity: `TextflatVisible`, `TextVisible`, `Opacity`, `PreviewContentOpacityFinal`
- driving-related state: `ReducedWhileDriving`

Interpretation: preview components bind semantic choices to asset references and computed brightness/opacity states. They also encode a reduced-content state associated with driving. The exact transition conditions require applet/provider cross-reference.

### Selection list — `LT_List_SelectionBar.pbw`

Observed identifiers:
- base widget `LT_List_Regular_WithoutScrollbar`
- `eParam_VisibleElementCount`
- per-visible-count top margins and spacing for one through five elements
- `eLayoutElementTemplate_Default`, `eLayoutElementTemplate_Separator`
- cursor offset and vertical-list content-animation identifiers

Interpretation: list geometry is parameterized by visible item count and layout templates, rather than one fixed-height static list.

### Assistant title bar — `LT_Titlebar_Assistant.pbw`

Observed identifiers:
- base `LT_Titlebar_Regular`
- `Graphic` and `eParam_AssetId`
- graphic/text layout variants
- left margin, horizontal spacing, provider width/height, and graphic-to-border spacing

Interpretation: title bars share a regular base and compose graphic and text using layout parameters. This supports investigating title bars as a family, separate from launcher navigation.

## Practical design implications

1. Reconstruct components as stateful compositions with semantic child slots, not as isolated PNGs.
2. Model focus, selection, enabled/pressed, visibility, opacity, and touch feedback as first-class states.
3. Treat dimensions, margins, spacing, and list visible-count behavior as data-driven layout parameters.
4. Keep semantic asset IDs in the component inventory so graphics can be joined to delivery resources.
5. Separate reusable ID8 patterns from climate-only or other applet-specific assets and behavior.

## Next step

Decode the numeric and nested protobuf fields into typed records, then join asset IDs and widget references against delivery PBA/RES/IDS/PBX files. This is required before claiming exact geometry, animation curves, or runtime transitions.
