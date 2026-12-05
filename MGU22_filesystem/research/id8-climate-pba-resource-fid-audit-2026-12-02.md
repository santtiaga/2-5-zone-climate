# ID8 climate PBA resource-FID audit — 2026-12-02

## Scope and execution

The temporary GitHub Actions audit downloaded the OEM LFS payloads and parsed seven PBA files:

- `st_car_climate_2023_sb_haxn.pba`
- `st_car_climate_2023_bar_haxn.pba`
- `st_car_climate_2023_main_player_haxn.pba`
- `st_car_climate_2023_settings_haxn.pba`
- `hmicorefunctionbar.pba`
- `hmicoremenu.pba`
- `hmicoregeneral.pba`

All seven report `OK` in `pba-json/PARSE-STATUS.txt`. The PBA parser returned component instance names, child-to-instance parameter mappings, authored values, and observed fixed64 wrapper values. The latter are reported as candidate resource FIDs, not as a fully decoded global resource-ID schema.

## Confirmed climate-player component structure

### Main player: manual climate table

`st_car_climate_2023_main_player_haxn.pba` contains `LT_Table_Climate_8_2_Manual`. Its child parameter contract includes:

- `IconWindscreenDemister`
- `IconVentilation`
- `WindscreenDemisterActive`
- left/right upper/lower seat active states
- `Climate2Zone`, `AnimationEnabled`, and animation-level inputs
- `LeftSeatHeating`, `LeftSeatVentilation`, `RightSeatHeating`, `RightSeatVentilation`

The PBA explicitly authors these icon values:

| Parameter | Observed value |
|---|---:|
| `IconWindscreenDemister` | `0x50000931` |
| `IconVentilation` | `0x50000137` |

Both values occur in the two manual-table instances in the PBA (the 2-zone variants). This is a strong, direct PBA-level resource reference for the ventilation icon slot. It does **not yet prove** that `0x50000137` resolves specifically to the standalone `icon_Fan_filled` package; that package-to-global-FID join remains open.

### Climate bar

`st_car_climate_2023_bar_haxn.pba` contains two `LT_Slider_ClimateBar` instances, for driver and passenger temperature. Both expose a rich contract including left/right/center-right icon inputs, indicator/progress state, cooling text, and left/center/right button FID parameters.

Observed authored values include:

- `IconLeft = 0x50000242`
- `IconRight = 0x500000BA`
- `IndicatorState = Idle`
- `ClimateSlider_LeftButton_FID = 0`
- `ClimateSlider_CenterButton_FID = 1`
- `ClimateSlider_RightButton_FID = 2`

The PBA maps these parameters through to the child widget; this establishes the component contract, not the visual meaning of every icon.

### Selection bar

`st_car_climate_2023_sb_haxn.pba` is an `LT_State_SelectionBar` containing four `LT_Button_SelectionBar` instances. Each maps `Text` and `Icon`; observed icon FID candidates are:

- `0x50000137`
- `0x50000911`
- `0x5000002A`
- `0x5000002A`

The final value is repeated on a later instance. Several text resource candidates are also present in the parser output. The repeated fan-like FID is notable because the same value appears as the main climate player's `IconVentilation`; the actual label/semantic role of each selection-bar entry still needs to be joined to text resources and runtime state.

### Settings list

`st_car_climate_2023_settings_haxn.pba` is an `LT_State_ListTable` containing a title bar, two `LT_Button_1Row` rows, a `LT_Button_1Row_1IconLeft`, checkbox, strip lines, and preview table. The `IconLeft` on `LT_Button_1Row_1IconLeft` is set to `0x500003F4`. Other rows map `Icon` as an input but do not author a fixed icon in this PBA.

## Shared HMI navigation patterns

- `hmicorefunctionbar.pba` defines `LT_State_Controlbar`. Its first-level `LT_Button_Controlbar` rows map `Icon`, `Text`, `SelectionType`, and `SpeedlockForClick`. The second-level `LT_Button_1Row` maps `Text`, `Icon`, `IconVisible`, and `SpeedlockForClick`. The icon is caller-supplied; this shared PBA does not hardcode a specific icon.
- `hmicoremenu.pba` defines an `LT_State_ListTable` with titlebar, label, checkbox and preview-table components. The label maps `Text` and display constraints, but does not hardcode a navigation icon.
- `hmicoregeneral.pba` defines `LT_State_Overlay_Info`; its `LT_Label_InfoOverlay` maps `Text` and `Icon`, with one authored icon candidate `0x50000020`.

This establishes that the reusable function bar is data-driven: its button icon is an input to the component, rather than a fixed bitmap baked into the shared PBA.

## Fan asset cross-check and evidence boundary

The separately decoded OEM icon packages include:

- `icon_Fan`: 84×84, format code 2, two-channel luminance/alpha; common `Icon.pbw` definition identifies the outline icon widget type as `eWidgetType_Icon`.
- `icon_Fan_filled`: 84×84, format code 5, RGBA; common `Icon.pbw` definition identifies the filled image widget type as `eWidgetType_Image` with `eParam_ImageId`.
- `icon_Fan_Small`: 84×84, format code 5, RGBA.

The visual contact sheet confirms outline, filled and small fan artwork as distinct assets. The climate PBA scan itself returned no literal strings `icon_Fan` or `icon_Fan_filled`. Therefore the PBA's `0x50000137` value is a resource-FID lead, not yet a verified package-name join.

## Next resource-join steps

1. Resolve `0x50000137` and the other observed `0x5000xxxx` values against the complete global resource/FID index, not only PBA strings.
2. Inspect the resource declarations/parameters in the individual icon PBWs and their package manifests to establish how package-local bitmap IDs are promoted into applet FIDs.
3. Join the four selection-bar entries to their corresponding text FIDs and runtime state before assigning sidebar labels/icons.
4. Only after the FID-to-package join is proven, use `icon_Fan` for inactive and `icon_Fan_filled` for selected state in the app shell. Do not infer this state pairing solely from the climate-player's ventilation icon slot.

## Audit files

The workflow artifact contains the source PBA payloads, parsed JSON and summaries, shared PBWs, decoded fan/climate icon images and manifests, source package status, and a SHA-256 inventory. The parser's fixed64 interpretation remains explicitly marked as a candidate where global schema semantics have not yet been established.
