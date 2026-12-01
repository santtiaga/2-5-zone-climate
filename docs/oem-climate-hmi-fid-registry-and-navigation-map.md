# MGU22 Climate HMI resource IDs and navigation map — research status

## Scope

This note consolidates source-level joins already recovered from the MGU22 climate PBA payload and Hmi8 reports. It separates identifier namespaces and distinguishes exact byte/source joins from semantic guesses.

## 1. HMI resource IDs recovered from the production climate PBA

The production PBA examined is `st_car_climate_2023_main_player_haxn.pba`. Its decoded child-instance records contain these authored values:

| HMI resource ID | PBA parameter | Component context | Current interpretation |
|---|---|---|---|
| `0x20033340` | `Text` | `LT_Slider_ClimateMenu_8_2` and touch variant | Text resource reference; displayed string unresolved |
| `0x5000090E` | `IconLeft` | ClimateMenu slider | Graphic/icon resource reference; artwork unresolved |
| `0x50000137` | `IconRight` | ClimateMenu slider and touch variant | Graphic/icon resource reference; artwork unresolved |
| `0x50000A00` | `IconBottom` | Three manual numeric sliders | Graphic/icon resource reference; artwork unresolved |
| `0x50000A01` | `IconTop` | Three manual numeric sliders | Graphic/icon resource reference; artwork unresolved |

The values are authored PBA defaults. They do not prove that the runtime UI continues to display these defaults after initialization.

### Exact reuse join: `0x50000137`

The same ID appears in at least three source-level contexts:

1. `st_car_climate_2023_main_player_haxn.pba` — `LT_Table_Climate_8_2_Manual.IconVentilation`.
2. `st_car_climate_2023_main_player_haxn.pba` — `LT_Slider_ClimateMenu_8_2.IconRight` (left and right slider instances and touch variant).
3. `st_car_climate_2023_sb_haxn.pba` — `LT_Button_SelectionBar.Icon` on a selection-bar button instance.

This establishes that the same HMI resource ID is reused in different climate components. It does **not** establish that the visual meaning is identical in every state, or reveal the actual bitmap/vector resource.

### Unresolved icon candidate mapping

The recovered payload contains separate icon widgets named:

- `icon_ArrowDown_ClimateSlider`
- `icon_ArrowUp_ClimateSlider`
- `icon_Minus_ClimateSlider`
- `icon_Plus_ClimateSlider`

Their widget PBWs and bitmap `.ids` hashes do not directly match the PBA FIDs. A byte-level scan of the available 413 payload entries found the IDs `0x5000090E`, `0x50000A00`, and `0x50000A01` only in the main climate PBA; `0x50000137` occurred in the main PBA and selection-bar PBA. No direct match was found in the four generic icon widget PBWs or their bitmap `.ids` files.

Therefore the ArrowDown/ArrowUp/Minus/Plus mapping remains a hypothesis, not a decoded join.

## 2. Keep identifier namespaces separate

The current evidence involves several unrelated identifier layers:

| Namespace | Example | What it identifies | Do not confuse with |
|---|---|---|---|
| PBA/HMI resource ID | `0x50000137` | A resource referenced by a PBA parameter such as `Icon` or `Graphic` | Bitmap .ids hash or SOME/IP ID |
| PBA text resource ID | `0x20033340` | A text resource reference passed to a `Text` parameter | Literal string or TextDB row until joined |
| Bitmap/effect sidecar ID | 128-bit hash in `.res.ids` | A resource in the bitmap/effect package, joined to the .res TOC using the verified byte-order rule | 32-bit PBA FID |
| RAMSES resource TOC index | `toc_index` | Zero-based entry in a particular .res main TOC | Bitmap payload `data_index` |
| Bitmap payload index | `data_index` | Position in the bitmap payload index | Main TOC index |
| Effect payload index | `data_resource_index` | Position in the extracted effect/shader payload collection | Main TOC index |
| HMI focus/subwidget ID | `TopButtonFID`, `LeftButtonFID`, etc. | Value delivered to `eParam_InputSubWidgetFocusId` on HMI button widgets | Vehicle command ID, ECU signal ID or SOME/IP method ID |
| SOME/IP deployment ID | Not yet recovered for this climate path | Wire-level service/method/event/field deployment | Any of the HMI resource IDs above |

The `FID` suffix is overloaded in names and is not sufficient to classify an identifier. The PBW destination contract is the deciding evidence: the slider button FIDs terminate at `eParam_InputSubWidgetFocusId`, so they are HMI focus/navigation values, not actuator commands.

## 3. Climate HAXN resource inventory grouped by screen family

Hmi8's `ClimateApplet::getAppletXmlFiles()` returns 28 identifiers under `applet/car_climate/`. They are HAXN resource/bundle identifiers, not proven literal XML or PBA filenames.

| Family | HAXN identifiers |
|---|---|
| Root / shared climate | `climate_haxn` |
| Main 2023 climate page | `st_car_climate_2023_main_player_haxn`, `st_car_climate_2023_bar_haxn`, `st_car_climate_2023_sb_haxn` |
| Main-page overlays / notifications | `st_car_climate_climatemainplayer_fan_speed_overlay_haxn`, `st_car_climate_max_ac_disabled_button_overlay_haxn`, `st_car_climate_notifications_startprecondition_overlay_haxn`, `st_car_climate_2023_max_range_disabled_click_overlay_haxn` |
| Air-recirculation popups | `st_car_climate_air_recirculation_popup_haxn`, `st_car_climate_air_recirculation_info_popup_haxn`, `st_car_climate_air_recirculation_small_popup_haxn` |
| Settings root and air quality | `st_car_climate_settings_haxn`, `st_car_climate_settings_air_quality_haxn`, `st_car_climate_settings_air_quality_scent_haxn`, `st_car_climate_settings_air_quality_scent_compartment_haxn` |
| Driver / passenger preferences | `st_car_climate_settings_driver_haxn`, `st_car_climate_settings_passenger_haxn`, `st_car_climate_2023_personal_preferences_haxn`, `st_car_climate_2023_personal_preferences_driver_haxn`, `st_car_climate_2023_personal_preferences_passenger_haxn`, `st_car_climate_2023_bar_driver_popup_haxn`, `st_car_climate_2023_bar_passenger_popup_haxn` |
| Auxiliary / rear climate | `st_car_climate_settings_auxiliary_haxn`, `st_car_climate_settings_auxiliary_res_haxn`, `st_car_climate_settings_2nd_row_haxn`, `st_car_climate_settings_3rd_row_haxn`, `st_car_climate_settings_auxiliary_res_disclaimer_haxn` |
| 2023 settings | `st_car_climate_2023_settings_haxn` |

Grouping above is based on resource names only. It is a navigation research index, **not** a confirmed transition graph. In particular, names do not prove which page opens from which control, whether a resource is registered as an activity on every vehicle, or which coding/variant conditions gate it.

### What Hmi8 confirms

- `ClimateApplet::createActivities()` calls `CHmiAppletBase::addActivity()` and contains repeated `isCoded()` checks.
- The inspected activity set includes the 2023 main player, bar, settings, driver/passenger preference screens, and climate popups/overlays.
- `ClimateApplet::onInitialize()` constructs and stores a `ClimateProvider`.
- Hmi8 strings include binding of `ACTIONURI_CAR_CLIMATE` and acquisition of `hmiplugin::get<IDevCarClimateMaster>()`.

These facts establish the applet/provider architecture and the presence of activity registration. They do not yet map every one of the 28 HAXN identifiers to an exact activity key, PBA root, parent-child relation or transition.

## 4. Next joins that would materially advance pixel-accurate reconstruction

### A. Resolve HMI FIDs against the global registry

Search the complete HMI resource inventory and relevant registry/index files for the exact 32-bit values:

- `0x20033340`
- `0x5000090E`
- `0x50000A00`
- `0x50000A01`
- `0x50000137`

For each match, retain:
- source file and byte offset;
- registry namespace/type;
- semantic name;
- linked bitmap/vector/text resource;
- localization/language scope;
- any aliases or duplicate references.

Do not infer that the `0x2...` and `0x5...` prefixes alone define a universal type system until a registry record confirms it.

### B. Build the actual navigation graph

For every HAXN identifier, join:

1. Hmi8 activity registration key and coding predicate;
2. resolved HAXN bundle manifest;
3. root PBA and included child PBAs/PBWs;
4. actions/events that open or close the activity;
5. popup/overlay parent or target activity;
6. vehicle variant and equipment gates.

Store explicit edges separately from name-based candidate edges. An edge should only be marked confirmed when an action binding, activity registration, or runtime transition source proves it.

### C. Find the correct filesystem layer

A recent public MGU22 filesystem analysis describes the ivi software package as containing the main HMI executable, applets, HMI libraries and speech assets, while SWFK assets are vehicle/language-specific. This is a useful search hypothesis for locating global HMI registries, but the article is an independent reverse-engineering report, not a BMW format specification. Validate exact paths against the target firmware build and its manifests.

## 5. Evidence status

- **Source-confirmed:** PBA parameter names and authored FID values; exact repeated use of `0x50000137`; Hmi8 method names, 28 returned HAXN identifiers, `addActivity()` and `isCoded()` presence; slider button focus-ID destinations.
- **Strongly supported interpretation:** `0x20033340` is used as a text-resource reference; `0x5000...` IDs are used in icon/graphic resource parameters.
- **Unresolved:** actual text string and icon artwork for the five IDs; complete registry format; HAXN-to-physical-file mapping; full activity transition graph; runtime values and vehicle signal semantics.
- **Not evidence:** matching a resource by a suggestive name, assuming an icon from a neighboring widget, or treating a focus ID as a vehicle command.

## References within this repository

- `docs/oem-main-climate-pba-parameter-flow.md`
- `docs/oem-climate-applet-hmi8-resource-list-and-provider.md`
- `docs/oem-main-climate-page-topology.md`
- `docs/mgu22-resource-index-mapping.md`
- `docs/oem-climate-ui-reconstruction-research-map.md`
