# 2.5 Zone Climate

A custom climate-control app for BMW MGU (iDrive 7), built from scratch.

## Project goals

- Provide an MGU-native climate interface with rotary-controller navigation.
- Control rear-zone temperature in the 16–28 °C range.
- Expose the rear-zone SYNC action separately from the temperature range.
- Reflect the vehicle's actual climate state; do not assume a command succeeded until the car reports the resulting state.
- Keep diagnostic tools separate from normal climate controls.

## Target vehicle

Initial development target: BMW G31 LCI 520d MHEV (2021), IHKA4 / diagnostic variant IHKA_G05.

The app must detect capabilities at runtime where possible. The initial target is not a claim that every G-series IHKA variant behaves identically.

## Project structure

- `climate_state.js` — climate state model; `climate_scale_geometry.js` — tested 45-degree rear temperature tick geometry; `catalog_grabber.js` — read-only SOME/IP catalog capture helper; `someip_interpreter.js` — schema-tolerant catalog profiler. App helper modules are kept at the app root because the MGU packer treats subdirectories as data archives.
- `diagnostics/` — isolated IHKA diagnostic tools (planned).
- `docs/` — protocol notes, signal provenance and test procedures, including `climate-signals.md`.
- `tests/` — host-side tests for state transitions, limits and command encoding.
- `main.js`, `app.json` — MGU application entry point and manifest.

## MGU runtime and build

The app uses the public [iDrive Custom Apps MGU App Kit](https://github.com/cauliflowermossgrape/idrive7-apps).
The build workflow checks out that project at a pinned revision, stages this app under
`apps/zone_climate`, runs its `build.py --preview-only`, and launches its stubbed-HMI
preview. The upstream kit's `kit/runtime` files are packaged as `./kit/*` in the staged
application; they are not duplicated in this repository.

The preview build does **not** contain BMW's `oap-sdk`, does not create an installable
`.mgu` package and does not prove that the target car exposes every declared climate signal.
A real installable build still requires the SDK extracted from the target head unit and
validation against that unit's SOME/IP interface catalog.

## MGU22 visual system

The application shell and browser preview follow a shared MGU22-oriented visual system:
- deep blue-black background with a restrained vertical/radial luminance gradient;
- translucent graphite surfaces with fine cool-grey separators and subtle faceted highlights;
- high-contrast neutral typography, with secondary labels kept deliberately quiet;
- ice-blue as the primary interaction/focus accent; blue and red are reserved for cooling/heating semantics, while warning/error colours remain status-only;
- horizontal page navigation and a consistent content surface; diagnostic tools remain separate from the normal climate screen.

This is an app-level design system inspired by the visual language of BMW iDrive 8 / MGU22, not a pixel-exact reproduction of proprietary BMW HMI resources. OS 8.5 / QuickSelect layouts are not treated as the target. The round climate slider's mesh, texture, radius and animation appearance remain a separate research task and are intentionally not used to define the global design language.

See [MGU22 UI design system](docs/mgu22-ui-design-system.md) for tokens, component rules and implementation boundaries.

## SOME/IP catalog grabber

The **Catalog grabber** page provides an explicit `Grab catalog` action. It reads `/etc/oap/someip/someip-interfaces.json`, validates that it is a JSON object, copies the original bytes unchanged to `ctx.dataDir/someip-interfaces.json`, and writes `someip-interfaces.grab.json` with capture time, size, SHA-256 and top-level keys. The action never writes to the source file. After capture, `someip_interpreter.js` traverses the JSON structure and reports object/array counts, common keys, candidate interface/service records, and explicit ID/version fields with their original JSON paths. It does not infer unknown enum meanings or claim that a catalog declaration is a live provider. The output path is shown on screen so the file can be retrieved from the app data directory using the user's existing MGU access method. The app does not upload or transmit the file. Access to the system source path must be verified on the target head unit; permission errors are shown in the app rather than silently ignored.

## Safety and evidence rules

1. Read-only observation is the default. No diagnostic command is sent merely by opening the app.
2. Every write or actuator command must be initiated by an explicit user action.
3. A command acknowledgement is not treated as proof that the requested physical position was reached; read back the reported state.
4. The observed operating range of the rear temperature/air-volume actuator is 0–70%. The 100% value is treated as a SYNC/special state, not as an ordinary end-stop. The UI and command layer must prevent accidental use of 100% as a normal target.
5. The candidate IHKA routine selector `0x17` (SGBD label `TEMPERATUR_LUFTVERTEILUNG_HINTEN`) and routine `A122` are documented as a hypothesis pending on-vehicle confirmation. No actuator command is considered validated until its request, response and physical effect are captured on the target car.

## Development stages

1. Establish the MGU app shell, build/packaging path and a simulator mode.
2. Map the available climate SOME/IP signals and distinguish requested state from reported state.
3. Implement the normal rear-zone UI using only verified interfaces.
4. Add the IHKA diagnostic page in read-only mode first.
5. Validate RoutineControl A122 and result reading on the target vehicle before enabling actuation.
6. Add capability checks, command interlocks, logs and regression tests.

## Current status (0.1.9)

- MGU manifest and canvas UI shell are scaffolded.
- Rear climate temperature strip uses 25 selectable marks for 16.0–28.0 °C at 0.5 °C steps. A shared geometry helper now produces true 45-degree parallelograms with a constant one-pixel visible gap; only the inward-facing edge of each end mark is beveled. The MGU renderer uses anti-aliased convex polygons, and the browser preview uses the same dimensions and end-cap rules. This is a geometry implementation, not yet a pixel-verified reconstruction of the OEM bitmap/shader output.
- Rear climate, IHKA status and About pages are present.
- The signal monitor now distinguishes waiting, provider-available, live and setup-error states using the result returned by the MGU kit's `signals.watch()`.
- A manual SOME/IP catalog grabber and schema-tolerant explorer are implemented; actual read permission and file retrieval still require on-car validation. The explorer intentionally labels results as structural candidates until the real catalog schema is examined.
- Raw signal payloads are displayed without assuming units or enum meanings. Additional read-only fields include cabin temperature, front A/C functions, MAX A/C and zone temperature setpoints.
- The app's build workflow uses a pinned upstream MGU App Kit revision and runs a preview-only build plus a stubbed-HMI render.
- IHKA diagnostic research and safety boundaries are documented in `docs/ihka-diagnostics.md`.
- Host-side tests cover the raw climate state model/catalog JSON validation (`node tests/state.test.js`) and temperature-strip polygon geometry (`node tests/climate_scale_geometry.test.js`). Both are run in the MGU preview workflow.

No climate-control write, Tasu method call, diagnostic session or actuator command is implemented. A preview build is not an installable MGU package and the app has not been tested on the target head unit. Declared climate signal fields still require validation against the car's actual SOME/IP catalog. Their interfaces are marked optional so a missing field does not block installation.


Browser preview 0.1.9 adds a Round slider lab for scrubbing the extracted ID8 `progress_u_Scale` and `outline_round_u_Scale` curves. The circular drawing is explicitly provisional; OEM ring geometry and touch mapping remain unresolved.


Browser preview 0.1.9 expands the round-slider lab with separate progress, outline, reflection and edit-glow layers plus adjustable widget opacity inputs. Layer relationships and the reflection multiply are sourced from the decoded PBW/PBX; SVG artwork and shader-to-radial adaptation remain provisional.


The Round slider lab includes a division shader inspector exposing `NumSegments`, `u_Scale`, and `u_Opacity`. Its 1D alpha-mask plot follows the recovered `fx_divisions` equations; the SVG radial tick arrangement remains provisional because the OEM ring mesh and bitmap payloads are not yet present in the repository.


## OEM MGU22 / ID8 research

The canonical source-derived HMI research, evidence reports, decoders, extracted assets and firmware filesystem are maintained together on the single research branch **research/mgu22-research-consolidation**. Start with the [research index](research/README.md), the [branch consolidation record](research/BRANCH_CONSOLIDATION.md), and the [MGU22 filesystem inventory](MGU22_filesystem/README.md). The extracted filesystem is stored under **MGU22_filesystem/extracted/** using Git LFS.

Current StageBackground and blur investigation:
- [StageBackground runtime values, PBA state evidence and offscreen blur findings](research/materials/oem-id8-stage-runtime-and-blur-export-followup-2026-12-05.md)
- [StageBackground, SuperStack gradient and blur shader pipeline](research/materials/oem-id8-stage-background-and-superstack-blur-pipeline.md)
- [Temporary Git LFS source export workflow](.github/workflows/export-mgu22-prototyping-blur.yml)

Research workflow policy:
- Commit every material finding, correction, decoder, extracted asset and investigation summary to **research/mgu22-research-consolidation**; do not create another topic-specific research branch.
- Keep commit messages explicit about what changed, what was learned and the next unresolved task.
- Preserve the existing **MGU22_filesystem/** LFS tree in this branch; do not re-upload or relocate it.
- Keep main, the working Native Shell branch and the preserved functional app separate from source-research commits.
- Keep serialized defaults, resolved runtime values, strong interpretations and unresolved hypotheses explicitly distinguished.
