# ID8 cross-applet resource-FID distribution and system palette audit — pass 16 (2026-12-02)

## Scope and reproducibility

This pass re-opened the nested `mgu22-global-id8.zip` from the existing Library archive `mgu22-id8-all-applet-pbas_2.zip`. The nested ZIP contains 6,406 entries. The scan was limited to entries ending in `.pba` for the three previously identified 32-bit little-endian values, and decoded the shared `system_colorregistry.pbc` as protobuf wire data.

The outer archive SHA-256 recorded in the previous audit is `8020f82f78c892e2e32ab3d1c6aef457e8dfd6dcf9dbece3625e5d1754169751`. The current scan counted exact four-byte sequences; it did not treat a byte hit as a proven semantic reference.

## 1. Exact occurrence counts

| Candidate | PBA files | Total byte occurrences | Interpretation |
|---|---:|---:|---|
| `0x50000137` | 8 | 15 | Reused across climate and non-climate applets |
| `0x5000002A` | 14 | 20 | Broad cross-applet reuse |
| `0x50000911` | 1 | 1 | Only climate Selectionbar PBA in this archive |

### `0x50000137` per-file distribution

- `applet/car_seat/seathaxn.pba` — 1
- `applet/all/car_seat/seathaxn.pba` — 1
- `applet/all/car_climate/st_car_climate_2023_main_player_haxn.pba` — 5
- `applet/all/car_climate/st_car_climate_2023_sb_haxn.pba` — 1
- `applet/all/car_charging/charginghaxn.pba` — 1
- `applet/all/car_mymodes2/moments_happykids_haxn.pba` — 1
- `applet/all/ipaapplet/ipa.pba` — 4
- `applet/all/hmidummyapps/hmicoredummyid8.pba` — 1

The climate main-player PBA remains the strongest semantic anchor: its decoded authored overrides identify `0x50000137` as the `IconVentilation` value. The selection-bar PBA also contains it. The additional occurrences demonstrate reuse, but this pass does not assign meanings to the seat, charging, My Modes, IPA or dummy-HMI occurrences.

### `0x5000002A` per-file distribution

- `car_parking/parkingfunctionbarhaxn.pba` — 1
- `car_parking/parkingpbahaxn.pba` — 1
- `car_parking/parkingselectionhaxn.pba` — 2
- `devicelistapplet/communicationdevicelist.pba` — 1
- `car_climate/st_car_climate_2023_sb_haxn.pba` — 2
- `car_mymodes2/st_car_mymodes2_moments_vitalize_sb_haxn.pba` — 1
- `car_mymodes2/st_car_mymodes2_moments_powernap_sb_haxn.pba` — 1
- `car_mymodes2/st_car_mymodes2_mymodesplayersb_haxn.pba` — 2
- `car_fesrueko/fesruekohaxn.pba` — 4
- `ipaapplet/ipa.pba` — 1
- `car_personalization/personalizationhaxn.pba` — 1
- `alexaapplet/alexa_main.pba` — 1
- `mppapplet/mpp.pba` — 1
- `car_parkingruko/parkingrukofunctionbarhaxn.pba` — 1

The spread is too broad to infer a single semantic role from the numeric value alone. It may be a shared asset reference, but only a structured consumer-to-resource join can establish that.

## 2. System color registry decoded values

Source: `mgu22-global-id8/ivi/common/id8/widget/system_colorregistry.pbc` (253 bytes).

The registry contains ten generic tokens and these RGBA values:

| Token | RGBA hex |
|---|---|
| `COLOR_BLACK` | `#00000000` |
| `COLOR_BLACK_TRANSLUCENT` | `#00000000` |
| `COLOR_BLUE` | `#FFFF0000` |
| `COLOR_GREEN` | `#FF00FF00` |
| `COLOR_RED` | `#FF0000FF` |
| `COLOR_WHITE` | `#FFFFFFFF` |
| `COLOR_YELLOW` | `#FF00FFFF` |
| `COLOR_GRAY25` | `#FF3F3F3F` |
| `COLOR_GRAY50` | `#FF7F7F7F` |
| `COLOR_GRAY75` | `#FFBEBEBE` |

**Byte-order caution:** the table preserves the four-byte values as serialized in the PBC. The apparent channel order is not normalized to CSS/RGB here. In particular, do not read `COLOR_BLUE` or `COLOR_RED` as conventional CSS hex until the runtime's channel interpretation is established. The black and translucent-black entries also serialize identically in this small registry, so their semantic distinction may be supplied by another layer or may be a registry quirk.

This confirms that `system_colorregistry.pbc` is a generic palette, not a dedicated Selectionbar state palette. It does not reveal the missing `ImportTextClass_ColorAsExternal_Selectionbar_Primary` provider.

## 3. What this changes

- The ventilation FID is demonstrably reused beyond the climate applet; its climate semantic anchor remains valid, but the numeric ID should not be described as a unique fan-package identifier.
- `0x5000002A` is even more broadly reused and should remain an unresolved candidate until the PBA component/parameter context is decoded.
- The system registry is now decoded to exact serialized RGBA bytes, but its channel order and Selectionbar relevance remain unproven.
- No new evidence supports an outline-to-filled swap for the regular Selectionbar button.

## 4. Next investigation targets

1. Resolve the PBA nested override contexts for the non-climate `0x50000137` and `0x5000002A` occurrences, preserving component name, child widget, parameter name and full wrapper field path.
2. Locate the missing Selectionbar-primary color provider in another filesystem root or generated runtime package.
3. Join the climate PBA FIDs to the extracted AssetDB/RES/IDS package index rather than relying on matching names or raw byte patterns.
4. Keep the prototype unchanged until the OEM state/color delivery is established.
