# MGU22 application PBA joins: Equalizer, SeatSettings and LiveCar — 2026-12-02

## Scope and method

This pass moves from reusable common-widget PBWs to parent application PBA instances. The target remains internal application screens and their content composition. Start Menu / launcher tile pages are explicitly excluded as visual references.

The following eight parent PBAs were extracted from the LFS-backed source tree and structurally decoded:

| PBA | Bytes | SHA-256 |
|---|---:|---|
| `audioapplet/equalizer.pba` | 1,808 | `895fabef43ed1ee998090033fe36ddbfa6d4382412b436013377446ab2bd9788` |
| `car_seat/seathaxn.pba` | 16,990 | `252d900a7ced3826c1c403f55cab3a4e685ce9f8dfddbbcf283a3bd0c181b078` |
| `car_seat/seatlistmainhaxn.pba` | 1,923 | `fbb0995ff4b3f37936c0f2ce63a00654095dec0c852875007a34b43b86723f58` |
| `car_seat/seatlistdriverseathaxn.pba` | 1,410 | `963af76a6815a5c6a43b3bbb56c2960977cc238fccba5d67b10af18e799a649f` |
| `car_seat/seatlistcodriverseathaxn.pba` | 1,173 | `073180a30b6b613c4c7561d6f5cf50f7c74424f4fda7110aad989ffce802a552` |
| `car_livecar/st_car_livecar_livecarplayer_haxn.pba` | 9,171 | `aa1f4adfe7f342842fea75c1107c6ad17e6e62bf6f98af099003280042d8d691` |
| `car_mymodes2/st_car_mymodes2_settings_efficient_haxn.pba` | 5,180 | `81639e28288dac877eb6513d7100bfd271e640dd6ff345d1f2c6e541742d51df` |
| `entmainapplet/entsuperstackmedia.pba` | 1,655 | `c345316ea5936ad2832afe6c27ba5c34908a7c1f9abc3cf59a7b044f84a11aeb` |

PBA parsing follows the repository's structural reader contract: child widget names, parameter identity maps, authored overrides and observed fixed64 resource-ID wrappers are retained. The low-32 projection of fields 68/69 is treated as an observed FID candidate, not as a globally proven resource-ID schema. Unknown fields are not assigned undocumented semantics.

## 1. Equalizer: actual applet instance

`equalizer.pba` has root state `LT_State_Graphic` and two components:

- `Titlebar` → `LT_Titlebar_Regular`, with title text resource candidate `0x2001DE70`.
- `Table` → `LT_Table_Equalizer`.

The Table child maps the parent `FocusedSlider`, all nine `Slider1_Value`…`Slider9_Value` inputs, seven offsets (`Slider2_Offset`…`Slider8_Offset`) and all nine `SliderN_DescText` inputs to the identically named child parameters. The nine authored description resources resolve to these observed FID candidates:

| Channel | Text resource FID candidate |
|---|---|
| Slider 1 | `0x20026CB0` |
| Slider 2 | `0x20026CB8` |
| Slider 3 | `0x20026CC0` |
| Slider 4 | `0x20026CC8` |
| Slider 5 | `0x20026CD0` |
| Slider 6 | `0x20026CD8` |
| Slider 7 | `0x20026CE0` |
| Slider 8 | `0x20026CE8` |
| Slider 9 | `0x20026CF0` |

The parent PBA also authors zero-valued defaults for all nine slider values. These are configuration defaults, not live audio measurements. The common PBW's separate Equalizer asset reference and touch/controller signals remain the rendering/interaction contract; the actual asset package is still missing from the recovered asset subset.

## 2. SeatSettings: actual page and seven dedicated seat controls

`seathaxn.pba` has root state `LT_State_SeatSettings`, with root inputs `DriverSeatFocused`, `PrimaryText` and `SecondaryText`. Its components are:

- `SeatArea` → `LT_Table_SeatSettings`.
- `SeatButtons` → seven dedicated widget instances:
  - `LT_Button_SeatSetting_Seat`
  - `LT_Button_SeatSetting_SeatCushion`
  - `LT_Button_SeatSetting_BackrestWidth`
  - `LT_Button_SeatSetting_BackrestTilt`
  - `LT_Button_SeatSetting_Headrest`
  - `LT_Button_SeatSetting_Backrest`
  - `LT_Button_SeatSetting_Lumbar`
- `Titlebar` → `LT_Titlebar_Regular`, title text FID candidate `0x2001C7F8`.

The SeatArea maps `DriverSeat`, `CoDriverSeat` and `CoDriverSeatVisible` from the parent to the table. Both seat asset inputs have authored `AssetId` values containing the same three observed resource FID candidates: `0x50000238`, `0x5000023A` and `0x50000239`. The PBA proves these IDs are assigned to the seat-asset inputs; it does not yet prove which ID corresponds to which visual state or mesh. That mapping is the next assetDB join.

All seven seat-control widgets map their interaction-feedback, cushion-depth-visibility and active-state inputs independently. This is a genuine specialized control cluster, not a row-list imitation.

## 3. Seat subpages: ListTable pattern confirmed in real applets

Three seat subpage PBAs instantiate `LT_State_ListTable`:

### Main seat list

`seatlistmainhaxn.pba` contains a regular titlebar, six `LT_Button_1Row` children in the List component, and two `LT_PreviewTable_Standard` children in ContentPreview. The preview graphics use resource FID candidates `0x50000308` and `0x50000003`.

### Driver seat list

`seatlistdriverseathaxn.pba` contains a titlebar, a List with a `LT_CheckBox_1Row`, separator stripline and multiple `LT_Button_1Row` entries, plus a `LT_PreviewTable_Standard` preview. The preview uses graphic candidate `0x50000009`, text candidate `0x20000001` and `SpeedlockTextType=DrivingRelevant`.

### Co-driver seat list

`seatlistcodriverseathaxn.pba` contains a titlebar, multiple `LT_Button_1Row` entries and a separator, plus a `LT_PreviewTable_Standard` preview with the same graphic/text candidates and DrivingRelevant text mode.

This is strong app-instance evidence for the ListTable pattern: the list, separators and right-side content preview are separate components, and the rows can mix ordinary buttons and checkboxes.

## 4. Efficiency is part of the LiveCar application page

`st_car_livecar_livecarplayer_haxn.pba` has root state `LT_Player_LiveCar` and root input `ListVisible`. It composes several regions:

- `Graphic` → `LT_Table_Graphic`, graphic candidate `0x50000172`.
- `DTB` → `LT_Button_DTB`, with icon candidate `0x50000021`.
- `Content` → `LT_Table_JourneyInfo`, `LT_Table_EnergyFlow`, `LT_Table_Efficiency` and `LT_Table_VEM`.
- `SportContent` → `LT_Table_LiveCarSport` and `LT_Table_XOffroad`.
- `List` → a label and multiple `LT_Button_VehicleStatus` entries.

The Efficiency child maps primary/secondary text, Forecast/Speed/Acceleration visibility, icon, text, rating and independent win/lose animation triggers, plus VEM visibility/icon. Authored defaults enable Forecast, Speed and Acceleration. Their icon resource FID candidates are:

- Forecast: `0x50000156`
- Speed: `0x50000150`
- Acceleration: `0x5000015C`

The VEM icon candidate is `0x5000081F`. The parent also provides several text-resource FIDs for the metric labels and a second authored AccelerationText resource. This confirms that the specialized Efficiency slider table identified in the common PBW is a child region of the LiveCar player app, not an independent settings app.

The LiveCar PBA also includes JourneyInfo, EnergyFlow, VEM, vehicle-status list rows and a separate SportContent region. This makes it a useful cross-page reference for data-rich app screens.

## 5. Explicit exclusions: launcher and SuperStack PBA candidates

Two extracted PBAs are not used to derive application-page styling:

- `st_car_mymodes2_settings_efficient_haxn.pba` has root type `LT_State_Wide_Bar_Tiles` and `LT_Tile_Label` children. It is a tile composition and is excluded from app-page style evidence.
- `entsuperstackmedia.pba` has root `LT_State_Regular_ContentHidden` and a `LT_SuperStackWidget_Media_Medium` child. Despite its media-related name, this is a SuperStack widget, not proof of the internal MediaPlayer application page. It is not used as a MediaPlayer visual reference.

The common `LT_State_MediaPlayer` PBW remains a valid reusable page-template source, but its actual parent applet PBA has not yet been identified in the selected PBA set. The parent-instance join for MediaPlayer is still open.

## 6. AssetDB follow-up

The SeatSettings parent PBA exposed three resource FID candidates for its seat asset inputs. The extraction workflow has now been expanded to pull these likely SeatComfort asset packages for verification:

- `ID8_SeatComfort_SeatBMW`
- `ID8_SeatComfort_Massage_LOW`
- `ID8_SeatComfort_Massage_HIGH`

This is a candidate set, not a claimed match. The new workflow commit is `24a1bc917cf8cbc878b371b26a7f7d365071cd25`; its Actions run and decoded artifact must be checked before confirming any FID-to-package mapping.

## Conclusions

1. Equalizer's parent page is confirmed as a graphic state with a titlebar and a nine-channel Equalizer table. Each channel has a distinct text resource binding.
2. SeatSettings is a specialized app page with a spatial seat table and seven dedicated seat-control widgets.
3. Seat list subpages confirm a reusable list + separator + preview composition with mixed row types.
4. Efficiency belongs to the LiveCar player content region alongside JourneyInfo, EnergyFlow and VEM.
5. The common PBW templates are now connected to real applet-level instances for three unrelated app areas. This materially strengthens the shared application design-system model.
6. Start Menu tile PBA and SuperStack media widget PBA were identified and explicitly excluded from app-page style derivation.
7. MediaPlayer's parent PBA and exact app-level panel/background bindings remain unresolved.

## Limits

The PBA reader preserves observed field structure and resource-ID candidates; it does not fully decode BMW's private schema. No runtime screenshots were used. FID candidates are not given semantic names until joined to actual assetDB resource records. No pixel-exact font, colour, row height or layout measurements are asserted.


## Follow-up correction — MediaPlayer parent instances resolved (2026-12-02)

The complete applet-PBA census subsequently identified 13 actual `LT_State_MediaPlayer` root instances across Connected Devices, PADI, Radio, SiriusXM and TV. The parent-instance join is no longer open. The richest ConnectedDevices instance contains Titlebar, List, MetaInfo and Video components; the MediaPlayer list uses dedicated MediaEntry_1Row/2Row children, MetaInfo uses `LT_Table_Media_MetaInfo`, and Video uses `LT_VideoView`. Full component maps and applet variants are documented in [the MediaPlayer parent-PBA report](oem-id8-mediaplayer-parent-pbas-mediaentry-widgets-2026-12-02.md).
