# 2-5 Zone Climate

Custom climate-control app for BMW MGU (iDrive 7), developed from a clean repository.

## Project goals

- Provide an MGU-native climate interface with rotary-controller navigation.
- Control rear-zone temperature in the 16–28 °C range.
- Expose the rear-zone SYNC action separately from the temperature range.
- Reflect the vehicle's actual climate state; do not assume a command succeeded until the car reports the resulting state.
- Keep diagnostic tools separate from normal climate controls.

## Target vehicle

Initial development target: BMW G31 LCI 520d MHEV (2021), IHKA4 / diagnostic variant IHKA_G05.

The app must detect capabilities at runtime where possible. The initial target is not a claim that every G-series IHKA variant behaves identically.

## Planned structure

- `app/` — application entry point, HMI pages and navigation.
- `climate/` — climate state model and control adapters.
- `diagnostics/` — isolated IHKA diagnostic tools.
- `docs/` — protocol notes, signal provenance and test procedures.
- `tests/` — host-side tests for state transitions, limits and command encoding.

## Safety and evidence rules

1. Read-only observation is the default. No diagnostic command is sent merely by opening the app.
2. Every write or actuator command must be initiated by an explicit user action.
3. A command acknowledgement is not treated as proof that the requested physical position was reached; read back the reported state.
4. The rear temperature/air-volume actuator has a vehicle-observed working range of 0–70%. The 100% value is treated as a SYNC/special state, not as an ordinary end-stop. The UI and command layer must prevent accidental use of 100% as a normal target.
5. The candidate IHKA routine selector `0x17` (SGBD label `TEMPERATUR_LUFTVERTEILUNG_HINTEN`) and routine `A122` are documented as a hypothesis pending on-vehicle confirmation. No actuator command is considered validated until its request, response and physical effect are captured on the target car.

## Development stages

1. Establish the MGU app shell, build/packaging path and a simulator mode.
2. Map the available climate SOME/IP signals and distinguish requested state from reported state.
3. Implement the normal rear-zone UI using only verified interfaces.
4. Add the IHKA diagnostic page in read-only mode first.
5. Validate RoutineControl A122 and result reading on the target vehicle before enabling actuation.
6. Add capability checks, command interlocks, logs and regression tests.

## Current status (0.1.0)

- MGU app manifest and initial canvas UI shell are in place.
- Rear climate, IHKA status and About pages are scaffolded.
- Climate SOME/IP status interfaces are observed read-only; raw payloads are displayed without assuming units or enum meanings.
- IHKA diagnostic research and safety boundaries are documented in `docs/ihka-diagnostics.md`.
- A small host-side smoke test covers the raw climate state model (`node tests/state.test.js`).

No climate-control write, Tasu method call, diagnostic session or actuator command is implemented. The app has not yet been built or tested on an MGU head unit.
