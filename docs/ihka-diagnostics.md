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

Until then, this application remains read-only. Do not copy the candidate bytes into a live diagnostic
tool or send them to the car based only on this note.
