# Hmi8 ClimateProvider and filesystem cross-check

Date: 2026-12-01  
Branch: `research/mgu22-resource-id-joins`  
Scope: reconcile the previously supplied Hmi8 disassembly reports with the uploaded MGU22 filesystem tree. This is a path/metadata cross-check; it is not a new disassembly of the Hmi8 executable.

## Executive summary

The Hmi8 reports and the filesystem inventory are consistent with a native climate applet hosted by Hmi8 and backed by the ClimateMaster CommonAPI/SOME/IP proxy. The filesystem contains the climate applet registration descriptor, the production climate PBA resources, the ClimateMaster and general Climate proxy packages, and the shared ID8 climate widget PBWs.

A bounded filename/path audit did **not** identify a standalone HMI plugin shared object whose filename contains `ClimateApplet`, `CarClimatePublish`, or `car_climate`. This is not evidence that the plugin implementation is absent: the registration descriptor names plugin classes, not necessarily ELF filenames, and implementation code may be part of Hmi8 or another generically named library. The Hmi8 binary itself was previously identified by an ELF-magic scan and contains the applet/bundle registration strings.

## Filesystem observations

The recursive repository tree for `research/mgu22-resource-id-joins` contains:

- Applet registration descriptor:
  `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml`
- Production and related climate applet PBA resources under:
  `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/applet/car_climate/`
  including `st_car_climate_2023_main_player_haxn.pba`, the 2023 bar/selection-bar resources, personal-preference pages, settings pages and climate overlays.
- Shared ID8 climate widgets under:
  `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/`
  including the ClimateBar, ClimateMenu, manual/automatic climate table, round climate slider and climate state widgets.
- Climate proxy package metadata and library entries in multiple collected filesystem roots (`ROOT_rootfs`, `ext_fs`, `ivi_fs`, `oap_fs`). The package metadata is duplicated across roots and must not be counted as independent implementations.
- The ClimateMaster and general Climate proxy libraries are known from the separate user-provided ELF archive and prior ELF analysis. In the filesystem tree, some library entries are represented by LFS pointers or symlink placeholders; path presence alone does not mean the binary bytes were decoded in this pass.

The path audit searched the complete recursive Git tree for climate-named ELF/shared-library paths and climate applet/resource paths. It found the applet XML, climate PBA/PBW assets and proxy package entries, but no separately named ClimateApplet/CarClimatePublish plugin ELF. This is deliberately phrased as a filename/path result, not a symbol-level proof of absence.

## Hmi8 provider evidence carried forward

The previously examined Hmi8 ELF reports identify these build-specific functions:

| Function | Address | Size |
|---|---:|---:|
| `ClimateApplet::onInitialize()` | `0x7c62690` | `0x50` |
| `ClimateApplet::createActivities()` | `0x7c627a0` | `0xae4` |
| `ClimateApplet::getAppletXmlFiles() const` | `0x7c63284` | `0xbe8` |
| `ClimateProvider::ClimateProvider()` | `0x7c660e4` | `0xddc` |

The reported `onInitialize()` calls the provider constructor and stores the provider pointer in the applet object. The reported string set includes the `ACTIONURI_CAR_CLIMATE` service bind, acquisition of `IDevCarClimateMaster` through the HMI plugin registry, and the `No DevClimateMaster` error.

The provider constructor body has **not** yet been disassembled in the available repository evidence. Therefore we still do not know the exact proxy acquisition sequence, event subscriptions, callback registration order, or whether the applet uses the ClimateMaster proxy directly versus a plugin wrapper.

The Hmi8 resource method reports 28 identifiers below `applet/car_climate/`. They are HAXN resource/bundle identifiers, not proven literal XML filenames. The filesystem does contain a matching production climate PBA family, but the complete one-to-one resolution of every HAXN identifier to a physical resource remains a separate join.

## Interpretation boundaries

1. Applet XML plugin class names are not ELF filenames.
2. A path-name scan cannot prove that a class is not statically linked into Hmi8 or loaded from a generically named shared library.
3. Presence of a proxy library or generated API symbol does not prove that the climate applet subscribes to a particular attribute.
4. The ClimateMenu `Value` to `requestAirBlowLevel/statusAirBlowLevel` mapping remains a candidate only. No direct PBA-to-provider-to-proxy data-flow edge has been recovered.
5. The filesystem tree includes LFS pointers and symlink placeholders; path metadata is not a substitute for reading and hashing the actual ELF payload.

## Conclusions

- **Confirmed:** the uploaded filesystem tree contains the climate applet descriptor, production climate PBA resources, shared ID8 climate widget resources and package metadata for the climate proxy family.
- **Confirmed from prior ELF reports:** Hmi8 owns a `ClimateProvider` object as part of the `ClimateApplet` lifecycle and requests the `IDevCarClimateMaster` plugin interface.
- **Not confirmed:** the standalone binary/module implementing the registered HMI plugin classes.
- **Not confirmed:** constructor-level subscriptions, callback wiring and the mapping of specific PBA values to ClimateMaster status/request members.
- **Not confirmed:** any numeric SOME/IP service, instance, method or event IDs from the deployment objects.

## Next investigation

1. Obtain or recover the actual Hmi8 disassembly range `0x7c660e4..0x7c66ec0` and decode the constructor's call/relocation graph.
2. Inspect the Hmi8 symbol/relocation references to the ClimateMaster proxy and plugin registry. Separate calls made by Hmi8 from calls made by the generated proxy library.
3. Inspect the exact `car_climate.xml` contents and its plugin loader conventions alongside other applet XML descriptors; determine how class names are resolved to implementations.
4. Compare the ClimateProvider status callbacks with the DevClimateMaster setter/status symbol list, starting with AirBlowLevel, temperature, recirculation and auto mode.
5. Keep the ClimateMenu slider-to-AirBlowLevel association explicitly marked as a hypothesis until a direct call/data-flow or runtime trace proves it.

## Research summary

This pass closes a repository-structure question, not the provider call graph: the expected climate applet and widget assets are present in the filesystem, while a separately named HMI plugin ELF was not found by path. The most valuable next artifact remains the Hmi8 constructor disassembly, not another broad filename scan.
