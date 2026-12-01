# Climate SOME/IP signal map — working notes

This document records public MGU-app evidence used to expand the read-only monitor. It is not a BMW protocol specification and does not replace a capture from the target G31.

## Public implementation evidence

The public [idrive7-cockpit-plus app manifest](https://github.com/Hyperionism/idrive7-cockpit-plus/blob/0ba2af68b4fe4c4825b2db2f69dab174cc617209/apps/id7_cockpit_plus/app.json) declares the following climate fields as read/subscribe (`rs`):

- `ClimateMaster.statusClimateSystemOn`
- `ClimateMaster.statusAirCondAC`
- `ClimateMaster.statusAirCondMaxAC`
- `ClimateMaster.statusTemperature`
- `Climate2.statusTemperatureInside`
- `Climate2.statusACFront`
- `Climate2.statusACFrontFunctions`
- `Climate2.statusAirConditionDRStatus`
- `Climate2.statusActualValuePowerACCompressor`

The upstream [iDrive Custom Apps eDrive implementation](https://github.com/cauliflowermossgrape/idrive7-apps/blob/23e128fc4c92d7803ba6daf32ef7c543de31a1d7/apps/edrive/main.js) also subscribes to `ClimateMaster` and `Climate2` signals.

## Payload shapes seen in public code

The cockpit-plus implementation parses the following members:

| Signal | Members parsed by that implementation |
|---|---|
| `ClimateMaster.statusClimateSystemOn` | `operationZone`, `airConditioningOn` |
| `ClimateMaster.statusAirCondAC` | `operationZone`, `acButton` |
| `ClimateMaster.statusAirCondMaxAC` | `operationZone`, `maxAirConditioning` or `maxAC` |
| `ClimateMaster.statusTemperature` | `operationZone`, `targetTemperature` |
| `Climate2.statusTemperatureInside` | `temperatureInside` |
| `Climate2.statusAirConditionDRStatus` | `statusBlowerSettingDR`, `statusAirInjectionManifoldProgramDR` |
| `Climate2.statusActualValuePowerACCompressor` | `actualValuePowerACCompressor` |

For `statusTemperature`, public examples show list entries such as
`{ operationZone: 'DRIVER', targetTemperature: 21.5 }`. The same implementation's
zone preference code knows `DRIVER`, `PASSENGER` and `ALL_ZONES`; it does **not**
establish the rear-zone identifiers for this G31.

The cabin-temperature decoder in that repository documents a candidate conversion for
`Climate2.statusTemperatureInside` (raw 0–250, 0.1 °C per step plus 6.0 °C, 255 invalid).
This project deliberately keeps that signal raw until it is checked against the target car.

## What this project does

- Subscribes read-only to the additional fields above.
- Displays raw values, truncating only the on-screen string if it is unusually long; the state model retains the full received value.
- Does not infer rear-left/rear-right from `operationZone` values.
- The SOME/IP climate monitor subscribes read-only and does not write climate fields. The application separately contains an experimental, manually armed IHKA RoutineControl writer on the isolated IHKA test page; see `docs/ihka-diagnostics.md`.

## Required target-car validation

1. Capture the full payload of `ClimateMaster.statusTemperature` with front and rear zones at distinct setpoints.
2. Identify the actual `operationZone` values for the rear zones, if the signal exposes them.
3. Compare the reported setpoints with the iDrive/ISTA display while changing one zone at a time.
4. Only then add a normalized zone model to the UI.

The E-Sys NCD/CAFD backup does not by itself prove the runtime SOME/IP payload structure or the operation-zone enum mapping.


## Additional rear-zone structures found in the raw native proxy ELF

The recovered `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1` contains the interface strings `de.bmw.infotainment.climate.Climate:v1_0` and `de.bmw.infotainment.climate.Climate2:v1_1`, plus generated rear-climate wrapper symbols. The exact binary provenance and member list are recorded in [the rear proxy contract](oem-climate-proxy-rear-contract.md).

The important generated structures are:

- `StatusClimateFondWrapper`: rear mode, blower, air injection, MAX A/C and left/right rear temperature status members.
- `ControlClimateFondWrapper`: rear left/right temperature, blower, mode, MAX A/C and air-injection control members.
- `StatusACFond2Wrapper` / `ControlACFondWrapper`: 2-tier/3-tier rear-zone status and control vocabulary.
- `StatusOperatingElementStratificationWrapper`: DR/PS operating-element stratification status members.

These are native proxy type/member names. They are not yet a complete runtime signal catalogue: service ownership, event/method IDs, enum values, payload field order and availability on the target G31 still need to be decoded or captured. The app does not yet subscribe to these candidate rear structures.

### Stratification and rear-zone mapping

The DR/PS stratification wrapper is not explicitly named for the rear compartment. The rear `ControlClimateFondWrapper` member list does not contain a member explicitly named rear stratification. The separate ClimateMaster API has `requestStratificationTemperature` and `statusTemperatureStratification`, but no direct mapping to `AIC_FOND_SCHICHT_POT` has been established.

The proxy also contains generated `StatusSync` and `OperationSync` types. Their numeric enum values and relationship to the user's observed rear 100% special state are unresolved. Do not equate these types with UDS selector `0x17` or candidate byte `0x64`.

The app's signal list should be expanded only after the generated proxy ownership and the target head unit's actual SOME/IP catalog have been joined. Do not add guessed event names to the manifest: one invalid field can cause a subscription setup failure.


### CommonAPI access semantics and SYNC scope

Further inspection of the same proxy's embedded template strings distinguishes the generated access contracts:

- `StatusClimateFondWrapper` and `StatusACFond2Wrapper` are represented by CommonAPI event and read-only-attribute templates.
- `ControlClimateFondWrapper` and `ControlACFondWrapper` are represented by CommonAPI attributes with `setValueAsync` and `getValueAsync` symbols. These are writable proxy attributes, not merely passive data structures.
- `StatusOperatingElementStratificationWrapper` is a read-only event/attribute with two 8-bit enum members (DR and PS).

The proxy's Sync deployments are explicitly attached to `StatusACFrontWrapper` and `OperationACSpecialFunctionWrapper`. That is front A/C SYNC vocabulary; it does not validate the separate rear flap's 100% special-state or candidate UDS byte `0x64`.

The application intentionally does not write these SOME/IP attributes. Their owning interface, field serialization, enum meanings, availability on the target G31 and safe command semantics must be established before any control path is added.
