# MGU22 ID8 climate applet: screen/state binding map

Source files were fetched as actual Git LFS payloads from `ivi_fs`, not pointer files.

## Applet identity

`ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml` declares:

- Bundle: `car_climate`
- Applet ID: `0x00000205`
- Plugin exports: `ClimateAppletServices`, `ClimateApplet`, `CClimateAppletVariantClient`, `CarClimatePublish`, `CAppletDeveloperSidPublish205`

This is the climate applet itself. It is separate from the generic OAP MainApp RHMI shell.

## Climate bar state

Source: `st_car_climate_2023_bar_haxn.pba`

- State: `LT_State_ClimateBar`
- State ID: `0x205000000d2`
- Driver component: `DriverTemperatureSetting`
  - Widget: `LT_Slider_ClimateBar`
  - Widget ID: `0x205000000d3`
- Passenger component: `PassengerTemperatureSetting`
  - Widget: `LT_Slider_ClimateBar`
  - Widget ID: `0x205000000e9`
- State-level flags include `Climate1Zone` and `SuppressClimateBarStateChange`.

Each temperature slider has the same parameter contract:

`Temperature`, `TemperatureType`, `Unit`, `MenuText`, `IconLeft`, `IconRight`, `IconCenterRight`, `IndicatorState`, `Progress`, `PulsatingAllowed`, `CoolingText`, `CoolingTextVisible`, `ClimateSlider_LeftButton_FID`, `ClimateSlider_CenterButton_FID`, `ClimateSlider_RightButton_FID`, `PulsatingDuration`, `LeftButtonEnabled`, `RightButtonEnabled`, `CentralButtonEnabled`, `CentralButtonTouchable`, `ACOffVisible`, `ACOffText`.

The left/center/right button FIDs are explicitly enumerated as 0, 1, and 2 in the PBA defaults. The driver and passenger sliders are separate widget instances with distinct IDs, not one shared value rendered twice.

The shared `LT_Slider_ClimateBar.pbw` definition breaks each slider into three subwidgets: `TemperatureButtonLeft` (`ClimateBar_TemperatureButtonMinus`), `TemperatureButtonCenter` (`ClimateBar_CentralButton`), and `TemperatureButtonRight` (`ClimateBar_TemperatureButtonPlus`). The center carries the numeric `Temperature`, `Unit`, `TemperatureType`, and `IconCenterRight`. The indicator is a separate asset reference to `deliveries/climatecontrol/id8_climatecontrol`; it has its own `Progress`, `IndicatorState` (including `Idle` and `CoolingDown`), `HeatPressed`, `CoolPressed`, and pulsating-animation logic. Thus the bar's touch buttons, center value, and colored progress indicator are distinct render/input layers.

## Main climate player state

Source: `st_car_climate_2023_main_player_haxn.pba`

- State: `LT_State_ClimateMenu_8_2`
- State ID: `0x2050000009e`
- The state has `SyncButtonPresent`.
- Automatic table: `LT_Table_Climate_8_2_Automatic`, widget ID `0x205000000dc`.
- Manual table: `LT_Table_Climate_8_2_Manual`, widget ID `0x205000000d0`.
- Manual buttons are separate instances: left/right upper ventilation `0x205000000df` / `0x205000000e0`; left/right lower ventilation `0x205000000e1` / `0x205000000e2`; left/right seat `0x205000000e3` / `0x205000000e4`; windscreen demister `0x205000000e5`.
- Manual sliders: left `0x205000000e6`, right `0x205000000e7`, center `0x205000000e8`.
- It contains automatic and manual climate table definitions.
- The manual table contract includes `Climate2Zone`, left/right upper/lower seat active flags, `WindscreenDemisterActive`, `AnimationLevelLeft`, `AnimationLevelRight`, `AnimationLevelWindscreenDemister`, seat heating/ventilation flags, and animation enablement. The automatic table contract includes `LevelDriverUpper`, `LevelDriverLower`, `LevelCoDriverUpper`, `LevelCoDriverLower`, `LevelWindscreen`, `Recirculate`, `AnimationEnabled`, and `OffText`.
- The automatic table contract includes `LevelDriverUpper`, `LevelDriverLower`, `LevelCoDriverUpper`, `LevelCoDriverLower`, `LevelWindscreen`, `Recirculate`, `AnimationEnabled`, and `OffText`.
- Manual controls are split into left/right upper/lower ventilation buttons, left/right seat buttons, a windscreen demister button, left/right/center manual sliders, and bottom climate-menu buttons/sliders. The left/right bottom sliders are `0x205000000dd` / `0x205000000de`; the central touch slider is `0x20500000011`.

The corresponding shared layout definition `LT_State_ClimateMenu_8_2.pbw` exposes the 1-zone/2-zone layout switch and separate position variables for left/right buttons and sliders, center button, side/center bar widths, and touch-slider size/position. It uses `SyncButtonPresent` to choose between the normal 2-zone positions and alternate `*_1Zone` positions. The climate bar state definition `LT_State_ClimateBar.pbw` separately contains driver and passenger static areas and a `2ZoneLayout` with `ClimateSliderPos_2Zone`, `ClimateArea_2Zone_ClimateSlider_PosX`, `ClimateArea_Slider_SliderWidth`, and status-bar margin variables.

The PBA contains the widget parameter bindings, while the corresponding shared ID8 widget definitions in `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget` describe the reusable component layouts. Important files include:

- `LT_Slider_ClimateBar.pbw` — left/decrease, center/value, right/increase subwidgets plus the progress-indicator asset.
- `LT_Slider_ClimateRound.pbw` — references `deliveries/climatesliderround/id8_climate_slider_round` and the separate `deliveries/climatesliderbuttoncursor` asset; has top/bottom increase/decrease buttons, a central icon, and a radial touch-input region.
- `LT_Slider_ClimateRound_AirDistribution.pbw` — references `deliveries/climatesliderround/id8_climate_slider_round_air`; separate Defrost, Body, and Foot controls and FIDs.

- `LT_State_ClimateMenu_8_2.pbw`
- `LT_Table_Climate_8_2_Automatic.pbw`
- `LT_Table_Climate_8_2_Manual.pbw`
- `LT_Slider_Climate_8_2_Manual.pbw`
- `LT_Button_Climate_8_2_Manual.pbw`
- `LT_Slider_ClimateRound.pbw`
- `LT_Slider_ClimateRound_AirDistribution.pbw`

## Popup climate bar drawer

Sources: `st_car_climate_2023_bar_driver_popup_haxn.pba` and `st_car_climate_2023_bar_passenger_popup_haxn.pba`.

Both use `LT_State_Overlay_ClimateDrawer` and `LT_Button_ClimateDrawer`, with `Icon`, `Segments`, `SegmentsActive`, and `Mode` parameters. The driver and passenger popup states have separate state/widget IDs.

## What this establishes

1. The ID8 2-zone climate bar is two independent slider instances, one for driver and one for passenger.
2. The climate main player has distinct automatic and manual presentation contracts.
3. The 2-zone behavior is represented explicitly by `Climate2Zone` in the manual table and by `Climate1Zone` at the bar state level.
4. The temperature bar's visible progress, text, icons, button FIDs, enabled/touchable flags, and AC-off state are separate inputs. A faithful recreation should not collapse these into one generic percentage.
5. The popup drawer has a separate overlay state and its own segmented button widget.

## Remaining work

- Decode the full PBA schema and all numeric widget/component IDs, including automatic/manual table instances and the left/right/center slider instances.
- Decode the shared `.pbw` layout definitions to recover exact geometry, spacing, and sizing constants.
- Trace the applet's climate proxy / SOME-IP interface and identify which source signals populate these UI parameters.
