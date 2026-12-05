# ID8 climate applet and shared navigation resource trace — 2026-12-02

## New source-level discovery

The extracted filesystem contains a dedicated applet tree:

```text
ivi_fs/rootfs/usr/share/hmi/data/ro/applet/
```

Relevant directories include `car_climate` (27 PBA files), `car_seat` (12), `car_settings` (15) and `hmicommonapplet` (10). This gives us the actual application composition layer to connect with AssetDB resources, rather than relying only on icon filename guesses.

## Climate applet PBA targets

The following original PBA files are present under:

```text
MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/applet/car_climate/
```

| PBA | Likely role from filename | LFS SHA-256 | Bytes |
|---|---|---|---:|
| `st_car_climate_2023_sb_haxn.pba` | Climate side-bar composition candidate | `19523f753318536c602109da28e16c9e356794fec700e60df5a00b39f59a8832` | 666 |
| `st_car_climate_2023_bar_haxn.pba` | Climate bar composition | `1d1ae1a3cb3c69b8d190a8d8eec57502f415baf4a35f926f44c1b79a8f89c19f` | 2,933 |
| `st_car_climate_2023_main_player_haxn.pba` | Main climate player composition | `a86eed33e61077513f864356730c8822e3f6869fb85c02669bec5d3691e57d17` | 7,886 |
| `st_car_climate_2023_settings_haxn.pba` | Climate settings composition | `d3b3b6f02d19dbb8fd78f77c1579aac8b92a1d57371ce1a5d877a5d70c3d0a8a` | 1,450 |
| `st_car_climate_2023_personal_preferences_haxn.pba` | Climate personal preferences composition | `50cbb154043be11c14cb9eb233cd9d82d659e7919a2815624e18ff75d98ee212` | 3,719 |

These values are Git LFS pointer metadata, not decoded PBA content. In particular, `sb` is a strong sidebar candidate based on its name but its internal structure has not yet been inspected.

## Shared HMI navigation PBA targets

The common applet package contains:

```text
ivi_fs/rootfs/usr/share/hmi/data/ro/applet/hmicommonapplet/
```

| PBA | LFS SHA-256 | Bytes |
|---|---|---:|
| `hmicorefunctionbar.pba` | `96248b21faa5eedf1cb48e226a5003c426906f050264bef1bcec3f2c24441e82` | 538 |
| `hmicoremenu.pba` | `e2bc359a6b486f6c69ee9c952d37638aa86c261a2d149acdfc2b1f4d88e9ba88` | 989 |
| `hmicoregeneral.pba` | `95be50e8faa4d150d2b2c20fd3ff22ac346f1b5e595c77a2ac415cfef84d5f87` | 973 |

These are high-priority candidates for understanding global function-bar/menu behavior and how compact navigation icons are consumed.

## Existing structural parser

The research branch already contains `tools/inspect_mgu_pba_instances.py`, a structural protobuf-wire reader for the observed PBA subset. It extracts:

- PBA name and root inputs;
- component instances and child widget names;
- child-to-instance parameter mappings;
- authored parameter overrides;
- observed fixed64 wrapper fields 68/69 as candidate resource FIDs, without claiming their global semantics.

This is preferable to a raw `strings` scan: it can reveal the actual widget instances and authored resource identifiers used by the applet. The parser explicitly documents its schema limitations and preserves unknown data as raw hex.

## Resource family distinction

The icon AssetDB is divided into presentation-class roots such as `class_default`, `class_menu_large`, `class_status`, `class_hud` and `class_ID8_2_large`. The 84×84 `class_default/icon_Fan` and `icon_Fan_filled` pair is visually confirmed. The separate `class_menu_large/icon_Menu_Large_Fan` is a dedicated large-menu resource (29,815-byte RES payload) and must not be assumed to be the compact climate sidebar icon.

## Next steps

1. Recover and structurally parse `st_car_climate_2023_sb_haxn.pba` first; resolve each child widget and its parameter/resource FIDs.
2. Parse `hmicorefunctionbar.pba` and `hmicoremenu.pba` to identify global compact navigation/function-bar consumers.
3. Join observed PBA resource FIDs against AssetDB `wbitmaps.res.ids` and common Icon/IconClass definitions.
4. Compare the climate sidebar's actual icon family and dimensions with the standard and menu-large fan assets.
5. Repeat for seat, media and vehicle settings apps only after the common navigation contract is clear.

## Evidence boundary

Confirmed: applet directory structure, exact PBA filenames, Git LFS object hashes/sizes, and presence of the PBA structural parser.

Not yet confirmed: PBA component names, resource FID values, icon family bindings, selected/active state conditions, or exact visual consumer mapping. No sidebar icon substitutions should be made solely from these filename candidates.


## Audit workflow preparation

The temporary icon-audit workflow has been extended to copy and structurally parse the four high-priority climate PBAs (`sb`, `bar`, `main_player`, `settings`) plus `hmicorefunctionbar`, `hmicoremenu` and `hmicoregeneral`. It will emit source PBAs, parser JSON and readable summaries into the artifact. The workflow file is updated in the research branch; a new run for that workflow revision has not yet been observed, so no PBA instance/FID conclusions are claimed here.
