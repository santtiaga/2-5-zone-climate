# MGU22 climate applet — actual main-page widget topology

## Scope and evidence source

Source: extracted BMW MGU22 HMI PBA package, specifically:

`st_car_climate_2023_main_player_haxn.pba`

This PBA is the actual 2023 main climate-player applet examined here. The comparison target was the demo PBA `hmidummyapps/hmicoredummyid8.pba`.

## Important distinction: main app versus demo slider

The circular `LT_Slider_ClimateRound` component is present in the dummy/demo climate applet, but it is **not referenced by the main climate PBA examined here**.

The main app instead uses:
- `LT_Table_Climate_8_2_Automatic`
- `LT_Table_Climate_8_2_Manual`
- `LT_Slider_Climate_8_2_Manual_Left`, `_Right`, `_Center`
- `LT_Slider_ClimateMenu_8_2` and `LT_Slider_ClimateMenu_8_2_Touch`
- `LT_Button_Climate_8_2_Manual_*`
- `LT_Button_ClimateMenu_8_2` and `LT_Button_ClimateMenu_8_2_DoubleToggle`
- `LT_Titlebar_Regular`, `LT_Button_ClimateMenu_8_2`, and state/bar components.

Therefore the round dial study is valid reverse engineering of an OEM ID8 widget asset, but it is not evidence that the production main climate page uses that dial.

## Main PBA top-level structure

| Main region / instance | Referenced component | Role visible from naming and wiring |
|---|---|---|
| `Titlebar` | `LT_Titlebar_Regular` | Main screen title/header |
| `Table` | `LT_Table_Climate_8_2_Automatic` | Automatic climate visualization |
| `Table` | `LT_Table_Climate_8_2_Manual` | Manual airflow/seat visualization |
| `ManualButtons` | Seven `LT_Button_Climate_8_2_Manual_*` instances | Four seat-zone airflow buttons, windscreen demister and associated manual buttons |
| `ManualSliders` | Three `LT_Slider_Climate_8_2_Manual_*` instances | Numeric manual adjustment controls |
| `LeftSlider`, `RightSlider`, `CenterTouchSlider` | `LT_Slider_ClimateMenu_8_2` / `LT_Slider_ClimateMenu_8_2_Touch` | Main climate-menu touch/slider controls |
| `LeftBottomBar` | `LT_Button_ClimateMenu_8_2` | Lower navigation/action control |
| `CenterBottomBar` | `LT_Button_ClimateMenu_8_2`, `LT_Button_ClimateMenu_8_2_DoubleToggle` | Lower climate function controls |

The manual button family includes:
- `LeftUpperVentilation`
- `RightUpperVentilation`
- `LeftLowerVentilation`
- `RightLowerVentilation`
- `LeftSeat`
- `RightSeat`
- `WindscreenDemister`

## Child parameters passed into the two visual tables

### Automatic table

The parent PBA exposes and passes these inputs into `LT_Table_Climate_8_2_Automatic`:
- `LevelDriverUpper`
- `LevelCoDriverUpper`
- `LevelDriverLower`
- `LevelCoDriverLower`
- `LevelWindscreen`
- `Recirculate`
- `AnimationEnabled`
- `Off`
- `OffText`
- `SteeringWheelFID`
- `SteeringWheelHeatingActive`
- `SteeringWheelTouchable`

### Manual table

The parent PBA exposes and passes these inputs into `LT_Table_Climate_8_2_Manual`:
- `IconWindscreenDemister`
- `IconVentilation`
- `WindscreenDemisterActive`
- `LeftUpperSeatActive`
- `LeftLowerSeatActive`
- `RightUpperSeatActive`
- `RightLowerSeatActive`
- `Climate2Zone`
- `AnimationEnabled`
- `AnimationLevelLeft`
- `AnimationLevelRight`
- `AnimationLevelWindscreenDemister`
- `Off`
- `OffText`
- `LeftSeatHeating`
- `LeftSeatVentilation`
- `RightSeatHeating`
- `RightSeatVentilation`

These names are verified parent/child interface fields. They do **not** by themselves identify the underlying SOME/IP signal, physical unit or vehicle ECU source.

## Manual numeric slider instances

The three `LT_Slider_Climate_8_2_Manual` instances expose a common input set:
- `TextValue`
- `TextSeparator`
- `TextMaxValue`
- `IconTop`
- `IconBottom`
- `Value`
- `TopButtonFID`
- `BottomButtonFID`

The child widget's defaults and parent bindings must be inspected before interpreting these as temperature, fan speed or another vehicle quantity. Do not equate them to the rear climate temperature scale merely because they are sliders.

## Parent PBA evidence boundary

This topology is decoded from a serialized parent PBA, not inferred from screenshots. It establishes which component assets participate in the inspected main applet and which parameter names are passed to them. It does not yet establish:
- the complete runtime navigation/visibility truth table;
- the screen's exact responsive layout under every mode;
- the mapping from parent parameter names to live vehicle signals;
- whether a newer MGU software version changes the selected child component.

## Consequence for future reconstruction

The next target for pixel-level production UI replication should be the main app's actual child widgets:
1. automatic table;
2. manual table;
3. menu slider/touch controls;
4. manual buttons and numeric sliders.

Keep the round-slider study as a separate reusable OEM asset investigation, not as the assumed production climate screen.
