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

The manually armed test page sends one physical request to discovered ECU address 0x78:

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

The writer requires a discovered IHKA entry at 0x78, an explicit arm action before each command,
and disables transport-level retries for the write. It displays the raw positive/negative response
or timeout. A positive `71 01 A1 22` means the ECU accepted the routine request; it does not prove
that the flap physically reached the requested position. The exact IHKA variant and selector
semantics are still not independently confirmed by a captured target-car exchange.

For the first vehicle test, keep the car safely stationary, ignition on, and observe the rear flap.
Start with a small/known target, then compare the reported response and physical movement. Do not
send SYNC until ordinary position commands have been observed and the meaning of `0x64` is confirmed.
No automatic retries are performed, to avoid repeating an actuator command after an uncertain result.
