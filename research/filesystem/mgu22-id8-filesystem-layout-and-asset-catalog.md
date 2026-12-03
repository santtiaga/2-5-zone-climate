# MGU22 filesystem layout and ID8 asset catalog

**Research date:** 2026-12-03  
**Primary source:** `mgu22_ihka_report.zip` → embedded `text_resources.json` → `swfk_0000a6b1_007_023_004/file-inventory.json`; companion source: `ivi_fs/rootfs/usr/share/hmi/data/ro/project.ini` extracted into the same report.  
**Scope:** filesystem topology, resource-store separation, package inventory and the climate-specific subset. This report is about paths and metadata; it does not claim that every listed package is used by a particular PBA or active vehicle configuration.

## 1. Evidence and scope boundaries

The SWFK internal `file-inventory.json` contains **14,380 entries**: **11,287 files** and **3,093 directories**. It reports no case-insensitive path collisions. This is an inventory of the `swfk_0000a6b1_007_023_004` root, not the entire 4.8-GB extracted firmware corpus.

The companion HMI collection report describes a separate collection scope: 3,638 ZIP entries, including 403 PBA files, 1,157 PBW files, 443 RES files, 366 IDS files, 88 PBX files and 77 mesh-attribute files. The report's HMI archive is indexed, but the report ZIP itself contains inventory and extracted text metadata rather than all original source payloads. Do not conflate its 3,638 entries with the 14,380-entry SWFK inventory.

The standalone `mgu_file_inventory.txt` is a `file(1)` output with 3,172 lines; it is useful for file-type spot checks, but it is not the authoritative complete SWFK tree listing. The 14,380-entry JSON is the stronger source for the SWFK path counts and SHA-256 metadata.

## 2. Two distinct ID8 resource stores

The SWFK inventory separates two major directories:

| Directory | Files | Key contents |
|---|---:|---|
| `id8/assetDB/` | 9,272 | Static icon packages, Baukasten illustrations/backgrounds, and high-detail 3D assets |
| `id8/widgetasset/` | 1,714 | Deliverable HMI widgets and their scenes, meshes, effects, bitmaps and sidecars |

### `assetDB`

Its main branches are `icons`, `high`, `00_Baukasten`, `06_Apps`, `04_Navigation`, `05_LiveCar`, `EEW`, `02_Media`, `03_Communication` and `tile_background_dummy`.

The inventory reports:

- `icons/`: 4,572 files — 1,524 each of `widget.pbw`, `wbitmaps.res` and `wbitmaps.res.ids`.
- `high/3D/Assets/`: 2,472 files — 309 PBW packages with 309 PBX scenes, 309 mesh-attribute sidecars, 927 RES files and 618 IDS sidecars.
- `00_Baukasten/`: 1,428 files — 476 each of PBW, RES and IDS.

These patterns are useful for choosing a decoder: icon `wbitmaps.res` packages are not the same observed package shape as the full scene-based `widgetasset` deliveries. The current inventory records sizes and SHA-256 values, not the binary payloads themselves.

### `widgetasset`

The inventory contains 248 `.pbw`, 203 `.pbx`, 201 `.attributes`, 616 `.res`, 415 `.ids` and 31 PNG files under this root. There are 200 package directories with `scene.pbx`; 194 are under `deliveries/`. The remaining widgetasset packages include supporting assets such as seat overlays, blur panels/backgrounds and media backgrounds.

## 3. Climate package family

The inventory contains **17 scene-based climate widget packages** under `id8/widgetasset/deliveries/`:

- `Weather/id8_weather_climatebar`
- `climatebarbuttons/id8_ClimateBarButton1zone`
- `climatebarbuttons/id8_ClimateBarButton2zone`
- `climatecontrol/id8_climatecontrol`
- `climatecontrol/id8_climatecontrol_menutouchfeedback`
- `climatedrawertoggle/id8_climatedrawertoggle`
- `climatemenubackground/id8_climatemenubackground`
- `climateplayer/id8_climatePlayer_automatic`
- `climateplayer/id8_climatePlayer_automatic_steeringwheel`
- `climateplayer/id8_climateplayer_manual`
- `climateplayer/id8_roundtouchfeedback`
- `climateseparator/id8_climateseparator`
- `climatesliderbuttoncursor`
- `climatesliderround/id8_climate_slider_round`
- `climatesliderround/id8_climate_slider_round_air`
- `panel/id8_panel_climate_drawer`
- `panel/id8_panel_climatearea`

Two additional climate-related widgetasset directories have no `scene.pbx` in this inventory: `climate_slider_round_button` and `WeatherBackground_ClimatebarFX`. Their presence should not be mistaken for another full scene-based widget package.

Separate climate-related `assetDB` families are also present:

- `high/3D/Assets/ContentPreview/IllustrationDynamic/IS_all/` includes `Dynamic_Climate_Fan`, `Dynamic_Climate_FreshAir`, `Dynamic_Climate_Recirculation`, `Dynamic_Climate_Sync`, `Dynamic_Climate_AutoRecirculation`, `Dynamic_Climate_DepartureTime`, `Dynamic_Climate_Ionisation`, `Dynamic_ClimateControl_StartingEngine` and several fragrance states.
- `icons/class_default/` includes climate control, air distribution/recirculation/fresh-air, climate slider arrows/plus/minus, fan, seat heating/cooling/ventilation, steering-wheel/seat combination, temperature and rear-seat icons. The machine-readable catalog records these as *name-based candidates*; their use by any particular applet is not established by the path alone.

The source inventory records each file path, byte size and SHA-256 value. Those hashes can be used to verify a later recovered payload; this report does not include or reproduce the binary resources.

## 4. HMI loader configuration and display profile

The extracted `ivi_fs/rootfs/usr/share/hmi/data/ro/project.ini` contains explicit loader roots:

```ini
[global.subdirs]
widgetasset
assetDB

[widget.subdirs]
widget
widget/generated
widget/development
```

It also defines a configuration inheritance chain:

- `config.common` → `common`
- `config.vehicles` inherits `common` and uses `vehicles/widgetasset/vehicles`
- `config.common_id8` inherits `vehicles` and adds `common/id8` plus `common/id8/ic_hud`
- `config.bmw_id8` inherits `common_id8`, applies BMW coding flags and uses BMW text/speech databases, fonts and color registries

The profile `[config.bmw_id8_display12_3_1920x720_Rueko]` sets the 1920×720 display coding flag and `resolution_width=1920`, but `resolution_height=640`. The source comment explicitly calls this a workaround to use 3:1 assets on 1920×720 displays until 8:3 assets are ready. This is a verified HMI configuration detail, not proof that every runtime surface is rendered at 1920×640 or that a browser preview should blindly adopt that size.

The same `project.ini` has `[assetbuild.ignoreoutputfiles]` patterns for `*.res.ids` and `*.res.attributes` under `widgetasset` and `assetDB`, with a comment that RAMSES resource import generates these as temporary information. That indicates these sidecars are build/import metadata rather than a universal runtime payload requirement; preserve them for reverse-engineering, but do not assume they are deployed runtime resources in every installation.

## 5. What this establishes — and what it does not

**Observed:** distinct `assetDB` and `widgetasset` roots; package/file counts; directory families; exact climate widgetasset package names; exact source profile and its resolution workaround; file sizes and SHA-256 values in the SWFK inventory.

**Strong interpretation:** `widgetasset/deliveries` is the primary source tree for full scene-based ID8 widgets, while `assetDB` provides reusable icons, Baukasten imagery and high-detail illustration assets. The folder split and project configuration support this interpretation, but do not prove every runtime lookup path or loading order.

**Unresolved:** exact PBA → widgetasset/assetDB joins for every applet; which climate icon variants are selected under each coding flag; the binary format details and decoded pixels of all `wbitmaps.res` assets; full package payloads for all 14,380 inventory entries; and exact runtime display transforms for the 1920×720 Rueko profile.

## 6. Next filesystem investigation steps

1. Build a deterministic PBW/PBA reference resolver and connect applet child-widget names to exact `widgetasset` package paths. Keep ambiguous basename matches as a set, not a guessed single result.
2. Recover the actual bytes for a small representative `assetDB/icons/class_default` package and one `high/3D/Assets` package; compare their `wbitmaps.res` / RES headers against the already validated RAMSES 27.0.140 climate decoder before adapting it.
3. Decode a small group of climate icons (for example fan, air distribution, seat heating and climate slider arrows) and verify each `.ids` → TOC hash join, dimensions, channels and payload bounds.
4. Compare the 17 climate widgetasset packages with the production climate PBA and mark each relationship as observed, joined, inferred or unresolved.
5. Keep `main` and `work/mgu22-native-climate-shell` untouched while this filesystem research remains on the research branch.

## Source files and reproducibility

- `mgu22_ihka_report.zip` → `mgu22_ihka_report/README_REPORT.txt`
- `mgu22_ihka_report.zip` → `mgu22_ihka_report/text_resources.json` → `swfk_0000a6b1_007_023_004/file-inventory.json`
- `mgu22_ihka_report.zip` → `mgu22_ihka_report/text_resources.json` → `ivi_fs/rootfs/usr/share/hmi/data/ro/project.ini`
- `mgu_file_inventory.txt` (partial `file(1)` listing; use only for corroborating spot checks)
- `BMW_MGU22_Main_Climate_Manual_Automatic_Research_2026-12-01.zip` (focused manual/automatic climate package sources)
- `BMW_MGU22_ID8_Climate_Resource_Research_2026-12-01.zip` (validated RAMSES bitmap/effect identity joins)
- `Archive_id8_panel_.zip` (focused panel widget resources)