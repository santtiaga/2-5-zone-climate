# MGU22 ClimateMenu slider — Value provenance follow-up

**Research checkpoint:** 2026-12-01  
**Branch:** `research/mgu22-resource-id-joins`  
**Question:** what is the upstream meaning/provider of `Value` on the production `LT_Slider_ClimateMenu_8_2` widget?

This pass continues the existing PBA/PBW and button-bar resource analysis. It deliberately does not repeat the shader, geometry, five-level curve, or HMI focus-ID work already recorded in:

- [main climate PBA parameter flow](oem-main-climate-pba-parameter-flow.md)
- [ClimateMenu slider contract](oem-climatemenu-slider-contract.md)
- [decoded button-bar slider resources](oem-buttonbarslider-decoded.md)
- [native climate applet services and SOME/IP leads](oem-climate-applet-native-services.md)

## 1. Production path confirmed so far

The production PBA is:

`st_car_climate_2023_main_player_haxn.pba`

It creates two `LT_Slider_ClimateMenu_8_2` instances (`LeftSlider`, `RightSlider`) and one `LT_Slider_ClimateMenu_8_2_Touch` instance (`CenterTouchSlider`). All three map the same logical inputs: `Text`, `TextBig`, `IconLeft`, `IconRight`, `Value`, `RightButtonFID`, and `LeftButtonFID`. Their authored initial `Value` candidate is zero; that is construction data, not evidence that the live value remains zero.

The production parent widget is `LT_State_ClimateMenu_8_2` (`eWidgetType_PlayerBasic`). Its child slider instances are placed in `StaticArea` components. The root's observed named input list contains `SyncButtonPresent`; this does not exclude internal PlayerBasic state or a runtime-owned data model.

The child widget `LT_Slider_ClimateMenu_8_2.pbw` exposes the same `Value` input and passes it into the `Value` input of the `id8_button_bar_slider` asset. The slider widget itself also contains decrease/increase button children of native types:

- `eWidgetType_ClimateSliderButtonDecrease`
- `eWidgetType_ClimateSliderButtonIncrease`

The PBW shows the visible widget graph and parameter forwarding. It does not expose a named vehicle signal, service/event, ECU, unit, range definition, or upstream provider for `Value`. The two button child types are native HMI widgets; their implementation is not present as a separate PBW source in the supplied focused payload.

The slider artwork's five positions and its `Value=0` visual gate are documented in the button-bar resource report. They characterize the display contract, not the physical climate property.

## 2. Cross-check against the separate ClimateBar temperature slider

A useful negative control is the distinct `ClimateBar` slider family:

- PBA: `st_car_climate_2023_bar_haxn.pba`
- parent: `LT_State_ClimateBar`
- children: `DriverTemperatureSetting` and `PassengerTemperatureSetting`
- child widget: `LT_Slider_ClimateBar`

Unlike the generic ClimateMenu slider, `LT_Slider_ClimateBar.pbw` explicitly declares inputs named `Temperature`, `Unit`, `TemperatureType`, `IndicatorState` and `Progress`. Its adjustment buttons are distinct native types named `eWidgetType_ClimateBar_TemperatureButtonPlus` and `eWidgetType_ClimateBar_TemperatureButtonMinus`; their PBW wires press/release signals to `ChangeToSpecificCommandPress` and `ChangeToSpecificCommandReleasePress`.

This establishes that BMW's HMI resource vocabulary has a separate, explicitly temperature-typed slider family. It does **not** establish that the generic ClimateMenu `Value` cannot also represent a temperature-related property. It does establish that the ClimateBar semantics must not be copied onto ClimateMenu without an additional mapping.

## 3. The file named fan_speed_overlay does not expose the slider value

The focused climate payload contains:

`st_car_climate_climatemainplayer_fan_speed_overlay_haxn.pba`

Its exact binary size and SHA-256 from the full-system report are:

- size: **265 bytes**
- SHA-256: `770dab042edb4fc136d046f0c4c794795b172d7409d64cc2f27db88409ca03d3`

The decoded PBA structure is only:

- root widget: `LT_State_Overlay_Info`
- one child component: `Content`

There is no `LT_Slider_ClimateMenu_8_2`, `Value`, fan-speed parameter name, or explicit link to the production slider in this PBA. Therefore the filename is a useful search lead, but is not evidence that the ClimateMenu slider's `Value` is fan speed.

The full report's PBA string index contains **zero** occurrences of `fan_speed` in PBA string content. The path name is present in the archive inventory, but not as a semantic string inside the PBA.

## 4. Wider PBA index: the dummy app contains two more instances

The supplied full-system report describes an archive of 3,638 entries, including 403 PBA files and 1,107 extracted PBA strings. The raw archive itself is not present in the current workspace; the report contains an inventory, PBA headers and extracted string records.

The report's string index shows five occurrences matching `LT_Slider_ClimateMenu_8_2` across the PBA set:

| PBA | Offset | Extracted string |
|---|---:|---|
| `st_car_climate_2023_main_player_haxn.pba` | `0x12c7` | `LT_Slider_ClimateMenu_8_2` |
| `st_car_climate_2023_main_player_haxn.pba` | `0x1bad` | `LT_Slider_ClimateMenu_8_2` |
| `st_car_climate_2023_main_player_haxn.pba` | `0x1d40` | `LT_Slider_ClimateMenu_8_2_Touch` |
| `hmidummyapps/hmicoredummyid8.pba` | `0x4ba6c` | `LT_Slider_ClimateMenu_8_2` |
| `hmidummyapps/hmicoredummyid8.pba` | `0x4c09e` | `LT_Slider_ClimateMenu_8_2` |

The dummy PBA's report entry records **441,199 bytes** and SHA-256:

`24ddf56b6f6dfe5f1be9c06f0cc8191881e053d5658ef9887025089be8b51e25`

Its extracted strings also contain separate names for `LT_Slider_ClimateRound`, `LT_Slider_ClimateRound_AirDistribution`, `LT_Slider_ClimateBar`, and `LT_Slider_ClimateMenu_8_2`. The two ClimateMenu slider names occur among button/component names; the string report does not include the protobuf parent-instance maps or the values attached to those instances.

The full raw `hmicoredummyid8.pba` bytes are not present in the available climate payload or research bundle. The string index is enough to confirm the references and offsets, but not enough to reconstruct their parent bindings. No semantic label for either dummy instance can be read from the nearby extracted strings.

## External-source check

On 2026-12-01, exact public searches for `eWidgetType_ClimateSliderButtonIncrease`, `LT_Slider_ClimateMenu_8_2`, and `hmicoredummyid8.pba` returned no relevant public source definitions or raw PBA copies. This does not prove that no such material exists privately; it means public search did not provide an independently usable mapping in this pass.

## 5. What can and cannot be concluded

**Confirmed:**

1. The production ClimateMenu PBA maps `Value` into the generic slider PBW input.
2. That PBW forwards `Value` into the five-position bar-slider visual asset.
3. The production PBA authors an initial zero candidate, but does not reveal the live source of the value.
4. The ClimateMenu slider is distinct from the explicit `Temperature` input contract of `LT_Slider_ClimateBar`.
5. The file named `fan_speed_overlay` contains only a generic information-overlay structure and no direct slider/value link.
6. The wider PBA string index confirms two further ClimateMenu slider instances in `hmicoredummyid8.pba`, but provides no semantic binding for them.

**Still unknown:**

- Whether ClimateMenu `Value` is blower intensity, temperature, air distribution, or another discrete property.
- The value's live provider, event/field, service/interface ID, unit and scaling.
- Whether the two dummy instances have useful semantic annotations or are only visual test instances.
- How the native `eWidgetType_ClimateSliderButtonIncrease/Decrease` widgets translate user input into runtime commands.

No vehicle signal or actuator command should be assigned to `Value` based on the current evidence.

## 6. Work log and next steps

Completed in this pass:

- Rechecked the production PBA → parent PBW → slider PBW → bar-slider asset chain.
- Inspected the separate fan-speed overlay PBA and recorded its exact size/hash and decoded structure.
- Compared ClimateMenu against the explicitly temperature-typed ClimateBar slider family.
- Queried the full-system PBA string index and recorded the two dummy-app references and exact offsets.
- Confirmed that the full raw dummy PBA and native proxy ELF bytes are not part of the currently available source archives; do not repeat string-only scans expecting those bytes to appear.

Next, in evidence order:

1. Obtain the raw `hmicoredummyid8.pba` matching the SHA-256 above and decode its actual component/parameter maps. That is the next concrete artifact needed to make progress on the dummy instances.
2. Obtain the original full filesystem archive or extracted climate proxy/HMI plugin ELF files. The inventory-only record cannot reveal native methods, fields or service/event IDs.
3. Correlate any newly recovered native data contract with the production `LT_Slider_ClimateMenu_8_2` inputs; keep UI names and vehicle signal names separate until a direct binding is established.
4. If native artifacts are unavailable, the remaining decisive path is runtime observation on the head unit (HMI model/parameter trace plus SOME/IP catalog/event capture while moving the slider).

This checkpoint intentionally leaves `Value` unresolved rather than converting the fan-speed filename or ClimateBar's temperature semantics into an unsupported conclusion.
