# MGU22 climate applet — native plugin registration and recovered SOME/IP proxies

## Source files

The supplied `MGU_climate_upload.zip` contains the exact native applet XML:

`ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml`

The XML registers five plugin exports for AppletId `0x00000205`:

| Exported symbol | Implemented interface | Version | DebugIdentifier |
|---|---|---|---|
| ClimateAppletServices | hmiplugin::IHmiPluginBundle | 1.0.0.0 | car::climate::ClimatePluginBundle |
| ClimateApplet | IApplet | 1.0.0.0 | car::climate::ClimateApplet |
| CClimateAppletVariantClient | IHmiAppVariantClient | 1.0.0.0 | car::climate::CClimateAppletVariantClient |
| CarClimatePublish | IAppletPublish | 1.0.0.0 | car::climate::CClimatePublish |
| CAppletDeveloperSidPublish205 | IAppletPublish | 1.0.0.0 | CAppletDeveloperSidPublish |

The plugin bundle and variant client have `autostartDelay="0"`. The XML does not specify their methods, fields, topics or runtime data contract.

## Recovered climate SOME/IP proxy binaries

The raw, non-empty libraries were included in the supplied archive and have now been extracted and inspected:

| Library | Bytes | SHA-256 | Build ID |
|---|---:|---|---|
| `libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1` | 2,615,352 | `c4cb732aa7572ab781d3b367c5855847930ff96221a18f4db4790ec27c0de6fb` | `cb5e96d5839380e34f17f1427f65b2d46b73cd72` |
| `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1` | 1,726,504 | `6453ec3c1e1b22bd0adb76e0b60e9adb952acc93f20e84c4a1e50505c896d3df` | `14b1ab9163becc0bc75f43e0a667b46b1b47cbe7` |

Both are stripped AArch64 ELF shared objects. Their dependencies include CommonAPI-SomeIP, CommonAPI and vsomeip3.

The climate proxy contains the literal interface names:

- `de.bmw.infotainment.climate.Climate:v1_0`
- `de.bmw.infotainment.climate.Climate2:v1_1`

The ClimateMaster proxy contains generated deployment symbols for the `ClimateMaster:v1_0` interface.

## Rear climate structures found in the raw climate proxy

The generated symbols include:

- `StatusClimateFondWrapper`: rear-compartment mode, blower, air-injection, MAX A/C and left/right temperature status members.
- `ControlClimateFondWrapper`: rear left/right temperature, blower, mode, MAX A/C and air-injection control members.
- `StatusACFond2Wrapper`: 2-tier/3-tier rear status members, temperature targets, blower and air-distribution members.
- `ControlACFondWrapper`: 2-tier/3-tier rear control operation members.
- `StatusOperatingElementStratificationWrapper`: DR/PS operating-element stratification statuses; the wrapper is a read-only event/attribute with two 8-bit enum members.

The generated CommonAPI contracts identify `StatusClimateFondWrapper` and `StatusACFond2Wrapper` as read-only status event/attributes, while `ControlClimateFondWrapper` and `ControlACFondWrapper` are writable attributes (`setValueAsync` is present).

The ClimateMaster proxy also contains `requestStratificationTemperature` and `statusTemperatureStratification`. The recovered method signature takes an 8-bit `OperationZone` and a vector of `TemperatureStratification` structs; see [the detailed stratification contract](oem-climatemaster-stratification-contract.md). Their relationship to rear `AIC_FOND_SCHICHT_POT` remains unproven.

The climate proxy contains Sync deployments attached to `StatusACFrontWrapper` and `OperationACSpecialFunctionWrapper`, i.e. front A/C SYNC vocabulary. Their enum values are unresolved and they do not validate the user's observed rear 100% special state.

See [recovered rear-zone proxy contract](oem-climate-proxy-rear-contract.md) for the full generated member list and evidence boundaries.

## What this establishes — and what it does not

| Layer | Confirmed | Still unknown |
|---|---|---|
| Native applet XML | Plugin export names and interface types | Plugin implementation, methods and data contract |
| Raw climate proxy ELF | Two interface identifiers, generated rear status/control structures | Service/instance/event/method IDs, enum values and target-car availability |
| ClimateMaster proxy ELF | ClimateMaster request/status deployment symbols | Exact payload semantics and relation to the generic ClimateMenu slider |
| PBA/PBW | Child parameter mappings and Value-to-asset input | Upstream live data binding |

The presence of rear control structures does not prove that the production ClimateMenu slider uses them. Do not infer that `CarClimatePublish` publishes `Value` until the native publish/provider path is traced.

## Hmi8 scan evidence

The full filesystem inventory and ELF scan report show 3,087 ELF files scanned. The scan found these climate identifiers inside `ivi_fs/rootfs/usr/bin/Hmi8`:

- `ClimateAppletServices`
- `ClimateApplet`
- `CClimateAppletVariantClient`
- `CarClimatePublish`
- `CAppletDeveloperSidPublish205`
- `ClimatePluginBundle`
- `car::climate::`
- `car_climate`
- `ClimateMaster`
- `ClimateMenu`

The same scan found `ClimateMaster`, `airBlowLevel` and `temperatureAbsolute` in the recovered ClimateMaster proxy, and `ClimateMaster` in `IPALucy`.

This is string evidence only. The raw Hmi8 binary is not part of `MGU_climate_upload.zip`; previous Hmi8 symbol/disassembly reports remain the basis for the applet method analysis. The Hmi8 string hits do not prove that Hmi8 implements every registered plugin export rather than loading or registering them.

## Next binary-analysis steps

1. Map each rear wrapper to the owning `Climate` or `Climate2` interface.
2. Decode the generated deployment objects and constructor writes; do not label fields as service/event IDs until validated.
3. Recover field serialization order, primitive widths and enum values.
4. Trace `ClimateAppletServices` and `CarClimatePublish` through Hmi8 and the provider.
5. Correlate the provider with the production PBA/PBW input path.
6. Add optional app watchers only after the actual interface catalog confirms the field names and target-car availability.

No ECU, service ID, event ID, field unit or vehicle-control command is inferred solely from the XML or symbol names.
