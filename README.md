# 2.5 Zone Climate

A custom climate-control app for BMW MGU / iDrive 7 and MGU22 / iDrive 8, built from scratch.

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
- `ihka_actuator.js` — isolated experimental IHKA RoutineControl writer; `vehicle_profile.js` — read-only ECU discovery and VIN identification.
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
- deep charcoal background with restrained vertical/radial luminance and graphite surfaces;
- translucent graphite surfaces with fine cool-grey separators and subtle faceted highlights;
- high-contrast neutral typography, with secondary labels kept deliberately quiet;
- vermilion orange (#FB5326) for focus and selection; blue and red are reserved for cooling/heating semantics, while warning/error colours remain status-only;
- horizontal page navigation and a consistent content surface; diagnostic tools remain separate from the normal climate screen.

This is an app-level design system inspired by the visual language of BMW iDrive 8 / MGU22, not a pixel-exact reproduction of proprietary BMW HMI resources. OS 8.5 / QuickSelect layouts are not treated as the target. The round climate slider's mesh, texture, radius and animation appearance remain a separate research task and are intentionally not used to define the global design language.



#

The Native Shell background/surface refinement adds layered charcoal illumination, a continuous graphite workspace plane, restrained edge glints/faceting and source-scoped `Content_Button_Background` (`#060D13`) for OEM-control examples. Global window materials remain reconstructed project CSS; no shared OEM background texture or universal surface shader has yet been confirmed. Details and evidence boundaries: [Native Shell visual refinement](docs/mgu22-native-shell-visual-refinement-2026-12-03.md). The consolidated StageBackground, PanelBackground, shared app-chrome and icon findings are documented in [MGU22 visual composition and icon architecture](docs/mgu22-visual-composition-and-icon-architecture-2026-12-03.md).

## Verified OEM resource extraction (2026-12-03)

The focused MGU22 export now hydrates and inspects the BMWTNAutomotive font family and the default ID8 ColorRegistry. The extracted `colorregistry.ptc` contains 948 color definitions; climate tokens and their source hash are recorded in `research/mgu22_colorregistry_default_climate_tokens.json`. Font metadata and hashes are in `research/mgu22_font_family_inventory.json`. The Adaptive/Sport/My Mode registry variants are exported but still require decoding. Proprietary font binaries are not copied into the public browser preview; their metrics are used as evidence for future typography work.

The original `icon_Fan` and `icon_Fan_filled` bitmaps have been decoded from RAMSES resources (ARGB1555 and RGBA8888 respectively), and their sidecar identities are recorded in `research/mgu22_fan_icon_resource_join.json`. The two source states are shown in the Native Shell OEM Controls study and used directly inside illustrative DirectTouchButton controls (default and filled/selected examples). The RAMSES sidecar IDs are not PBA FIDs, and production navigation/state bindings remain pending; the current button pairing is a visual example, not a confirmed BMW PBA state binding. See [OEM font, color and icon resource join](docs/mgu22-oem-font-color-icon-resource-join.md).

See [MGU22 UI design system](docs/mgu22-ui-design-system.md) for tokens, component rules and implementation boundaries. The native MGU22 rear-zone proxy findings are recorded in [the rear proxy contract](docs/oem-climate-proxy-rear-contract.md), and the combined IHKA/MGU22 research checkpoint is in [the IHKA research consolidation](docs/ihka-research-consolidation-2026-12-01.md).

## OEM panel material lab (2026-12-03)

A standalone research-only WebGL page now exercises the three independent ID8 panel material families using decoded PTC colors, source RGB masks, original vertex/fragment shader sources, and the exported main-surface mesh vertex arrays.

- [Open the OEM panel material lab](https://santtiaga.github.io/2-5-zone-climate/mgu22-panel-materials-lab.html)
- Source page: `web-preview/mgu22-panel-materials-lab.html`
- Renderer: `web-preview/mgu22-panel-materials-lab.js`
- Source assets: `web-preview/assets/id8-panel-materials/`

The lab is deliberately separate from the Native Shell. It is an isolated first material pass: PanelBasic/SelectionBar geometry sliders are preview inputs, SelectionBar fader outputs are bypassed, auxiliary corner/edge/shadow/menubar meshes are not yet composited, and Functionbar's second-level sampler currently reuses the base mask until its exact scene binding is confirmed. Runtime ConstRegistry dimensions remain unresolved. Do not treat this page as a final OEM match.

## MGU22 shared application surfaces (2026-12-03)

The Native App Shell now reuses original ID8 StageBackground and panel texture inputs from the hydrated MGU22 LFS deliveries. The StageBackground fragment shader and compact mesh were decoded; the browser preview currently uses only the always-sampled `tex0` alpha mask as a restrained glow layer. The Home and Player/List spot maps remain available as source assets until their StageType and runtime uniform values are joined.

Original decoded panel/direct-touch bitmap inputs are published under `web-preview/assets/id8-panels/` (basic, selectionbar, statusbar, toolbelt, toolbelt_8_2, widget overlay and DirectTouchButton). These are shader inputs, not finished panel screenshots; the browser does not yet claim pixel-identical panel rendering. PanelBackground PBW routes separate types to separate asset families, and SelectionBar/Controlbar use independent shared background and panel contracts.

- Browser preview: [MGU22 Native Shell](https://santtiaga.github.io/2-5-zone-climate/mgu22-native-shell.html?v=20261203-functionbar)
- Stage/panel shader and mesh extraction: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-stage-panel-shader-mesh-decode-2026-12-03.md)
- PanelBackground type-to-asset joins: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-panelbackground-type-asset-joins-2026-12-03.md)
- Shared titlebar/selectionbar/controlbar contracts: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-shared-app-chrome-widget-contracts-2026-12-03.md)
- PBW logic graph joins: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-shared-widget-pbw-logic-joins-2026-12-03.md)
- Application PBA cross-check: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-application-pba-cross-check-2026-12-03.md)
- Functionbar shader, PBW color-key joins and decoded mesh geometry: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-functionbar-shader-pbw-color-joins-2026-12-03.md)
- Additional system and vehicle color-registry source discovery; V4 token values pending artifact inspection: [research report](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-color-registry-source-expansion-2026-12-03.md)
- Functionbar source textures are published under `web-preview/assets/id8-panels/functionbar/`; they are RGB channel masks and must be rendered through the recovered shader, not displayed as finished panel artwork.

The original working climate app and `main` remain untouched. Implementation is isolated to `work/mgu22-native-climate-shell`; research notes and extracted conclusions are committed to `research/mgu22-resource-id-joins`.

## MGU22 production-topology shell (0.1.12)

The new visual shell is being developed on `work/mgu22-native-climate-shell`, based on the recovered research branch. It follows the production climate PBA topology (Automatic/Manual tables, airflow/seat visualization, seven manual buttons, three numeric sliders and the ClimateMenu side/touch slider family). The circular ClimateRound asset remains a separate demo/reusable widget and is not used as the production main control.

- Native renderer: `mgu22_climate_ui.js`
- Browser-only interaction preview: `web-preview/mgu22-native-shell.html`
- Implementation and evidence boundaries: `docs/mgu22-native-shell-implementation.md`
- Topology regression: `node tests/mgu22_climate_ui.test.js`

The new preview uses simulated values and does not issue vehicle commands. The source PBA proves widget composition and parameter names, not all live signal semantics. See the implementation checkpoint before binding any control.

## SOME/IP catalog grabber

The **Catalog grabber** page provides an explicit `Grab catalog` action. It reads `/etc/oap/someip/someip-interfaces.json`, validates that it is a JSON object, copies the original bytes unchanged to `ctx.dataDir/someip-interfaces.json`, and writes `someip-interfaces.grab.json` with capture time, size, SHA-256 and top-level keys. The action never writes to the source file. After capture, `someip_interpreter.js` traverses the JSON structure and reports object/array counts, common keys, candidate interface/service records, and explicit ID/version fields with their original JSON paths. It does not infer unknown enum meanings or claim that a catalog declaration is a live provider. The output path is shown on screen so it can be retrieved from the app data directory using the user's existing MGU access method. The app does not upload or transmit the file. Access to the system source path must be verified on the target head unit; permission errors are shown in the app rather than silently ignored.

## Safety and evidence rules

1. Read-only observation is the default. On startup the app performs read-only UDS ECU discovery (22 F1 50) and VIN reads (22 F1 90); no actuator routine or diagnostic write is sent on startup.
2. Every write or actuator command must be initiated by an explicit user action.
3. A command acknowledgement is not treated as proof that the requested physical position was reached; read back the reported state.
4. The observed operating range of the rear temperature/air-volume actuator is 0–70%. The 100% value is treated as a SYNC/special state, not as an ordinary end-stop. The UI and command layer must prevent accidental use of 100% as a normal target.
5. The candidate IHKA routine selector `0x17` (SGBD label `TEMPERATUR_LUFTVERTEILUNG_HINTEN`) and routine `A122` remain unvalidated. The isolated IHKA test page contains an experimental manually armed writer; its 16–28 °C to 0–70% mapping and SYNC byte `0x64` are not proven OEM calibration/encoding. No command is considered validated until the exact request, response, result and physical effect are captured on the target car.

## Development stages

1. Establish the MGU app shell, build/packaging path and a simulator mode.
2. Map the available climate SOME/IP signals and distinguish requested state from reported state.
3. Implement the normal rear-zone UI using only verified interfaces.
4. Keep the IHKA status page read-only and isolate the experimental RoutineControl test page.
5. Validate RoutineControl A122, response parsing, stop/result handling and physical position feedback on the target vehicle before treating the writer as usable.
6. Add capability checks, command interlocks, logs and regression tests before any normal climate-control workflow.

## Current status (0.1.11)

- MGU manifest and canvas UI shell are scaffolded.
- Rear climate temperature strip uses 25 selectable marks for 16.0–28.0 °C at 0.5 °C steps. A shared geometry helper now produces true 45-degree parallelograms with a constant one-pixel visible gap; only the inward-facing edge of each end mark is beveled. The MGU renderer uses anti-aliased convex polygons, and the browser preview uses the same dimensions and end-cap rules. This is a geometry implementation, not yet a pixel-verified reconstruction of the OEM bitmap/shader output.
- Rear climate, IHKA status and About pages are present.
- The signal monitor now distinguishes waiting, provider-available, live and setup-error states using the result returned by the MGU kit's `signals.watch()`.
- A manual SOME/IP catalog grabber and schema-tolerant explorer are implemented; actual read permission and file retrieval still require on-car validation. The explorer intentionally labels results as structural candidates until the real catalog schema is examined.
- Raw signal payloads are displayed without assuming units or enum meanings. Additional read-only fields include cabin temperature, front A/C functions, MAX A/C and zone temperature setpoints.
- The app's build workflow uses a pinned upstream MGU App Kit revision and runs a preview-only build plus a stubbed-HMI render.
- IHKA diagnostic research and safety boundaries are documented in `docs/ihka-diagnostics.md`.
- Host-side tests cover the raw climate state model/catalog JSON validation (`node tests/state.test.js`) and temperature-strip polygon geometry (`node tests/climate_scale_geometry.test.js`). Both are run in the MGU preview workflow.

The application performs read-only UDS vehicle identification at startup and initializes the TASU diagnostic transport. A separately isolated, manually armed experimental IHKA RoutineControl writer exists on the IHKA test page; it is not a normal climate-control interface and has not been validated on the target car. The monitor makes no SOME/IP climate-control writes. No successful ECU acknowledgement is treated as proof of physical flap movement. A preview build is not an installable MGU package and the app has not been tested on the target head unit. Declared climate signal fields still require validation against the car's actual SOME/IP catalog.

Browser preview 0.1.9 adds a Round slider lab for inspecting the extracted ID8 `progress_u_Scale` and `outline_round_u_Scale` SizeX response curves. The inspector's 0–320 control is the source widget's SizeX input domain, not elapsed animation time. The circular drawing is explicitly provisional; OEM ring geometry and touch mapping remain unresolved.

Browser preview 0.1.9 expands the round-slider lab with separate progress, outline, reflection and edit-glow layers plus adjustable widget opacity inputs. Layer relationships and the reflection multiply are sourced from the decoded PBW/PBX; SVG artwork and shader-to-radial adaptation remain provisional.

The Round slider lab includes a division shader inspector exposing `NumSegments`, `u_Scale`, and `u_Opacity`. Its 1D alpha-mask plot follows the recovered `fx_divisions` equations; the SVG radial tick arrangement remains provisional because the OEM ring mesh and bitmap payloads are not yet present in the repository.

## MGU22 / ID8 reverse-engineering reference

The separate research branch `research/mgu22-resource-id-joins` contains source-derived resource maps, PBW logic-node findings, exact round-slider scene bindings, a 14-curve SizeX response dataset and a host-side evaluator. These are engineering references for the BMW MGU22 / iDrive 8 climate assets; they do not change the app's initial MGU ID7 runtime target.

Important curve-domain note: the round climate PBW's curves map `SizeX` input values to visual outputs. They are not elapsed-time animations. The 0–320 values are input-domain coordinates. The chained `glow_rotateX` curve takes the output of `revolvedSurface1_rotateX1`.

See:
- `docs/mgu22-resource-index-mapping.md`
- `docs/mgu22-pbw-logic-node-types.md`
- `docs/oem-climate-round-curve-bindings.md`
- `docs/oem-climate-round-curves.md`
- `docs/oem-climate-sizex-domain.md`
- `docs/oem-climate-curve-tangent-types.md`
- `tools/extract_mgu_pbw_curves.py` — reconstructs curve points and tangent-type records from the original PBW.
- `tools/oem_climate_round_curves.js` — evaluates the source-derived type-2 SizeX curves.
- `tests/test_mgu_pbw_curve_parser.py`
- `tests/oem_climate_round_curves_full.test.js`

The PBW curve extractor is read-only and can be run on the original asset file:

```bash
python3 tools/extract_mgu_pbw_curves.py /path/to/id8_climate_slider_round/widget.pbw --json curves.json
```

It records the parent input reference, output/input coordinate order, per-key tangent type and vector data. The two tangent-type-1 curves remain unevaluated in the source evaluator until their interpolation mode is independently confirmed.

## MGU22 main climate app — production page resources

Further inspection of the extracted main applet PBA distinguishes the real 2023 climate page from the separate round-slider demo. The main PBA `st_car_climate_2023_main_player_haxn.pba` references the manual and automatic tables, the ID8 ClimateMenu slider family, and manual buttons/sliders. It does not reference `LT_Slider_ClimateRound`; that round widget is present in the dummy/demo climate applet only.

The main app's actual table assets have now been decoded at resource level:
- `id8_climateplayer_manual`: five semantic effects, 25 bitmap resources, eight airflow/seat/button scene layers, full mesh arrays, original GLSL and exact sampler joins.
- `id8_climatePlayer_automatic`: three semantic effects, 12 bitmaps, separate driver/co-driver/windscreen regions, LHD/RHD artwork selection and original GLSL.

Research references:
- `docs/oem-main-climate-page-topology.md`
- `docs/oem-climateplayer-manual.md`
- `docs/oem-climateplayer-automatic.md`
- `docs/oem-climate-menu-and-slider-controls.md`
- `docs/oem-main-climate-pba-parameter-flow.md` — main PBA child-instance mappings, authored defaults and unresolved live-value sources.
- `tools/inspect_mgu_pba_instances.py` — read-only structural PBA instance/parameter extractor.
- `tests/test_mgu_pba_parser.py`
- `docs/oem-climate-slider-button-cursor.md` — decoded cursor mesh, bitmap masks, GLSL and parent input wiring (round-slider family only).
- `tools/decode_ramses_27_compact_meshes.py` — compact RAMSES 27 descriptor-index mesh/effect decoder.
- `tests/test_decode_ramses_27_compact_meshes.py`
- `docs/oem-buttonbarslider-resource-availability.md` — source ZIP was received; all 14 files matched inventory SHA-256 values.
- `docs/oem-climatemenu-slider-contract.md` — PBW/PBA chain for Value, Text, icons and focus IDs.
- `docs/oem-climatemenu-value-provenance-followup.md` — follow-up archive scan, dummy-app references, fan-speed overlay negative result and explicit ClimateBar-vs-ClimateMenu temperature contract comparison.
- `tools/extract_mgu22_climate_payload.py` — focused extractor with the buttonbarslider path filter corrected.
- `tests/test_extract_mgu22_climate_payload.py`
- `research/oem_buttonbarslider_inventory.json` — source file sizes and SHA-256 values for both buttonbarslider deliveries.
- `tools/verify_oem_resource_hashes.py` — verifies recovered source files against the inventory.
- `tests/test_verify_oem_resource_hashes.py`
- `docs/oem-climate-applet-native-services.md` — native plugin registration and climate SOME/IP proxy-library leads from the full archive report.
- `docs/oem-buttonbarslider-decoded.md` — complete source-derived geometry, bitmap, shader, uniform and five-position Value analysis.
- `research/buttonbarslider_asset_manifest.json` — machine-readable scene, resource and uniform inventory.
- `research/buttonbarslider_model_curves.json` — all eight extracted type-3 model curves and stored control vectors.
- `research/buttonbarslider/shaders/` and `research/buttonbarslider_background/shaders/` — extracted GLSL source.
- `tools/decode_ramses_27_bitmaps.py` — RAMSES 27 bitmap decoder.
- `tools/extract_mgu_pbw_model_curves.py` — PBW generated-model curve extractor.
- `tests/test_buttonbarslider_decoders.py`

The manual and automatic scene assets are OEM visual resources. The PBA parameter names are verified parent/child interface fields; their underlying live SOME/IP signals, units and ECU providers remain a separate validation task.

New binary-analysis references:
- `docs/oem-climate-proxy-elf-first-analysis.md` — initial analysis of the two climate SOME/IP proxies, ClimateMaster API names, applet XML registrations, and dummy ClimateMenu slider instances.
- `docs/oem-climatemaster-elf-deployment-analysis.md` — ELF section/symbol/relocation analysis, package metadata, exact deployment-object addresses, and limitations on interpreting runtime-initialized SOME/IP IDs. The ClimateMenu-to-AirBlowLevel relationship remains unproven.
- `tools/find_climate_applet_plugin.py` — read-only scanner for ELF candidates containing the plugin identifiers registered by `car_climate.xml`.
- `docs/oem-climate-applet-elf-scan-zero-hit.md` — records the limitations of the earlier filename-filtered scan; its zero-hit result did not establish that the applet was absent.
- `docs/oem-climate-applet-hmi8-signatures.md` — raw ELF-magic scan of 3,087 files found all eight applet/bundle registration strings in `ivi_fs/rootfs/usr/bin/Hmi8`; implementation versus loader/registration role remains unresolved.



## Panel mesh composition audit (2026-12-03)

A source-geometry audit now records all seven decoded mesh resources for PanelBasic, SelectionBar and Functionbar, including exact mesh names, attributes and vertex/index counts. It confirms that the current Native Shell material passes cover only the base mesh (1/7) for PanelBasic and SelectionBar. Auxiliary effects must remain hidden until each mesh-to-effect-to-sampler join and composition order are confirmed. See [ID8 panel mesh composition audit](https://github.com/santtiaga/2-5-zone-climate/blob/research/mgu22-resource-id-joins/research/id8-panel-mesh-composition-audit-2026-12-03.md).
