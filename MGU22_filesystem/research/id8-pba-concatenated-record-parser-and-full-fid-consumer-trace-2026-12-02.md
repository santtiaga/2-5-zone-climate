# ID8 PBA concatenated-record parser correction and full FID consumer trace — pass 17 (2026-12-02)

## Executive result

The previous PBA parser stopped after the first top-level field-1 message in each `.pba` file. The corpus uses concatenated top-level field-1 records: 160 of 411 PBA files contain more than one record. This meant the earlier cross-applet scan found the raw FID byte occurrences, but the structural parser did not inspect all applet records.

The parser is now corrected to:
1. iterate every top-level field-1 record in a PBA file;
2. support protobuf legacy group wire types (start-group/end-group), which occur in the observed PBA structures;
3. aggregate component and child-widget instances across all records.

The full corpus parse now covers **411 PBA files, 1,832 top-level records, 3,423 component instances and 7,655 child-widget instances**, with zero parser errors in this archive.

## 1. Corrected FID-to-component/parameter trace

All raw byte occurrences previously counted for these three values are now recovered as fixed64 wrapper fields in authored component overrides, not merely unclassified byte matches.

### FID `0x50000137` — 15 authored references in 8 PBA files

| PBA | PBA record | Component slot | Child widget | Parameter | Count |
|---|---|---|---|---|---:|
| `applet/car_seat/seathaxn.pba` | `LT_State_Controlbar` | List | `LT_Button_Controlbar` | `Icon` | 1 |
| `applet/all/car_climate/st_car_climate_2023_main_player_haxn.pba` | `LT_State_ClimateMenu_8_2` | Table | `LT_Table_Climate_8_2_Manual` | `IconVentilation` | 2 |
| same climate main-player PBA | same | LeftSlider / RightSlider / CenterTouchSlider | `LT_Slider_ClimateMenu_8_2` / touch variant | `IconRight` | 3 |
| `applet/all/car_climate/st_car_climate_2023_sb_haxn.pba` | `LT_State_SelectionBar` | List | `LT_Button_SelectionBar` | `Icon` | 1 |
| `applet/all/car_charging/charginghaxn.pba` | `LT_State_Wide_Bar_Tiles` | Bar | `LT_Tile_3DTB` | `DTB1Icon` | 1 |
| `applet/all/car_mymodes2/moments_happykids_haxn.pba` | `LT_State_Controlbar` | List | `LT_Button_1Row_OnOffSwitch_Controlbar` | `Icon` | 1 |
| `applet/all/ipaapplet/ipa.pba` | `LT_State_Wide_List` | List | `LT_Button_1Row_1IconLeft` | `Icon` | 4 |
| `applet/all/car_seat/seathaxn.pba` | `LT_State_Controlbar` | List | `LT_Button_Controlbar` | `Icon` | 1 |
| `applet/all/hmidummyapps/hmicoredummyid8.pba` | `LT_State_ClimateMenu_8_2` | Table | `LT_Table_Climate_8_2_Manual` | `IconVentilation` | 1 |

**Interpretation:** `0x50000137` is a reused icon resource input, not a climate-only or Selectionbar-only ID. Its explicit climate semantic anchor remains `IconVentilation`; the same FID is also supplied to standard controlbar buttons, an OnOffSwitch controlbar button, a 3D tile icon slot, an IPA list row and climate-menu sliders. This makes a shared fan/ventilation-related resource plausible, but does not identify the actual AssetDB package or prove that it is `icon_Fan_filled`.

### FID `0x5000002A` — 20 authored references in 14 PBA files

The structured trace resolves these to the following consumer contexts:

- Parking:
  - `parkingfunctionbarhaxn.pba`: `LT_State_Controlbar` → `LT_Button_Controlbar.Icon`.
  - `parkingpbahaxn.pba`: `LT_State_ListTable_NaviPOI` → `LT_Button_1Row_1IconLeft.Icon`.
  - `parkingselectionhaxn.pba`: SelectionBar entry `LT_Button_SelectionBar.Icon`, plus popup selection row `LT_Button_1Row_1IconLeft.Icon`.
  - `parkingrukofunctionbarhaxn.pba`: `LT_State_Controlbar` → `LT_Button_Controlbar.Icon`.
- Communication device list:
  - `communicationdevicelist.pba`: `LT_State_Wide_List` → `LT_Button_1Row.Icon`.
- Climate:
  - `st_car_climate_2023_sb_haxn.pba`: two `LT_Button_SelectionBar.Icon` overrides.
- My Modes:
  - `st_car_mymodes2_moments_vitalize_sb_haxn.pba`: SelectionBar icon.
  - `st_car_mymodes2_moments_powernap_sb_haxn.pba`: SelectionBar icon.
  - `st_car_mymodes2_mymodesplayersb_haxn.pba`: two SelectionBar icon overrides.
- FESRUEKO:
  - `fesruekohaxn.pba`: four controlbar icon inputs, including a `LT_Button_1Row_Radiobutton_Controlbar` slot.
- Other applets:
  - `ipa.pba`: `LT_SuperStackWidget_IPA_XtraLarge.ExampleCommandCTAIcon`.
  - `personalizationhaxn.pba`: `LT_Button_1Row_1IconLeft.Icon`.
  - `alexa_main.pba`: `LT_Button_ButtonBar.Icon`.
  - `mpp.pba`: `LT_SuperStackWidget_Wechat_Medium.QuickActionSecondButtonIcon2`.

This confirms that `0x5000002A` is also reused across unrelated applets and multiple icon-bearing widget contracts. Its semantic icon name is still unresolved.

### FID `0x50000911` — one authored reference

- `st_car_climate_2023_sb_haxn.pba`
- `LT_State_SelectionBar` → List → `LT_Button_SelectionBar.Icon`

No other PBA record in this archive uses this FID as an authored fixed64 resource override.

## 2. Important correction to earlier parser assumptions

The earlier parser used `next(... field 1 ...)`, which selected only the first top-level PBA record. It also rejected protobuf group wire types. The raw-byte scan itself was accurate, but structural interpretation was incomplete because many later records were skipped.

This pass does **not** retract the earlier cross-applet counts. It upgrades them: all 15 / 20 / 1 matches are now found as structured authored override references in the same 8 / 14 / 1 PBA files respectively. The previous report's raw-byte caution can now be narrowed for these exact three FIDs: their observed matches are confirmed in the PBA override structure.

## 3. AssetDB join status

The archive contains 1,239 `.ids` files and 1,264 `.res` files, including the OEM icon packages. The fan package sidecar uses a 128-bit bitmap hash (for example `icon_Fan` has `f08c872a9b341c7db2d134e3881aa81c`), whereas the PBA values here are 32-bit low projections of fixed64 wrapper values. A direct numeric match was not found in the `.ids`, `.res`, `.pbw`, `.pbc` or `.pbx` payloads for these three FIDs.

Therefore, the consumer-side PBA joins are now strong, but the final FID → AssetDB package/resource mapping remains unresolved. Do not equate `0x50000137` with the package-local hash for `icon_Fan` or `icon_Fan_filled`.

## 4. Tooling change

Updated `tools/inspect_mgu_pba_instances.py` so future investigations parse every concatenated top-level PBA record and handle protobuf groups. The returned structure now includes `record_count` and per-record component/input collections, while preserving the flattened `components` summary for existing usage.

## 5. Next steps

1. Continue searching for a resource registry or generated provider that translates the PBA 32-bit FID namespace into AssetDB package IDs.
2. Trace the runtime/resource import path for Selectionbar/MenuBar icon and text color providers.
3. Inspect the exact caller state for regular Selectionbar buttons before deciding whether the selected icon changes, receives external tint, or uses cursor/active-path treatment.
4. Keep all prototype changes blocked on an OEM-confirmed state/resource join.


## 6. Full-corpus SelectionBar instance audit

Using the corrected all-record parser, the archive contains **72 `LT_Button_SelectionBar` instances across 31 PBA files**. Across those instances, the authored child-parameter override names are:

| Parameter | Authored override count |
|---|---:|
| `Text` | 78 |
| `Icon` | 49 |
| Any `Selected`, `SelectedIcon`, `ActiveIcon`, or state-specific icon parameter | 0 |

This is a corpus-wide observation, not just a climate-app example. The regular SelectionBar button instances supply their label and/or one icon resource; none of the 72 instances authors a second selected/active icon value or a per-instance selected-state override.

Combined with the shared PBW result (regular `LT_Button_SelectionBar` has no `eParam_Selected`→`Checked` mapping and no alternate icon slot), the strongest current explanation is that the active navigation appearance is driven by the parent SelectionBar's navigation/focus/cursor state and/or the shared external color/style path—not by swapping each entry from outline to a separate filled icon package.

**Boundary:** this does not prove which exact tint or focus treatment is rendered at runtime, and does not exclude dynamic state arriving through a binding not represented as an authored PBA override. It does mean there is no corpus evidence supporting a blanket `icon_Fan` → `icon_Fan_filled` replacement for the selected SelectionBar item.
