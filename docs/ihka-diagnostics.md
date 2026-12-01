# IHKA diagnostics — research notes

## Target

Initial vehicle: BMW G31 LCI 520d MHEV (2021). SVT identifies the climate ECU base variant as
`IHKA4`; the diagnostic family used for the current research is `IHKA_G05`.

## Candidate routine

The public SGBD description for `IHKA_G05` lists routine `A122` (`KLAPPENMOTOREN_POSITIONEN`)
with selector `0x17` named `TEMPERATUR_LUFTVERTEILUNG_HINTEN`.

Candidate request shape reconstructed from the SGBD routine argument table:

```
31 01 A1 22 17 XX
```

This is a protocol reconstruction, not a captured ISTA request and not validated on the target car.
The routine's result table includes rear air-distribution and rear mixed-air actual-position fields,
but the exact field corresponding to the ISTA actuator test still needs correlation.

## Position semantics — do not assume

Vehicle observation supplied during development:
- 0–70% is the working range.
- 100% is a SYNC/special state, not an ordinary mechanical end-stop.

Therefore normal UI targets must be constrained to 0–70%. The app must not send 100% as a
normal position command. The UI should represent SYNC as its own explicit operation only after
the correct vehicle-side command has been identified and validated.

## Required validation before actuation is enabled

1. Capture the complete ISTA actuator-test request and response for the rear temperature/air-volume
   flap at each relevant position.
2. Correlate the physical actuator movement with the `0x17` selector and all relevant result fields.
3. Confirm the RoutineControl stop and result-request sequence from the actual SGBD and/or capture.
4. Verify behavior on the target vehicle with the engine/ignition state and vehicle stationary.
5. Add strict bounds, explicit confirmation, timeout handling, read-back and an audit log.

## Experimental first-pass test implementation

The app now has a separately isolated experimental writer. It uses the pinned App Kit Diag
transport directly; ReadOnlyDiag remains unchanged and is still used for discovery and VIN reads.

The manually armed test page sends one physical request to discovered ECU address 0x78. The slider can issue integer positions throughout 0–70; the table below lists only the three reference positions used by the SYNC interlock:

```
31 01 A1 22 17 XX
```

Candidate values implemented from the working table:

| UI target | XX |
|---|---:|
| 0% | `00` |
| 35% | `23` |
| 70% | `46` |
| SYNC | `64` |

The writer requires a discovered IHKA entry at 0x78 and an explicit Arm action before the first test command. After a positive ordinary response, the temperature slider remains armed for subsequent user touch/release actions; the separate SYNC action requires a fresh Arm action. Transport-level retries are disabled. The page displays the raw positive/negative response or timeout. The current parser accepts only a positive response beginning `71 01 A1 22 17`; a shorter `71 01 A1 22` response is classified as unexpected. This response shape is implementation-specific and still requires a target-car/ISTA capture. An accepted response does not prove that the flap physically reached the requested position. The exact IHKA variant and selector
semantics are still not independently confirmed by a captured target-car exchange.

For the first vehicle test, keep the car safely stationary, ignition on, and observe the rear flap.
Start with a small/known target, then compare the reported response and physical movement. Do not
send SYNC until ordinary position commands have been observed and the meaning of `0x64` is confirmed.
No automatic retries are performed, to avoid repeating an actuator command after an uncertain result.


## Exact target-vehicle evidence from the E-Sys backup

The supplied `backup_bmw.zip` was reopened and verified. Its E-Sys report records current/last I-Step `S15A-24-07-530` and shipment `S15A-20-11-528`.

SVT record for the climate ECU:

- Base variant: `IHKA4`
- Physical diagnostic offset: decimal 120 = `0x78`
- Bus: `IK_CAN`
- HWEL: `000051C7_001_000_000`
- CAFD: `000051C9_004_028_002`
- BTLD: `0000AC95_001_009_012`
- SWFL: `000051C4_001_057_001`

The DTC report labels the ECU `IHKA_G05` and records `80130B — AC-LIN2 No communication` in its 2025-09-06 snapshot. This supports the current diagnostic-family lead but does not validate the A122 routine.

The IHKA NCD in the backup is `CAFD_000051C9_004_028_002.ncd` (811 bytes; SHA-256 `34d77c1787eff4e1a918a5996ef9023833e675548279eb37dea9f287e5709db9`).

The same SVT identifies `BDC_BODY3` at physical offset `0x40`, on `SYSTEMBUS_ETHERNET`, with seven CAFD records in the backup. Their NCDs are indexed in `docs/ihka-research-consolidation-2026-12-01.md`. These NCD bytes are not a substitute for the matching CAFD/FDL parameter dictionary.

## Current writer behavior — exact implementation, not validation

The current app contains an experimental writer in `ihka_actuator.js` and an isolated `IHKA test` page in `main.js`. This supersedes older README wording that implied no writer existed.

- Startup vehicle identification is read-only: functional ECU discovery uses UDS `22 F1 50`; VIN reads use physical `22 F1 90`.
- The IHKA test page initializes the TASU transport but sends no actuator routine until the user arms the test.
- The test slider maps 16–28 °C (0.5 °C steps) linearly to integer positions 0–70. This is an experimental UI mapping, not a measured OEM temperature-to-flap calibration.
- A slider touch/release issues the request after a 500 ms debounce. After a positive ordinary response the slider remains armed for subsequent user changes.
- A timeout or negative response locks the page until the user explicitly presses Arm/Recover.
- Transport retries are disabled.
- The response parser currently accepts a positive reply only when it begins `71 01 A1 22 17`. The exact response record must be checked against an actual ISTA/target-car capture.
- The writer does not issue RoutineControl stop (`31 02`) or result (`31 03`) requests and does not read back the physical flap position.

The SYNC prerequisite is intended to require an accepted reference position of 0%, 35% or 70%, followed by a fresh Arm action. The code now only satisfies this prerequisite for those three exact reference values; an arbitrary intermediate slider value cannot unlock SYNC.

A positive UDS acknowledgement remains only an ECU routine acknowledgement. It does not establish physical movement, position feedback or a valid calibration.

## Evidence still required

Before the writer is used on the target vehicle, correlate the exact SGBD routine definition with the backed-up IHKA CAFD, capture the complete ISTA request/response and result fields, and observe physical movement while stationary. Keep SYNC blocked until the `0x64` value and its effect are confirmed. The 0–70% working range and 100% special-state interpretation remain the user's observed working model, not an independently decoded transfer function.
