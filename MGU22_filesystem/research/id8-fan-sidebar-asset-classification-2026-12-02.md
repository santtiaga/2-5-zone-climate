# ID8 fan/sidebar asset classification — pass 12 (2026-12-02)

## Scope

Re-opened and inspected the available extracted audit payload under `/mnt/data/mgu22_audit_latest/icon-audit/`, including:
- seven parsed PBA JSON files and their source PBA payloads;
- shared `Icon.pbw`, `LT_IconClasses.pbw`, and `widgetasset/icon/icon.pbw`;
- decoded standard fan/climate packages;
- nine decoded `class_menu_large` packages and their PBW strings.

This pass is based on the artifact currently available in the working session. It is not the expanded all-applet/SQLite workflow output.

## Findings: standard fan icon family

The standard fan assets are three distinct packages:

| Package | Bitmap | Canvas | RAMSES format | PBW type / parameter | Visual |
|---|---|---:|---:|---|---|
| `icon_Fan` | `icon_Fan_V01.png` | 84×84 | 2 (2 Bpp) | `eWidgetType_Icon`, `Icon_Default` | outline fan |
| `icon_Fan_filled` | `icon_Fan_filled_V01.png` | 84×84 | 5 (RGBA8) | `eWidgetType_Image`, `eParam_ImageId` | filled fan |
| `icon_Fan_Small` | `icon_Fan_Small_V01.png` | 84×84 | 5 (RGBA8) | image / image ID | smaller outline glyph |

The standard and filled assets are not merely two raster variants under one PBW contract: the recovered common `Icon.pbw` declares different widget types/parameter models for the outline and filled representations. That matters when reproducing native state changes: a host implementation may need to switch resource/widget representation, not just toggle a CSS fill.

## PBA observations: where the fan-like FID is used

The parsed PBA payloads show candidate FID `0x50000137` in:
- the first `LT_Button_SelectionBar.Icon` authored in `st_car_climate_2023_sb_haxn.pba`;
- `LT_Table_Climate_8_2_Manual.IconVentilation` in the climate main-player PBA;
- `LT_Slider_ClimateMenu_8_2.IconRight` in left/right/touch climate slider instances.

This is strong evidence that the FID is used for a ventilation/fan-related visual in the climate application. The parser labels the values as observed fixed64 wrapper low-32-bit candidates. It does not decode the global BMW resource-ID namespace.

The current artifact's `fan-applet-consumer-hits.txt` is empty: no literal package-name strings `icon_Fan`, `icon_Fan_filled`, or `icon_Fan_Small` were found in the scanned PBA payloads. This does not negate the FID references; it confirms that a string grep cannot perform the package join.

## Findings: menu-large artwork is a separate presentation class

Nine `class_menu_large` packages were decoded and visually inspected:

| Package | Artwork subject | Canvas |
|---|---|---:|
| `icon_Menu_Large_Fan` | fan | 114×114 |
| `icon_Menu_Large_Navigation` | navigation arrow | 114×114 |
| `icon_Menu_Large_Settings` | gear | 114×114 |
| `icon_Menu_Large_DriveSettings` | vehicle/drive setting | 114×114 |
| `icon_Menu_Large_LeftSeat` | seat | 114×114 |
| `icon_Menu_Large_RearSeatView` | rear-seat view | 114×114 |
| `icon_Menu_Large_RadioPresets` | radio presets | 114×114 |
| `icon_Menu_Large_ShortMessages` | messages | 114×114 |
| `icon_Menu_Large_MyModes` | My Modes | 114×114 |

All nine recovered PBWs identify an image widget and use `eParam_ImageId`; the artwork is presented as square, colored/gradient-backed tile imagery. The contact sheet makes the distinction from compact standard iconography clear. These are suitable candidates for large app/menu artwork, not for the small left navigation rail unless an actual app consumer proves that usage.

## State-pair conclusion

The visual and PBW evidence supports keeping these roles separate:

- `icon_Fan`: outline glyph candidate for an unselected/default state.
- `icon_Fan_filled`: filled glyph candidate for an emphasized/selected state.
- `icon_Menu_Large_Fan`: large colorful fan tile artwork, not the compact sidebar glyph.

The first two labels are plausible visual-state roles based on their names and appearance, but this pass has not found a consumer binding proving that BMW uses them as an inactive/selected pair in the sidebar. Do not treat the pairing as confirmed.

## Unresolved join and next steps

The PBA's `0x50000137` cannot be equated to either 128-bit `wbitmaps.res.ids` sidecar value by direct comparison. The icon package PBWs identify package-local bitmap names and image parameters, but the inspected payloads do not expose `0x50000137` as a literal alias.

The current extracted artifact does not contain `sqltext.db`, `sqlspeech.db`, or a global FID index; its `db/` directory is empty. Therefore this pass cannot resolve text FIDs or complete the global icon-FID join.

Next:
1. obtain a complete global FID/resource registry or the relevant runtime package index;
2. inspect the full `car_climate`, `car_seat`, `car_settings`, and `hmicommonapplet` PBA sets, including dynamic inputs and state transitions;
3. map each selection-bar text/icon input to its runtime caller and selected-state source;
4. only then finalize compact sidebar icon assignments.

## Implementation recommendation

For the current shell, retain the OEM fan outline/filled assets as a candidate pair and keep menu-large artwork out of the compact sidebar. Do not hard-code `0x50000137 → icon_Fan_filled` until the global FID join is established. This preserves the correct OEM visual families without overstating the unresolved resource mapping.
