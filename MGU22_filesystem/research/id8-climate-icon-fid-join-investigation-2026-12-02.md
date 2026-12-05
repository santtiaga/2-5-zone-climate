# ID8 climate icon FID join — investigation pass 12 (2026-12-02)

## Objective

Continue from the seven-file climate PBA audit and determine whether the PBA's 32-bit icon FIDs (notably `0x50000137`) can be joined directly to the decoded OEM `icon_Fan` / `icon_Fan_filled` packages.

## Evidence from the uploaded Actions artifact

The uploaded `mgu22-icon-resource-audit.zip` contains an inner `mgu22-icon-resource-audit.zip` with:
- seven parsed PBA payloads (all marked `OK`);
- decoded `icon_Fan`, `icon_Fan_filled`, `icon_Fan_Small`, AC and air-distribution bitmaps;
- source package `wbitmaps.res`, `wbitmaps.res.ids`, `widget.pbw` files;
- shared `Icon.pbw`, `LT_IconClasses.pbw` and `widgetasset/icon/icon.pbw`;
- PBA JSON and SHA-256 inventory.

The PBA parser reports values such as `0x50000137` as observed fixed64 wrapper low-32-bit candidates. This interpretation is based on the observed PBA wire representation; it is not a complete BMW FID schema.

## Repeated FID pattern

The climate PBA JSON gives the following repeated icon-FID uses:

| PBA component / instance | Parameter | FID |
|---|---|---:|
| `LT_State_SelectionBar` / first `LT_Button_SelectionBar` | `Icon` | `0x50000137` |
| `LT_Table_Climate_8_2_Manual` (two instances) | `IconVentilation` | `0x50000137` |
| `LT_Slider_ClimateMenu_8_2` (left/right/touch variants) | `IconRight` | `0x50000137` |

This establishes that `0x50000137` is reused for a ventilation/fan-related icon input across the climate navigation and climate player. It is the strongest semantic clue for this FID. It still does **not** prove that the FID resolves to the specific AssetDB package `icon_Fan_filled`.

Other selection-bar observations:

| Entry order | Text FID | Icon FID |
|---:|---:|---:|
| 1 | `0x20033398` | `0x50000137` |
| 2 | `0x20033468` | `0x50000911` |
| 3 | `0x20033470` | `0x5000002A` |
| 4 | `0x200365D8` | not authored |
| 5 | `0x200365E0` | not authored |
| 6 | `0x200365E8` | `0x5000002A` |

The repeated icon value in entry 3 and entry 6 is a direct authored PBA observation. The exact displayed labels still require resolving the text FIDs.

## AssetDB package cross-check

The audit's original AssetDB package data confirms three distinct fan bitmap identities:

| Package | Bitmap | Sidecar semantic ID | Canvas | Format |
|---|---|---|---:|---:|
| `icon_Fan` | `icon_Fan_V01.png` | `f08c872a9b341c7db2d134e3881aa81c` | 84×84 | 2 (two-channel payload) |
| `icon_Fan_filled` | `icon_Fan_filled_V01.png` | `c45ceebfd0bafbec826366307f2886bf` | 84×84 | 5 (RGBA8) |
| `icon_Fan_Small` | `icon_Fan_Small_V01.png` | `740c04ced5e50a226df6bbc50c3fd464` | 84×84 | 5 (RGBA8) |

Their `wbitmaps.res.ids` values are 128-bit semantic IDs. They are not numerically equal to the PBA's 32-bit candidate FID `0x50000137`. The PBWs name the package-local bitmap (for example `icon_Fan_V01.png`) and declare widget/image parameter types, but the inspected package files do not themselves expose the climate PBA's `0x50000137` value as a direct alias.

Consequently, a simple string search or equality comparison between PBA FIDs and `wbitmaps.res.ids` cannot establish the join.

## Filesystem-wide path investigation

The uploaded filesystem's `rootfs/id8/assetDB` Git tree was enumerated (11,937 entries; not truncated). It contains:
- 2,592 `.pbw` files;
- 3,185 `.res` files;
- 2,875 `.ids` sidecars;
- 310 `.attributes` files;
- 310 `.pbx` files.

No path named like a central `resource-index`, `fid-map`, or equivalent global FID manifest was found in that AssetDB tree. This is a path-name inventory result, not proof that no mapping exists in binary package metadata or runtime code.

The broader `rootfs/db` directory contains two SQLite LFS objects:
- `sqltext.db`: SHA-256 `2d721d0a8d9661e268ae487bae219ef381b1d9ee6fb8157a0f7d1f2968c55f7f`, 57,020,416 bytes.
- `sqlspeech.db`: SHA-256 `1dbf5caae618dca1755f5f73260b48414cad5029b0f97e1088b1b9eeb4aad95c`, 67,776,512 bytes.

These are plausible next sources for resolving the `0x200...` text FIDs; they are not yet evidence for resolving `0x500...` icon FIDs.

## Expanded audit prepared

The temporary workflow on this research branch has been expanded to:
1. parse every `*.pba` directly inside the `car_climate` applet directory, not just the four previously selected PBAs;
2. pull and package `sqltext.db` and `sqlspeech.db`;
3. emit SQLite table/view schema and column names into `db/sqlite-schema.txt`.

The workflow file was updated in commits `80d1c546fc98408176664bc5410e66360c0ab596` and `711be681a9544a43390790427551550837652866`. The latest code fixes the shell basename expansion in the all-PBA loop. No workflow run for the latest commit was visible at the time of this report; the existing run-list showed only earlier audit runs. The expanded artifact therefore remains pending manual workflow execution.

## Conclusion and next gate

Current status:
- **Confirmed:** `0x50000137` is a repeated climate ventilation/fan-related PBA icon input.
- **Confirmed:** OEM fan outline, filled and small bitmap packages are distinct 84×84 assets with distinct 128-bit sidecar IDs and PBW types.
- **Not yet confirmed:** `0x50000137` maps to `icon_Fan`, `icon_Fan_filled`, or another package.
- **Not yet confirmed:** the selected/inactive state pairing for the climate selection-bar fan entry.

Next gate is to run the expanded workflow, resolve text FIDs through SQLite if possible, and inspect PBA/widget runtime resource metadata or other compiled resource registries for the 32-bit icon FID. Do not change the app shell's icon mapping until this join is proven.
