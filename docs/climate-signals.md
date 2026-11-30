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
- Does not send SOME/IP field writes or IHKA RoutineControl commands. The separate vehicle-profile layer uses the App Kit ReadOnlyDiag wrapper for UDS 22 F1 50 ECU discovery and physical 22 F1 90 VIN reads only.

## Required target-car validation

1. Capture the full payload of `ClimateMaster.statusTemperature` with front and rear zones at distinct setpoints.
2. Identify the actual `operationZone` values for the rear zones, if the signal exposes them.
3. Compare the reported setpoints with the iDrive/ISTA display while changing one zone at a time.
4. Only then add a normalized zone model to the UI.

The E-Sys NCD/CAFD backup does not by itself prove the runtime SOME/IP payload structure or the operation-zone enum mapping.
