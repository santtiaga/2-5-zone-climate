# MGU22 ID8 — ClimateMenu slider input contract from PBW/PBA

## Sources

- Main applet: st_car_climate_2023_main_player_haxn.pba
- Main state widget: LT_State_ClimateMenu_8_2.pbw
- Slider widget: LT_Slider_ClimateMenu_8_2.pbw
- Touch slider widget: LT_Slider_ClimateMenu_8_2_Touch (embedded in the same PBW)
- Manual numeric slider: LT_Slider_Climate_8_2_Manual.pbw

Firmware resource generation: RAMSES 27.0.140 / GitHash 30966.

## ClimateMenu slider: end-to-end parameter path

The PBA contains three slider instances:
- LeftSlider → LT_Slider_ClimateMenu_8_2
- RightSlider → LT_Slider_ClimateMenu_8_2
- CenterTouchSlider → LT_Slider_ClimateMenu_8_2_Touch

All three map the same seven named values from the parent instance into the
child widget:

| PBA instance parameter | PBW child input |
|---|---|
| Text | Text |
| TextBig | TextBig |
| IconLeft | IconLeft |
| IconRight | IconRight |
| Value | Value |
| RightButtonFID | RightButtonFID |
| LeftButtonFID | LeftButtonFID |

Each instance has the same authored initial records:
- Text FID 0x20033340
- TextBig scalar candidate 0
- IconLeft 0x5000090E
- IconRight 0x50000137
- Value scalar candidate 0

The side sliders are not assigned different authored values in these records.
These are PBA construction/default values; they are not proof that the live
runtime value remains zero after the page initializes.

Inside LT_Slider_ClimateMenu_8_2.pbw:

- Text is sent to TextSmall (LT_TextClass_Climate_Primary) through eParam_Text.
- TextBig is sent to TextBig (LT_TextClass_Climate_Primary_Alternative)
  through eParam_Text.
- IconLeft is sent to the decrease button's Graphic property.
- IconRight is sent to the increase button's Graphic property.
- Value is sent to the Value input of the id8_button_bar_slider asset.
- LeftButtonFID is sent to eParam_InputSubWidgetFocusId on
  eWidgetType_ClimateSliderButtonDecrease.
- RightButtonFID is sent to eParam_InputSubWidgetFocusId on
  eWidgetType_ClimateSliderButtonIncrease.
- MinValue and MaxValue are also consumed by the decrease/increase button
  widgets, but the main PBA does not map or author those inputs on the three
  slider instances.

### Meaning of the *ButtonFID fields

The literal downstream destination is eParam_InputSubWidgetFocusId. This is
strong evidence that LeftButtonFID and RightButtonFID identify the subwidgets
for HMI focus/input navigation, not IHKA actuator commands or vehicle-side
signal IDs.

The manual numeric slider has the same pattern:
- TopButtonFID → eParam_InputSubWidgetFocusId on
  eWidgetType_ClimateManualSliderButtonIncrease.
- BottomButtonFID → eParam_InputSubWidgetFocusId on
  eWidgetType_ClimateManualSliderButtonDecrease.

This also clarifies the field names: here FID is a focus identity used inside
the HMI widget tree. It must not be interpreted as a vehicle actuator FID
without independent evidence.

## Manual numeric slider path

The main PBA creates three instances:
- LT_Slider_Climate_8_2_Manual_Left
- LT_Slider_Climate_8_2_Manual_Right
- LT_Slider_Climate_8_2_Manual_Center

Each maps:
TextValue, TextSeparator, TextMaxValue, IconTop, IconBottom, Value,
TopButtonFID, BottomButtonFID.

The PBA authors these display defaults on all three:
- TextValue = "0"
- TextSeparator = "/"
- TextMaxValue = "5"
- IconTop = 0x50000A01
- IconBottom = 0x50000A00

It does not locally override Value, TopButtonFID or BottomButtonFID.
Inside the child PBW, the top/bottom FIDs also feed
eParam_InputSubWidgetFocusId on the increase/decrease button widgets.

## What the outer PBA exposes

The production main PBA's root widget is LT_State_ClimateMenu_8_2. Its
observed root input list contains only SyncButtonPresent. Its child component
records carry the climate table and slider values described above.

The state PBW itself is an eWidgetType_PlayerBasic; its components include
the tables, manual buttons, manual sliders, left/right ClimateMenu sliders and
center touch slider. This file-level structure does not reveal the upstream
producer of the mapped child values.

Do not infer from the root input list that the running app has no climate
state. It only establishes that these climate values are not exposed as
ordinary named root inputs in this PBA. The hidden/runtime data-model path may
be owned by the PlayerBasic widget or another HMI layer; that remains
unresolved from the supplied PBW/PBA records.

## What the values mean — still unresolved

Confirmed by the PBW:
- Value drives the slider visual asset's value input.
- Text / TextBig drive text-class widgets.
- IconLeft / IconRight drive the button graphics.
- *ButtonFID values drive HMI subwidget focus IDs.
- MinValue / MaxValue feed the button widgets, but are not set by the
  production main PBA's instance records.

Not established:
- Whether Value means temperature, fan level, airflow distribution or
  another domain.
- Its numeric unit, range, scaling, quantization or actual provider.
- Whether Text and TextBig are localized labels, rendered numbers or a
  combination for a given mode.
- The live event or service that changes Value.
- The IHKA provider ECU / SOME/IP interface or any diagnostic request
  associated with the widget.

The parent PBA is a visual-component construction graph, not a decoded
vehicle-signal map.

## Related ClimateBar reference

The separate LT_Slider_ClimateBar.pbw explicitly sends
ClimateSlider_LeftButton_FID, ClimateSlider_CenterButton_FID and
ClimateSlider_RightButton_FID to eParam_InputSubWidgetFocusId on its
temperature buttons. Its PBA values are 0, 1 and 2. This is a second, separate
confirmation that this family of *_FID values is used as input-subwidget
focus identifiers.

This related ClimateBar does not prove that the ClimateMenu Value input is
temperature. The two slider families have different PBW contracts.


## New finding: Value is a five-position visual input

The two previously missing resource deliveries are now available and decoded.
Inside id8_button_bar_slider, Value drives two independent generated-model
curves:

| Value | Progress fill | Glow fill |
|---:|---:|---:|
| 0 | Hidden by Value > 0 gate | Hidden by Value > 0 gate |
| 1 | 0.1900 | 0.2000 |
| 2 | 0.3915 | 0.3955 |
| 3 | 0.5955 | 0.5830 |
| 4 | 0.7958 | 0.7730 |
| 5 | 1.0000 | 1.0000 |

The progress shader cuts four gaps, so the resulting visual has five
progress segments. This establishes the widget's five-position display
mapping, **not the semantic vehicle property** represented by Value. It is
still unknown whether the live value is a temperature, blower level, airflow
distribution setting or another property.

The slider parent's FID fields remain HMI focus/subwidget IDs. They are
unrelated to the new Value-to-progress curves.

Full details: docs/oem-buttonbarslider-decoded.md. Machine-readable model
curves: research/buttonbarslider_model_curves.json.


## Follow-up: wider archive and Value provenance

A later pass compared this generic ClimateMenu `Value` contract with the separate explicitly temperature-typed `LT_Slider_ClimateBar` family, inspected the named fan-speed overlay PBA, and indexed the two extra dummy-app references. The live meaning/provider for ClimateMenu `Value` remains unresolved. See [ClimateMenu Value provenance follow-up](oem-climatemenu-value-provenance-followup.md) for exact offsets, hashes, evidence boundaries and the next required source artifacts.
