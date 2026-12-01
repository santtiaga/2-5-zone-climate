# MGU22 climate OEM asset decode — 2026-12-01

## Source and decode

Source: focused Git LFS export from the MGU22 SWFK package `swfk_0000a6b1_007_023_004` plus the ivi HMI climate PBA/PBW files.

- GitHub Actions export run: https://github.com/santtiaga/2-5-zone-climate/actions/runs/46730319438
- Export artifact: `mgu22-climate-source-assets`
- RAMSES build: 27.0.140 / GitHash 30966
- Bitmap decoder: `tools/decode_ramses_27_bitmaps.py`

The bitmap decoder validates the main TOC hashes against each `.res.ids` sidecar and keeps `toc_index` separate from `data_index`. Icon widgets use a two-channel 84×84 image representation; the decoded pixel rows must be vertically flipped for normal screen orientation. This is verified by the up/down arrows and readable AC/SYNC labels. Other illustrated resources decode as RGBA.

## Recovered AssetDB inventory

### Class-default climate and climate-control icons

19 exact semantic icon packages were downloaded and decoded. All are 84×84.

| AssetDB package | Decoded bitmap | Current semantic reading |
|---|---|---|
| `icon_ArrowUp_ClimateSlider` | `icon_ArrowUp_ClimateSlider_V01.png` | Slider increase |
| `icon_ArrowDown_ClimateSlider` | `icon_ArrowDown_ClimateSlider_V01.png` | Slider decrease |
| `icon_Plus_ClimateSlider` | `icon_Plus_ClimateSlider_V01.png` | Plus control |
| `icon_Minus_ClimateSlider` | `icon_Minus_ClimateSlider_V01.png` | Minus control |
| `icon_Climate_AC` | `icon_Climate_AC_V01.png` | A/C |
| `icon_Climate_Airdistribution` | `icon_Climate_Airdistribution_V01.png` | Air distribution |
| `icon_Fan` | `icon_Fan_V01.png` | Fan |
| `icon_Fan_Small` | `icon_Fan_Small_V01.png` | Small fan |
| `icon_Fan_filled` | `icon_Fan_filled_V01.png` | Filled fan |
| `icon_ClimateControl_AirRecirculation` | `icon_ClimateControl_AirRecirculation_V01.png` | Air recirculation |
| `icon_ClimateControl_AutomaticAirRecirculation` | `icon_ClimateControl_AutomaticAirRecirculation_V01.png` | Automatic air recirculation |
| `icon_ClimateControl_FreshAir` | `icon_ClimateControl_FreshAir_V01.png` | Fresh-air mode |
| `icon_ClimateControlSync` | `icon_ClimateControlSync_V01.png` | Climate sync |
| `icon_IndividualClimatePreferences` | `icon_IndividualClimatePreferences_V01.png` | Individual climate preferences |
| `icon_WindScreen` | `icon_WindScreen_V01.png` | Windscreen demister |
| `icon_SeatHeating_LeftSeat` | `icon_SeatHeating_LeftSeat_V01.png` | Left-seat heating |
| `icon_SeatHeating_RightSeat` | `icon_SeatHeating_RightSeat_V01.png` | Right-seat heating |
| `icon_SeatVentilation_LeftSeat` | `icon_SeatVentilation_LeftSeat_V01.png` | Left-seat ventilation |
| `icon_SeatVentilation_RightSeat` | `icon_SeatVentilation_RightSeat_V01.png` | Right-seat ventilation |

The two fan variants `icon_Fan_Small` and `icon_Fan_filled` are RGBA. The remaining 17 icon bitmaps use the compact two-channel format. Their exact bitmap names are source-derived from the .ids sidecars; the semantic readings above are supported by the package names and visible decoded artwork.

### Climate temperature-adjustment illustrations

12 exact `CID_CP_Climate_TemperatureAdjustmentUpperBody` illustrations were decoded as 1584×764 RGBA:

- Temperature states: `Cool`, `Medium`, `Warm`
- Seat roles: `Driver`, `Codriver`
- Steering-wheel layouts: `LHD`, `RHD`

This forms the full 3 × 2 × 2 variant matrix. The image artwork shows the corresponding upper-body/seat silhouette, temperature-colored field and position marker.

These are temperature-adjustment illustrations. Their presence in the ID8 AssetDB is confirmed, but they are **not yet proven to be the center graphic of the production main climate page**. Do not replace the main-page cabin/table artwork with them until the relevant PBA/PBW/asset binding is confirmed.

### Climate app tile illustration

- Package: `Illustrations/Icon_Climate_Control`
- Bitmap: `Icon_Climate_Control_V01.png`
- Dimensions: 468×468 RGBA

This is a distinct app/tile illustration, not a main-page climate table texture.

## Additional climate resource families in the export

The export also contains these separate resource families:

- `climatebarbuttons/id8_ClimateBarButton1zone`
- `climatebarbuttons/id8_ClimateBarButton2zone`
- `id8_panel_climate_drawer`
- `climate_slider_round_button`
- `climatesliderround/id8_climate_slider_round`
- `climatesliderround/id8_climate_slider_round_air`

The climate round-slider family is still separate from the production main climate PBA. The production page topology continues to use the automatic/manual tables, ClimateMenu sliders, manual sliders and manual buttons.

## Recovered native layout constants

The display-specific `constregistry.pbconst` files are now decoded by `tools/decode_mgu_pbconst.py`. Each registry contains 4,385 constants; 234 names contain the Climate/ClimatePlayer/ClimateDrawer families.

The `display_3to1/widget/constregistry.pbconst` variant provides the source geometry for the 3:1 display. The 2:1 and 3:1 climate subsets contain the same 234 keys; only 10 values differ. This is a much stronger basis for layout reconstruction than visual estimation.

Selected raw 3:1 constants (source X/Z coordinate space):

| OEM constant | Value |
|---|---:|
| `ClimatePlayer_8_2_LeftButtonPosX` | 30 |
| `ClimatePlayer_8_2_LeftSliderPosX` | 153 |
| `ClimatePlayer_8_2_CenterTouchSliderPosX` | 801 |
| `ClimatePlayer_8_2_CenterTouchSliderPosZ` | 158 |
| `ClimatePlayer_8_2_CenterTouchSliderSizeX` | 702 |
| `ClimatePlayer_8_2_CenterTouchSliderSizeZ` | 198 |
| `ClimatePlayer_8_2_RightSliderPosX` | 1521 |
| `ClimatePlayer_8_2_RightButtonPosX` | 2154 |
| `ClimatePlayer_8_2_ButtonSizeX / ButtonSizeZ` | 120 / 120 |
| `ClimatePlayer_8_2_BottomButtonsPosZ` | 38 |
| `ClimatePlayer_8_2_ManualButton_Upper_PosZ` | 519 |
| `ClimatePlayer_8_2_ManualButton_Upper_SizeX / SizeZ` | 710 / 262 |
| `ClimatePlayer_8_2_ManualButton_Lower_PosZ` | 279 |
| `ClimatePlayer_8_2_ManualButton_Lower_SizeX / SizeZ` | 656 / 240 |
| `ClimatePlayer_8_2_ManualButton_LeftSeat_PosX` | 355 |
| `ClimatePlayer_8_2_ManualButton_RightSeat_PosX` | 2205 |
| `ClimatePlayer_8_2_ManualButton_Seat_SizeX / SizeZ` | 320 / 473 |
| `ClimatePlayer_8_2_ManualButton_WindscreenDemister_PosX` | 762 |
| `ClimatePlayer_8_2_ManualButton_WindscreenDemister_PosZ` | 743 |
| `ClimatePlayer_8_2_ManualButton_WindscreenDemister_SizeX / SizeZ` | 1357 / 215 |
| `ClimateArea_Slider_SideButtonWidth` | 210 |
| `ClimateArea_Slider_CentralButtonWidth` | 264 |
| `ClimateArea_Slider_SliderWidth` | 684 |
| `ClimateArea_HoriMargin_2Zone_SliderToSlider` | 1192 |
| `ClimateArea_ClimateIndicator_Width` | 247 |
| `ClimateArea_ClimateIndicator_BarHeight` | 6 |

The values are copied as decoded; no scaling, coordinate-origin conversion or semantic reinterpretation is applied in this table. The `PosZ` names are retained as source coordinates. The renderer must explicitly convert the OEM X/Z coordinate system into its canvas coordinate system and scale it to the target viewport.

The 3:1 constants should drive the next geometry pass for the ClimatePlayer. Do not mix 2:1-specific overrides into the 3:1 layout. The current hand-positioned demo renderer is still a visual scaffold and has not yet been replaced by this geometry model.

## FID join status — important limitation

The production PBA contains the authored 32-bit HMI resource references:

- `0x20033340`
- `0x5000090E`
- `0x50000A00`
- `0x50000A01`
- `0x50000137`

A byte-level scan of the focused export finds these values in the relevant PBA payloads, but not in the downloaded AssetDB icon PBWs, bitmap sidecars or bitmap payloads. The AssetDB `.res.ids` values are 128-bit RAMSES hashes, not the PBA's 32-bit HMI FIDs.

Therefore:

- The exact icon packages and artwork are now recovered.
- The PBA parameter-to-widget relationships are source-confirmed.
- The 32-bit PBA FID → AssetDB icon-package join is **still unresolved**.
- Do not claim that a particular 84×84 icon is the decoded target of one of those FIDs based only on a matching English name.

Next, inspect the applet/global HMI resource registration and the relevant `LT_IconClass_Standard` asset-ID path. The most useful first targets are `IconVentilation`, `IconWindscreenDemister`, `IconLeft`, `IconRight`, `IconTop` and `IconBottom` in their actual parent/child PBW contexts.

## Consequence for the current browser/native shell

The renderer should now use the OEM icons where their component binding is proven, rather than hand-drawn line art. Until the FID-to-asset join is complete, the 19-icon inventory is a decoded source library, not a license to assign arbitrary icons to similarly named controls.

Likewise, the 12 temperature illustrations should be reserved for the corresponding temperature-adjustment state once the page binding is established. Preserve the current demo-value / no-vehicle-command boundary.
