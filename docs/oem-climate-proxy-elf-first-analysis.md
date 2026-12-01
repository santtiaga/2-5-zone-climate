# MGU22 Climate native SOME/IP proxies and dummy PBA — first binary analysis

Date: 2026-12-01  
Source: user upload `MGU_climate_upload.zip`  
Research branch: `research/mgu22-resource-id-joins`

## Input integrity and recovered files

The uploaded ZIP passes `ZipFile.testzip()` (no CRC error). It contains the following source files:

| File | Size | SHA-256 |
|---|---:|---|
| `hmicoredummyid8.pba` | 441,199 | `24ddf56b6f6dfe5f1be9c06f0cc8191881e053d5658ef9887025089be8b51e25` |
| `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1` | 1,726,504 | `6453ec3c1e1b22bd0adb76e0b60e9adb952acc93f20e84c4a1e50505c896d3df` |
| `libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1` | 2,615,352 | `c4cb732aa7572ab781d3b367c5855847930ff96221a18f4db4790ec27c0de6fb` |
| `car_climate.xml` | 1,404 | `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171` |

The ZIP contains both ELF files twice in different collected paths; the hashes and sizes match. Some additional paths end in zero-byte `.so` entries, which are symlink placeholders or archive representation artefacts, not the usable binaries. The two non-zero ELF files above are the actual files analyzed.

Both binaries are ELF64 little-endian AArch64 GNU/Linux shared objects and are stripped. Their dynamic dependencies include:
- `libCommonAPI-SomeIP.so.3.2.3`
- `libCommonAPI.so.3.2.3`
- `libvsomeip3.so.3`
- standard C++/C runtime libraries.

The `SONAME` values are:
- `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1`
- `libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1`

## Proxy library: `climate.proxy.someip`

The binary contains CommonAPI-SomeIP address/interface strings for two interfaces:

- `de.bmw.infotainment.climate.Climate:v1_0`
- `de.bmw.infotainment.climate.Climate2:v1_1`

This confirms that the library is not merely a generic runtime dependency: it contains generated proxy material for BMW climate interfaces. At this stage the interface strings are confirmed, but the complete method/property inventory for these two interfaces has not yet been recovered.

## Proxy library: `climatemaster.proxy.someip`

The binary contains the CommonAPI-SomeIP interface identity:

- local address: `local:de.bmw.infotainment.climate.climatemaster.ClimateMaster:v1_0:1`
- interface: `de.bmw.infotainment.climate.climatemaster.ClimateMaster:v1_0`

The binary's generated deployment symbol strings expose a substantial ClimateMaster contract. Confirmed request/deployment names include:

- `requestAirBlowLevel` (`airBlowLevel`)
- `requestAirBlowStyle` (`airBlowStyle`)
- `requestAirDistribution` (`airDistribution`)
- `requestAirDistributionDirection` (`airDistributionDirection`)
- `requestAirDistributionIndirect` (`airDistributionIndirect`)
- `requestTemperature` (`temperatureAbsolute`)
- `requestDeltaTemperature` (`temperatureDelta`)
- `requestAutoMode` (`autoMode`)
- `requestClimateSystemOn` (`climateSystemOn`)
- `requestAirCondAC` (`airCondAC`)
- `requestAirCondMaxAC` (`airCondMaxAC`)
- `requestBlowerSequenceProgram` (`blowerSequenceProgram`)
- `requestOpenAirDistribution` (`openAirDistribution`)
- seat heating/cooling, stratification, neck heating and arm-support requests
- rear climate default/lock requests
- surface heating and air-quality scent requests.

Confirmed status/deployment names include:

- `statusAirBlowLevel`
- `statusAirBlowStyle`
- `statusAirCondAC`
- `statusAirCondMaxAC`
- `statusAirDistribution`
- `statusAirDistributionDirection`
- `statusAirDistributionIndirect`
- `statusAutoMode`
- `statusClimateSystemOn`
- `statusClimateUpdateAutomatic`
- `statusTemperature`
- `statusTemperatureStratification`
- `statusBlowerSequenceProgram`
- `statusAvailableAirBlow`
- `statusAvailableTemperature`
- `statusAvailableAirConditioning`
- `statusAvailableAirDistribution`
- `statusAvailableSeatClimate`
- `statusAvailableSteeringWheelHeating`
- `statusAvailableSurfaceHeating`
- `statusClimateFeaturesAvailability`
- additional seat, rear-climate, surface-heating and air-quality statuses.

The strings also contain operated/status callback names such as `airBlowLevelOperated`, `temperatureOperated`, `deltaTemperatureOperated`, `airDistributionOperated`, and `climateSystemOnOperated`.

**Important limitation:** these are generated CommonAPI/SOME-IP interface/deployment identifiers found in the binary. They establish the existence and names of API operations/attributes and data deployment types. They do not, by themselves, reveal the numeric SOME/IP service/instance/method/event IDs, full struct field semantics, units, valid enum values, or whether a particular operation is available on every vehicle configuration. Those require deeper ELF analysis and/or the matching Franca/FIDL deployment/catalog.

## `car_climate.xml`: HMI applet registration

The XML registers five plugins under bundle path `car_climate`, all with AppletId `0x00000205`:

- `ClimateAppletServices` — `hmiplugin::IHmiPluginBundle`
- `ClimateApplet` — `IApplet`
- `CClimateAppletVariantClient` — `IHmiAppVariantClient`
- `CarClimatePublish` — `IAppletPublish`
- `CAppletDeveloperSidPublish205` — `IAppletPublish`

This confirms the HMI applet's registration names and interfaces. The upload does **not** contain the corresponding HMI plugin shared object(s), only the XML registration descriptor and the two SOME/IP proxy libraries. Therefore the plugin's implementation methods and the exact bridge from applet data to ClimateMaster proxy calls remain to be recovered.

## `hmicoredummyid8.pba`: ClimateMenu evidence

The PBA parses as a protobuf-wire-format resource. The top-level state at the relevant record is `LT_State_ClimateMenu_8_2`.

It contains two standard `LT_Slider_ClimateMenu_8_2` instances:
- `LeftSlider`, instance/focus value `12884902201` (`0x300000019`)
- `RightSlider`, instance/focus value `12884902202` (`0x30000001A`)

Each child exposes the same parent fields:
- `Text`
- `TextBig`
- `IconLeft`
- `IconRight`
- `Value`
- `RightButtonFID`
- `LeftButtonFID`

The left slider's authored initial `Text` is `Sehr Schwach` (“very weak”). The right slider's authored initial text bytes decode to a non-readable mixed-language string in this parser pass; it is not interpreted. The PBA contains two occurrences of `LT_Slider_ClimateMenu_8_2` and no occurrence of `LT_Slider_ClimateMenu_8_2_Touch`.

This is new contextual evidence that the two sliders may represent a low-to-high intensity control, but it does not yet prove the controlled physical quantity. In particular, the `ClimateMaster` API's `requestAirBlowLevel` / `statusAirBlowLevel` is a plausible candidate to investigate, not a confirmed join. The PBA's `Value` is still not explicitly linked to a named SOME/IP attribute in the source bytes examined so far.

The focus/instance values above are PBA widget identifiers. Do not treat them as SOME/IP method IDs or command FIDs.

## What this establishes / what remains open

Established:
1. The user-provided archive includes the exact dummy PBA and both previously inventoried climate proxy ELF libraries.
2. One proxy binary exposes `Climate:v1_0` and `Climate2:v1_1`.
3. The second exposes a generated `ClimateMaster:v1_0` API with explicit blower-level, blower-style, temperature and air-distribution request/status identifiers.
4. The dummy PBA has two standard ClimateMenu sliders; the left one has an authored label meaning “very weak”.
5. The HMI applet registration XML names the plugin entry points and AppletId `0x205`.

Not established:
1. Which ClimateMaster attribute/event feeds each `ClimateMenu.Value`.
2. Whether the sliders are fan/blower level, air-distribution strength, or another intensity setting.
3. Numeric SOME/IP IDs, deployment details, enum values and units.
4. The native HMI plugin implementation binary and its call graph.

## Next analysis steps (avoid repeating completed work)

1. Parse all relevant PBA parameter records and determine whether any hidden source/parameter reference exists beyond the visible `Value` field.
2. Extract all generated interface metadata and demangle/decode relevant ELF strings, focusing on `requestAirBlowLevel`, `statusAirBlowLevel`, `airBlowLevelOperated`, and their deployment types.
3. Recover SOME/IP service/instance/method/event IDs from deployment constants, relocation references and generated proxy code if possible.
4. Search the complete filesystem dump for the registered HMI plugin shared object(s) named by `car_climate.xml` or matching `ClimateApplet`/`CarClimatePublish`.
5. Only claim the ClimateMenu slider mapping once a direct data binding or runtime call path connects the PBA parameter to a ClimateMaster member.

## Reproduction commands

```bash
file libde.bmw.infotainment.climate*.so*
readelf -h libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1
readelf -d libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
strings -a libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1
```
