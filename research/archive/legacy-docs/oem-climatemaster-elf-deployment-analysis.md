# ClimateMaster ELF — deployment-symbol and package analysis

Date: 2026-12-01  
Input: user-provided `MGU_climate_upload.zip`  
Branch: `research/mgu22-resource-id-joins`

## Verified package identity

The package control metadata inside the upload identifies both binaries as BMW closed-source IuK catalog interface packages for Service Pack 21:

- `libde.bmw.infotainment.climate.proxy.someip3.2.3-54.1`
- `libde.bmw.infotainment.climate.climatemaster.proxy.someip3.2.3-54.1`

Both report package version `1:54.1.1+gitr104+f110949-r0.1`, architecture `cortexa76-cortexa55`, OE package group `iuk-interfaces`, and dependencies on CommonAPI C++ 3.2.3, CommonAPI-SomeIP 3.2.3, and vsomeip 3.5.0 or later. Their `.list` metadata confirms the real ELF files are installed under `/usr/lib/` with the unversioned SONAME path as a symlink to the `.1` file. The zero-byte files in the collection are archive representations of these symlink entries; they are not alternate binaries.

## ELF structure

The actual non-zero binaries were checked with `file`/ELF headers and `readelf`:

| Binary | Bytes | SHA-256 | ELF |
|---|---:|---|---|
| `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1` | 1,726,504 | `6453ec3c1e1b22bd0adb76e0b60e9adb952acc93f20e84c4a1e50505c896d3df` | ELF64, little-endian, AArch64 |
| `libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1` | 2,615,352 | `c4cb732aa7572ab781d3b367c5855847930ff96221a18f4db4790ec27c0de6fb` | ELF64, little-endian, AArch64 |

The dynamic dependencies in both libraries include `libCommonAPI-SomeIP.so.3.2.3`, `libCommonAPI.so.3.2.3`, and `libvsomeip3.so.3`. Both binaries retain dynamic symbol tables despite being stripped of ordinary local/debug symbols.

## ClimateMaster generated deployment objects

The `ClimateMaster` library exports **109 GLOBAL OBJECT symbols** whose names end in `Deployment`. All 109 are 24-byte objects in ELF section index 24, which `readelf -SW` identifies as `.bss` (`NOBITS`). This is significant:

- The symbols are genuine exported generated deployment objects, not just incidental printable strings.
- Their initial contents are not stored in the file because they reside in `.bss`.
- Runtime initialization code populates them; interpreting a deployment object by reading 24 bytes at its file offset would be incorrect.
- The constructor uses GOT relocations to address these named objects and writes 64-bit constants and a byte field into them. The exact C++ field layout and meaning of each constant still need to be established against the matching CommonAPI generated-code/runtime version before assigning numeric SOME/IP IDs.

Relevant exported object names and ELF virtual addresses:

| Deployment symbol suffix | ELF virtual address |
|---|---:|
| `requestAirBlowLevel_acceptanceDeployment` | `0x28e6f0` |
| `requestAirBlowLevel_airBlowLevelDeployment` | `0x28e708` |
| `statusAirBlowLevelDeployment` | `0x28ea68` |
| `airBlowLevelOperated_statusAirBlowLevelDeployment` | `0x28e2a0` |
| `requestAirBlowStyle_acceptanceDeployment` | `0x28e6c0` |
| `requestAirBlowStyle_airBlowStyleDeployment` | `0x28e6d8` |
| `statusAirBlowStyleDeployment` | `0x28ea50` |
| `airBlowStyleOperated_statusAirBlowStyleDeployment` | `0x28e288` |
| `requestTemperature_acceptanceDeployment` | `0x28e2b8` |
| `requestTemperature_temperatureAbsoluteDeployment` | `0x28e2d0` |
| `statusTemperatureDeployment` | `0x28e738` |
| `temperatureOperated_statusTemperatureDeployment` | `0x28e090` |
| `requestDeltaTemperature_acceptanceDeployment` | `0x28e4f8` |
| `requestDeltaTemperature_temperatureDeltaDeployment` | `0x28e510` |
| `statusAirDistributionDeployment` | `0x28ea08` |
| `statusAirDistributionDirectionDeployment` | `0x28e9f0` |
| `statusAirDistributionIndirectDeployment` | `0x28e9d8` |
| `statusBlowerSequenceProgramDeployment` | `0x28e8b8` |

The symbol names establish that the generated proxy has distinct method argument/acceptance deployment objects and status/operated deployment objects. They do not yet establish the exact SOME/IP IDs.

## Constructor / relocation cross-reference

The dynamic relocation table contains GOT entries resolving to the named deployment objects. For example, the following GOT slots resolve to the AirBlowLevel-related symbols:

- `0x28dd68` → `requestAirBlowLevel_acceptanceDeployment`
- `0x28dff8` → `requestAirBlowLevel_airBlowLevelDeployment`
- `0x28dd80` → `statusAirBlowLevelDeployment`
- `0x28dc40` → `airBlowLevelOperated_statusAirBlowLevelDeployment`

The `.init_array` points to a large AArch64 initialization routine at `0x2fae0`, which writes initial values into many of these objects through their GOT-resolved addresses. For the AirBlowLevel objects, the routine writes a common 64-bit constant to method/attribute deployment records and a separate byte field. These values are retained as raw disassembly evidence; they are **not labelled as method/event IDs yet**.

This is the next tractable reverse-engineering task: recover the concrete generated deployment type layout from the exact CommonAPI-SomeIP runtime/build revision and then decode the initialized object fields. CommonAPI's public deployment specification distinguishes interface service IDs, method IDs, and attribute getter/setter/notifier IDs; that distinction must be preserved during decoding. See [CommonAPI-SOMEIP deployment specification](https://github.com/COVESA/capicxx-someip-tools/blob/master/org.genivi.commonapi.someip/deployment/CommonAPI-SOMEIP_deployment_spec.fdepl).

## Applet package versus proxy package

The two ELF files are **IuK CommonAPI/SOME-IP interface proxy packages**. The `car_climate.xml` file separately registers the HMI applet plugin entry points (`ClimateAppletServices`, `ClimateApplet`, `CClimateAppletVariantClient`, `CarClimatePublish`, and `CAppletDeveloperSidPublish205`) under AppletId `0x205`.

The uploaded collection does not include a corresponding applet implementation ELF. The manifest shows that the source filesystem archives scanned were `ivi_fs.zip`, `ext_fs.zip`, `ROOT_rootfs.zip`, and `oap_fs.zip`; however, the collection script only extracted filenames matching climate-related shared-library/configuration patterns. Therefore, the absence of an HMI plugin binary from this upload is **not proof** that no such binary exists in the original filesystem archives. The next search must inspect shared objects under the HMI applet/plugin directories and/or search their embedded strings for the registered exported symbol names.

## Impact on the ClimateMenu hypothesis

The dummy PBA has two `LT_Slider_ClimateMenu_8_2` instances, and the left slider has authored text `Sehr Schwach`. The ClimateMaster proxy exposes `requestAirBlowLevel` and `statusAirBlowLevel` deployment objects. This makes blower level a stronger candidate than before, but no direct PBA-to-ClimateMaster binding has been found. The semantic mapping remains **unproven**.

## Reproduction

```bash
readelf -h libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
readelf -SW libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
readelf -Ws libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
readelf -rW libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
llvm-objdump -d libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
```

All input file hashes and exact package metadata are retained in the uploaded `MGU_climate_upload.zip` manifest and the preceding report `docs/oem-climate-proxy-elf-first-analysis.md`.
