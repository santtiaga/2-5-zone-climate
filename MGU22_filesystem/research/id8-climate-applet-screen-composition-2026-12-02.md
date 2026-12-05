# MGU22 / ID8 climate applet — embedded screen composition specimen (2026-12-02)

## Source and scope

Source archive: `mgu22_climate_payload.zip` (10,405,421 bytes, 413 entries; ZIP CRC test passed). It contains 27 applet-specific PBA screen resources from `car_climate`, alongside related shared widget and asset resources.

This pass focuses on the main climate player and second-/third-row settings screens because they provide a real embedded-app composition example. It does not claim that every vehicle variant exposes every screen.

## Screen composition: main player

PBA:
- `st_car_climate_2023_main_player_haxn.pba` (7,886 bytes)

Decoded string evidence includes:
- root state: `LT_State_ClimateMenu_8_2`
- titlebar: `Titlebar`, `LT_Titlebar_Regular`, `Text`
- table variants: `LT_Table_Climate_8_2_Automatic`, `LT_Table_Climate_8_2_Manual`
- automatic-mode levels: `LevelDriverUpper`, `LevelCoDriverUpper`, `LevelDriverLower`, `LevelCoDriverLower`, `LevelWindscreen`
- climate state: `Recirculate`, `AnimationEnabled`, `OffText`, `Climate2Zone`
- steering-wheel heating: `SteeringWheelFID`, `SteeringWheelHeatingActive`, `SteeringWheelTouchable`
- seat state: `LeftUpperSeatActive`, `LeftLowerSeatActive`, `RightUpperSeatActive`, `RightLowerSeatActive`, `LeftSeatHeating`, `LeftSeatVentilation`, `RightSeatHeating`, `RightSeatVentilation`
- manual control buttons: left/right upper/lower ventilation, left/right seat and windscreen demister button variants under `LT_Button_Climate_8_2_Manual_*`
- manual sliders: `LT_Slider_Climate_8_2_Manual_Left`, `..._Right`, `..._Center`
- slider values: `TextValue`, `TextSeparator`, `TextMaxValue`, `IconTop`, `IconBottom`, `Value`, `TopButtonFID`, `BottomButtonFID`
- climate menu buttons: `LT_Button_ClimateMenu_8_2`, `ShowSegments`, `NumberOfSegments`, `SegmentsActive`

Interpretation: the main climate page is composed from a state wrapper, the regular titlebar, separate automatic/manual table variants, and reusable button/slider families. It uses parameterized per-zone levels and seat/steering-wheel states rather than a single static page image. The PBA names and strings are direct evidence; exact runtime state logic and visual geometry require a complete PBA decode and provider binding joins.

## Screen composition: second-row settings

PBA:
- `st_car_climate_settings_2nd_row_haxn.pba` (5,476 bytes)

Observed component identifiers:
- container: `LT_State_ListTable`, `List`
- switch: `LT_Button_OnOffSwitch`
- checkbox rows: `LT_CheckBox_2Row`, `LT_CheckBox_1Row`
- value control: `LT_ValueList`
- slider variants: `LT_Slider_LeftJustified_Fill_Steps`, `LT_Slider_Center_Fill_Segmented_Climate`, `LT_Slider`
- edit/value control: `LT_Button_EditRoll_Value`
- label: `LT_Label_Header`
- repeated properties: `Text`, `Icon`, `MaxLines`, `MinLines`, `Header`, `Value`, `Type`, `Indentation`, `IconLeft`, `IconRight`, `IconsVisible`, `TextDescription`, `IconDescription`, `TextValue`, `IconValue`, `TextLeft`, `TextRight`, `MinValue`, `MaxValue`, `Filling`, `SliderBarType`, `RightButtonFID`, `LeftButtonFID`, `ExitEditModeOnLeftShit`

Interpretation: this screen uses a reusable list-table shell and combines multiple interaction types in a single settings composition: toggle, one-/two-row checkbox, value list, several slider families and editable value controls. The slider family is not one uniform visual: left-justified stepped fill and center segmented climate slider are explicitly distinct component types.

## Screen composition: third-row settings

PBA:
- `st_car_climate_settings_3rd_row_haxn.pba` (2,430 bytes)

Observed identifiers overlap with the second-row screen:
- `LT_State_ListTable`
- `LT_Button_OnOffSwitch`
- `LT_CheckBox_2Row`, `LT_CheckBox_1Row`
- `LT_ValueList`
- `LT_Slider_LeftJustified_Fill_Steps`
- `LT_Button_EditRoll_Value`
- `LT_Label_Header`
- `LT_StripLine_Regular` and `eLayoutElementTemplate_Separator`

Interpretation: second- and third-row settings share a recognizable component vocabulary and layout shell, with content differences handled through the PBA composition. This is strong evidence for reusable settings-screen patterns across rows rather than separate bespoke screen implementations.

## Reusable design-system implications

1. **List-table is a settings-screen shell:** `LT_State_ListTable` is reused by both second- and third-row settings.
2. **Control families are nested:** the PBA refers to high-level LT_Button/LT_CheckBox/LT_Slider/LT_ValueList components, which in turn need to be joined to common PBW definitions and their assets.
3. **Text layout is semantic:** `MaxLines`, `MinLines`, description/value/left/right text slots and icon slots are separate parameters.
4. **Slider taxonomy matters:** stepped fill, center segmented climate, and standard slider variants should be catalogued separately; do not collapse them into one generic slider.
5. **Separators are structural:** third-row settings explicitly reference `LT_StripLine_Regular` and separator layout templates.
6. **Main-player titlebar reuse:** `LT_Titlebar_Regular` appears directly in the climate main-player composition, consistent with the shared titlebar findings.

## Candidate inventory additions

| Candidate | Relevance | Confidence | Evidence |
|---|---|---|---|
| LT_State_ListTable settings shell | high-value | high | Present in both second- and third-row climate PBA |
| LT_CheckBox_1Row / LT_CheckBox_2Row | high-value | high | Explicit second-/third-row PBA references |
| LT_ValueList | high-value | high | Explicit second-/third-row PBA references |
| LT_Slider_LeftJustified_Fill_Steps | high-value | high | Explicit second-/third-row PBA references |
| LT_Slider_Center_Fill_Segmented_Climate | candidate | high | Explicit second-row PBA reference |
| LT_Button_EditRoll_Value | candidate | high | Explicit second-/third-row PBA references |
| LT_StripLine_Regular | candidate | high | Explicit third-row PBA reference |
| LT_Table_Climate_8_2_Automatic / Manual | high-value | high | Explicit climate main-player PBA references |
| LT_Button_Climate_8_2_Manual_* | high-value | high | Explicit family of manual climate button variants |
| LT_Slider_Climate_8_2_Manual_Left/Right/Center | high-value | high | Explicit climate main-player PBA references |

## Next pass

1. Decode the PBA screen graph rather than relying only on printable strings; preserve hierarchy, repeated field records and numeric parameter defaults.
2. Join each LT component reference to its PBW definition, imported classes, parameter providers and resource deliveries.
3. Compare climate settings screens with vehicle settings, My Modes and interior-light applet PBAs to identify genuinely shared patterns.
4. Build a reusable screen-composition matrix: applet → PBA screen → container → child widget family → state/binding → asset delivery.
