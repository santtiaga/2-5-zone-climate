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
- deep blue-black background with a restrained vertical/radial luminance gradient;
- translucent graphite surfaces with fine cool-grey separators and subtle faceted highlights;
- high-contrast neutral typography, with secondary labels kept deliberately quiet;
- ice-blue as the primary interaction/focus accent; blue and red are reserved for cooling/heating semantics, while warning/error colours remain status-only;
- horizontal page navigation and a consistent content surface; diagnostic tools remain separate from the normal climate screen.

This is an app-level design system inspired by the visual language of BMW iDrive 8 / MGU22, not a pixel-exact reproduction of proprietary BMW HMI resources. OS 8.5 / QuickSelect layouts are not treated as the target. The round climate slider's mesh, texture, radius and animation appearance remain a separate research task and are intentionally not used to define the global design language.

See [MGU22 UI design system](docs/mgu22-ui-design-system.md) for tokens, component rules and implementation boundaries. The native MGU22 rear-zone proxy findings are recorded in [the rear proxy contract](docs/oem-climate-proxy-rear-contract.md), and the combined IHKA/MGU22 research checkpoint is in [the IHKA research consolidation](docs/ihka-research-consolidation-2026-12-01.md).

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

## Latest MGU22 native climate research (2026-12-01)

The research branch now combines decoded OEM visual resources with a first native-provider/API investigation. The uploaded filesystem inventory is documented in [MGU22_filesystem/README.md](MGU22_filesystem/README.md); the branch contains the extracted filesystem tree and its LFS-backed payloads. Treat the tree as an inventory of uploaded objects, not as proof that every LFS object has been downloaded and re-hashed after upload.

### What is established

- **Production page topology:** `st_car_climate_2023_main_player_haxn.pba` references the production automatic/manual climate tables, ClimateMenu sliders and manual controls. The round climate slider belongs to a separate dummy/demo PBA and is not referenced by this production main PBA.
- **OEM visual implementation:** the manual and automatic climate tables have decoded scene structure, mesh/bitmap/effect inventories and original GLSL. The button-bar slider delivery is also decoded, including its five-segment progress shader, glow mesh/bitmap and procedural background shader.
- **ClimateMenu data contract:** the PBA/PBW chain exposes `Value`, text/icon inputs and HMI focus IDs. Authored defaults are not evidence of live values. The physical meaning and provider of ClimateMenu `Value` remain unresolved.
- **Native API surface:** the ClimateMaster proxy exposes generated request/status/operated members for blower level/style, temperature, air distribution, auto mode, A/C, climate-system state and additional seat/rear/air-quality features. The separate general Climate proxy exposes Climate and Climate2 interface identities.
- **Hmi8 applet lifecycle:** supplied Hmi8 disassembly reports show `ClimateApplet::onInitialize()` constructing and retaining a `ClimateProvider`; the provider path binds `ACTIONURI_CAR_CLIMATE` and requests `IDevCarClimateMaster` through the HMI plugin registry.
- **Filesystem cross-check:** the uploaded tree contains `car_climate.xml`, the production climate PBA family, shared ID8 climate widgets and climate proxy package metadata. A path-name audit did not identify a separately named ClimateApplet/CarClimatePublish shared object; this does not prove that the implementation is absent or not statically linked into Hmi8.
- **HMI loader inventory:** the filesystem tree contains 99 applet XML descriptors and a sibling `plugins.txt`. The latter (1,909 bytes), `car_climate.xml` (1,404 bytes) and Hmi8 (276,330,896 bytes) are LFS objects. Their exact object hashes are recorded in the loader-inventory research note; GitHub's file API returns pointers rather than payload bytes.
- **Hmi8 ELF identity / registration cross-reference:** the preserved filesystem inventory identifies Hmi8 as an AArch64 ELF shared object (BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`) and the ClimateMaster proxy as another AArch64 shared object (BuildID `cb5e96d5839380e34f17f1427f65b2d46b73cd72`). The five climate plugin registration names for AppletId `0x00000205` also occur as strings in Hmi8. This does not yet prove dynamic symbol exports, plugin implementation location or constructor call paths.

### What is not yet established

- The exact call/subscription sequence inside `ClimateProvider::ClimateProvider()`.
- A direct mapping from a production PBA child parameter to a DevClimateMaster callback and then to a ClimateMaster proxy status/request member.
- Whether ClimateMenu `Value` is blower level, another intensity control or a different semantic quantity. `requestAirBlowLevel` is only a candidate join.
- Numeric SOME/IP service/instance/method/event IDs and complete deployment field semantics. The exported deployment objects are runtime-initialized in `.bss`; their addresses or zero-filled file contents must not be mistaken for IDs.
- The complete one-to-one mapping from the 28 HAXN resource identifiers returned by Hmi8 to physical XML/PBA bundle files.

### Research documents

- [Production climate page topology](docs/oem-main-climate-page-topology.md)
- [Production PBA parameter flow](docs/oem-main-climate-pba-parameter-flow.md)
- [ClimateMenu Value provenance follow-up](docs/oem-climatemenu-value-provenance-followup.md)
- [Decoded button-bar slider](docs/oem-buttonbarslider-decoded.md)
- [Climate HMI FID registry and navigation map](docs/oem-climate-hmi-fid-registry-and-navigation-map.md)
- [Hmi8 applet resource list and provider entry points](docs/oem-climate-applet-hmi8-resource-list-and-provider.md)
- [Climate SOME/IP proxy ELF analysis](docs/oem-climate-proxy-elf-first-analysis.md)
- [ClimateMaster deployment-object analysis](docs/oem-climatemaster-elf-deployment-analysis.md)
- [Hmi8 provider/filesystem cross-check — research summary](docs/oem-climate-hmi8-provider-filesystem-crosscheck-2026-12-01.md)
- [HMI applet loader inventory and LFS retrieval boundary](docs/oem-hmi-applet-loader-inventory-2026-12-01.md)
- [Hmi8 ELF identity and climate plugin registration cross-reference — latest research summary](docs/oem-hmi8-elf-identity-and-climate-plugin-registration-2026-12-01.md)
- [Climate applet source revalidation (2026-12-02)](docs/oem-climate-loader-source-revalidation-2026-12-02.md)
- [latest MGU22 continuation checkpoint](docs/mgu22-interface-continuation-2026-12-01-latest.md)

### Current research priority

Continue from the Hmi8 `ClimateProvider::ClimateProvider()` body at build-specific address range `0x7c660e4..0x7c66ec0`. Recover the constructor's service binding, plugin acquisition, proxy references, event subscriptions and status callback registration. Then follow one control end-to-end (preferably AirBlowLevel or temperature) from provider callback to PBA/widget parameter. Do not infer the meaning of `Value` from widget names or authored defaults.

Every research pass should add a dated summary under `docs/`, update the relevant index/README, and preserve explicit confirmed-versus-unresolved distinctions. Research changes belong on `research/mgu22-resource-id-joins`; the app's primary development branch is not changed by this research work.


## MGU22 HMI applet loader manifest recovery

The complete 1,909-byte `plugins.txt` LFS payload and all 99 applet XML descriptors have now been recovered and hash-verified through a temporary, targeted GitHub Actions LFS export. The manifest is an ordered list of descriptor filenames (99 unique entries; 36 `car_` descriptors; `car_climate.xml` is entry 43), **not** a plugin-to-DSO mapping. Parsing the XML corpus yields 401 plugin registrations across the four HMI interfaces. The descriptors contain no library/ELF path fields, so binary export ownership remains the next loader-research task. See [the recovery report](docs/oem-hmi-applet-manifest-and-descriptor-recovery-2026-12-02.md).


### Focused Hmi8 ELF analysis — 2026-12-02

The applet manifest/descriptors are recovered, but the owning ELF image for the five climate plugin exports is still unresolved. A focused, temporary LFS workflow has been added to fetch only the 276,330,896-byte Hmi8 object and capture its BuildID, dynamic symbols, relocations, imports and the previously reported `ClimateProvider::ClimateProvider()` address range. The workflow commit is `7b8b1c2234ac6fa21d1dbdc1a022f26179e2b00b`; its successful execution and artifact are **not yet verified**, so no new ELF conclusions are claimed. See [the focused ELF recovery checkpoint](docs/oem-hmi8-focused-elf-analysis-preparation-2026-12-02.md).

**Next priority:** verify the recovered Hmi8 BuildID against `2291e169427659d4b5a6abd196f0f10cc54985f1`, classify the five climate registration names using dynamic symbols and relocations, then validate the provider constructor range before tracing subscriptions and one end-to-end climate value path.


### Applet registration schema cross-check — 2026-12-02

A full-corpus comparison of all 99 recovered XML descriptors found 401 globally unique `exportedSymbolName` values, 95 distinct AppletIds with no cross-descriptor reuse, and four descriptors without AppletId metadata. In contrast, the DebugIdentifier `CAppletDeveloperSidPublish` is reused by 75 descriptors. Therefore the loader investigation must join by exact `exportedSymbolName` plus `implementedInterface`, not by DebugIdentifier. For climate, the relevant developer-SID export is specifically `CAppletDeveloperSidPublish205`. This remains descriptor-level evidence, not proof of ELF ownership. See [the registration schema cross-check](docs/oem-hmi-applet-registration-schema-crosscheck-2026-12-02.md).


### Hmi8 climate factory ownership confirmed — 2026-12-02

The exact Hmi8 LFS payload is verified (276,330,896 bytes; SHA-256 `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`; BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`). Its dynamic symbol table defines all five climate descriptor factory functions (`createFunctionClimateAppletServices`, `createFunctionClimateApplet`, `createFunctionCClimateAppletVariantClient`, `createFunctionCarClimatePublish`, `createFunctionCAppletDeveloperSidPublish205`) and their corresponding global `*Struct` registration objects, plus matching destroy functions. Hmi8 also defines `ClimateProvider`, `ClimateApplet`, `CClimateAppletVariantClient`, `DevClimateMaster` and `IDevCarClimateMaster` glue. This disproves the hypothesis that these descriptor factories are implemented only in an external climate DSO. Runtime SOME/IP binding and PBA callback mapping remain open. See [the verified Hmi8 climate factory ownership report](docs/oem-hmi8-climate-factory-ownership-confirmed-2026-12-02.md).


### ClimateProvider disassembly and ClimateMaster proxy — 2026-12-02

The LLVM-enabled Hmi8 workflow completed successfully (run `46750299370`, artifact `15542516231`). Constructor disassembly confirms `ClimateProvider` derives from `soil::ServiceProviderBase`, calls `registerProvider` and `bindService`, then uses `CHmiPluginUsage` with `IDependencyResolver` / `IPluginProxy` context and installs a delegate callback. The same Hmi8 image defines generated CommonAPI `ClimateMasterProxy` request methods and the `DevClimateMaster` setter/status/polling adapter. Factory disassembly confirms concrete object creation for all five descriptor exports. Exact URI, dependency key, event subscriptions and PBA mapping remain open. See [the constructor and proxy evidence report](docs/oem-hmi8-climateprovider-constructor-and-climatemaster-proxy-2026-12-02.md).

**Research workflow rule:** every meaningful research pass must end with a commit to the active research branch containing (1) what was changed, (2) what was learned with evidence and confidence boundaries, and (3) the next concrete investigation steps. Update this README and add a dated focused report; do not leave findings only in chat.


### Climate temperature path symbol map — 2026-12-02

A focused symbol pass found both `DevClimateMaster` and `DevClimateLegacy` registered against `IDevCarClimateMaster`, plus `DevClimate` constructors that consume this interface. The absolute-temperature path now has precise Hmi8 addresses for the setter (`0x7bcf3a0`), status callback (`0x7bcc370`), mappers (`0x7c31ee0`, `0x7c360c4`), and CommonAPI `requestTemperature` methods (`0x7bf73a0`, `0x7bf1500`). These are symbol-level targets, not yet a proven call chain. The extraction workflow has been expanded to dump these functions and relevant constructor data; it still needs a manual Actions `workflow_dispatch` because API-authored commits did not create a run. See [the symbol map and next-step report](docs/oem-hmi8-climate-temperature-path-symbol-map-2026-12-02.md).


### Current versus legacy climate master implementations — 2026-12-02

A further symbol pass established that Hmi8 contains two implementations of `IDevCarClimateMaster`: current `DevClimateMaster` (new `ClimateMasterTypes` / CommonAPI surface) and legacy `DevClimateLegacy` (older `climatetypes::ClimateTypes` and `body::climate::Climate` APIs). Both have HMI registration/wrapper symbols. The legacy class exposes `createProxies()` at `0x7c1a824`; both have `isCoded()` methods. `DevClimate` accepts the common interface via `THmiPluginUsage<IDevCarClimateMaster>` or a raw pointer. The workflow now includes both implementations' constructors, legacy proxy creation, setters and coding checks (commit `541bb89`); instruction-level output is pending manual workflow dispatch. See [the current/legacy architecture report](docs/oem-hmi8-current-vs-legacy-climate-plugin-architecture-2026-12-02.md).


## Global ID8 HMI research scope (2026-12-02)

The reverse-engineering target is the **whole shared BMW MGU22 / iDrive 8 HMI system**, not only the climate applet. Climate is a visual case study and a source of reusable graphics/icons/backgrounds/control artwork; its service logic is a separate track. Research must cover global application/navigation structure, common PBW widgets, title/status bars, overlays, panels, focus/selection/touch states, iconography, backgrounds, assetDB, widgetasset, fonts, colour registries, shaders/effects and screen composition. Initial directory inventory confirms shared artifacts including `BasicFullscreen`, `BasicOverlay`, `PanelBackground`, `TitlebarSharedProxy`, `StatusbarAreaSharedProxy`, `BasicButtonRound`, `OnOffSwitch`, `TouchFeedback`, `GraphicFrame`, `ShadowGraphic`, `system_colorregistry`, `system_constants` and variant registries. Global OAP entry points are `application.xml` and `uiDescription.json` under the ID8 uiDescriptions directory. The existing `docs/mgu22-ui-design-system.md` is a provisional app design specification, not proof of OEM token values. See [the global ID8 HMI architecture and visual-resource research plan](docs/oem-id8-global-hmi-architecture-and-visual-resource-research-2026-12-02.md).

The MGU22 asset extraction workflow has also been expanded (commit `5cf9dd3`) to collect a representative global ID8 shell/widget set, shared title/status proxies, input/focus controls, visual primitives, system colour/constants/variant registries, default icon assets, and representative background/cursor packages. The next manual run will package these alongside the global OAP ID8 application descriptions and complete shared-widget/assetDB/widgetasset path inventories. The extraction is committed but has not yet been executed; see the global ID8 research report for evidence boundaries.



### Global ID8 OAP entry-point retrieval — 2026-12-02

The global OAP ID8 entry points `application.xml` and `uiDescription.json` are present in the research branch, but both are Git LFS objects. Their exact sizes and SHA-256 values are recorded in [the OAP entry-point recovery checkpoint](docs/oem-id8-oap-entrypoint-recovery-2026-12-02.md). The linked GitHub file API returns pointers rather than payload bytes; their actual XML/JSON contents and navigation schema are therefore not yet verified.

The global asset extraction workflow has been relabelled for the whole ID8 HMI and corrected so the shell/library inventory commands are separate valid shell lines. The selected LFS pull covers representative shared shell PBWs, system registries, default icons, background/cursor packages and both global OAP descriptions. A successful Actions run and inspected artifact are still required before claiming that any LFS payload has been recovered. Next: parse the two OAP descriptions, then join their app/screen references to shared PBWs, assetDB and widgetasset resources. Climate remains a visual case study, not the research boundary.


### Temporary global ID8 LFS extraction workflow — 2026-12-02

A separate research-branch workflow, `.github/workflows/temporary-mgu22-global-id8-extract.yml`, now performs a targeted Git LFS pull for the global OAP ID8 descriptions, shared shell PBWs, system registries, default icon library and reusable background/cursor packages. It stages available files with missing-path checks, emits SHA-256 and file manifests, and uploads a seven-day artifact named `mgu22-global-id8`. It does not touch `main` or the working application branch.

The preceding extraction run confirmed that LFS download and payload verification succeeded, but packaging failed because optional paths were copied unconditionally. The temporary workflow uses guarded copies to prevent that failure mode. Its commit is `629789f67fef6465bcb42c65285b7a01358342da`; the workflow run/artifact is not yet verified. See [the workflow report](docs/oem-id8-temporary-lfs-extraction-workflow-2026-12-02.md).

### First global ID8 artifact decoded — 2026-12-02

The temporary extraction workflow succeeded (run 46753505753; artifact 15543207064). The recovered OAP application.xml/uiDescription.json describe the OAP main-app update/release-notes UI, not the complete ID8 app catalogue. They share container/component IDs; XML carries layout groups/widget assignments and JSON adds semantic names, typed rows/properties and localized StringId keys. See [the first-artifact analysis](docs/oem-id8-first-artifact-oap-shared-shell-analysis-2026-12-02.md).

The shared shell PBWs expose static/dynamic fullscreen background, cursor, shadow, content and foreground entrypoints; shared title/status proxies; adaptive overlay/popup sizing; focus/opacity/shadow controls; and animation/loading identifiers. system_constants.pbconst contains global child sort-rank names (Stage, Main, Splitscreen, PopUp, StatusBar, ToolBelt, Climate, MenuDock, Overlay, Curtain, BlitPass, FakeLayer) and animation/scroll/touch constants. variantregistry_ext.pbvar exposes input modality, drive mode, color-correction/offscreen-rendering and LiveCar/Smart Opener asset switches.

The selected blur_superstack_panel PBX scene links a rectangle mesh, mat_panel_background, shader shd_panel_background and uniforms for colour, opacity, screen size and scroll-area fade. The class_default icon corpus contains 1,192 icon package directories; complete inventories contain 9,272 assetDB paths, 1,714 widgetasset paths and 659 common ID8 widget paths. Icon resources are RamsesVersion 27.0.140 payloads with .ids hash-to-filename sidecars, not directly viewable PNG files.

See [the global shared-resource second-pass report](docs/oem-id8-global-shared-resource-second-pass-2026-12-02.md). Numeric constant decoding, general UI colour tokens, shader source extraction and icon pixel export remain open. The car-paint registry is not the general UI palette.
### Expanded shared visual assets and registry path correction — 2026-12-02

The artifact inventory exposed a path correction: the general system colour registry is system_colorregistry.pbc (not .pbw). The temporary extraction workflow was corrected and expanded to pull this registry plus Stage, SuperStackGradientBackground, Superstack, graphicframe, background, ic_widget_background and id8_colorbackground packages. See [the correction report](docs/oem-id8-global-asset-extraction-correction-2026-12-02.md). The expanded workflow run/artifact must be verified before treating those additional payloads as recovered.
### Global asset extraction packaging correction — 2026-12-02

Validation of artifact 15544266878 (run 46754059319) found that the LFS include list targeted the expanded packages, but the packaging script searched at the wrong directory depth. The actual assets live under widgetasset/deliveries/...; the registry copy loop also retained the obsolete .pbw extension. Both were corrected in the temporary workflow. The artifact did not contain those expanded payloads, so recovery is still pending a verified subsequent run. See [the packaging-fix report](docs/oem-id8-global-extraction-packaging-fix-2026-12-02.md).
### Shared ID8 blur compositor reverse-engineering — 2026-12-02

Binary inspection of blur_superstack_background reveals a copy pass followed by three horizontal/vertical blur iterations (six directional passes), with explicit offscreen texture hand-offs and separate copy/horizontal/vertical shader resources. The companion blur_superstack_panel uses a panel shader with colour, opacity, screen-size and scroll-area fade uniforms, consuming the blurred superstack texture. This confirms a reusable, shader-driven compositor rather than a static translucent background. Exact shader equations and numeric render order remain unverified. See [the blur pipeline report](docs/oem-id8-blur-superstack-render-pipeline-2026-12-02.md).
### Verified global visual asset package and system colour registry — 2026-12-02

The corrected extraction succeeded (run 46754517056, artifact 15542784409; 3,712 files). The general system_colorregistry.pbc is now present and exposes ten base colour names with packed 4-byte values; channel order remains unverified. The recovered Stage background is a stateful scene with Standard/MainMenu/Tablestack/Dimmed variants, floor-spot textures and animated colour/brightness parameters. Additional reusable components include SuperStackGradientBackground, Sportinstruments background, GraphicFrame shadow/base variants, IC gallery dimmer/grid, colorpicker gradient background and data-driven PowerGauge rails/bands/pointers. See [the verified visual-assets and colour report](docs/oem-id8-global-visual-assets-and-system-colors-2026-12-02.md).

BMW Car IT's public RAMSES SDK/docs provide a likely toolchain lead: GLSL effect compilation outputs .res plus effect-ID sidecars, and resource packer combines resource files. The docs are version 27.0.130 while the ID8 payload identifies 27.0.140, so compatibility remains to be tested. See https://github.com/bmwcarit/ramses and the report above.
### RAMSES resource decoder route identified — 2026-12-02

MGU22 assets identify RAMSES 27.0.140 (GitHash 30966). BMW Car IT's signed public release 27.0.139 is one patch lower, and its loader's version gate compares only major/minor, so 27.0.140 passes that gate. The source also exposes the complete resource-file structure: version header, two 64-bit offsets, resource TOC, typed metadata, mip dimensions/format/swizzle and compressed/uncompressed blobs. A companion extractor can therefore be built against the official SDK internals to export textures and generate the icon atlas. This compatibility is strongly indicated by source but still needs a test on the actual payload. See [the decoder-route report](docs/oem-id8-ramses-resource-decoder-route-2026-12-02.md).
### ID8 default icon corpus decoded — 2026-12-02

Parsed and exported all 1,194 Texture2D entries from the 1,192 assetDB/icons/class_default packages. All 1,194 high-level resource IDs resolved through the .res high-level TOC to low-level content hashes and matched their .ids filename sidecars (zero unmapped). The corpus uses 999 internal format-3 RG8 and 195 format-9 RGBA8 textures; dimensions are mostly 84×84. Seven high-level IDs are reused across pairs of icon packages. The exporter is committed at scripts/research/mgu22_ramses_res_extract.py. See [the icon export report](docs/oem-id8-class-default-icon-export-2026-12-02.md).

The .ids sidecar maps high-level resource IDs, not low-level content hashes. The .res high-level TOC and serialized Texture2D object bridge that ID to the low-level texture hash. Also, the serialized internal texture enum differs from the public client enum: internal 3=RG8 and 9=RGBA8. These distinctions are now encoded in the extractor and report.
### ID8 Icon/Image widget contract recovered — 2026-12-02

Census of all 1,192 class_default widget.pbw files: 1,000 eWidgetType_Icon and 192 eWidgetType_Image. Every package exposes ImageId, child sort rank, U/V wrap, scroll-area fade/direction, colour, opacity, visibility and brightness parameters. Icon widgets additionally expose IconType; 1,108 packages include Color_V4. The widget ImageId filename joins directly to the bitmap sidecar and the resource-ID/texture chain. See [the icon/image widget contract report](docs/oem-id8-icon-image-widget-contract-2026-12-02.md).
### PBW binary schema reverse-engineering — 2026-12-02

Recovered PBW files use a protobuf-wire structure: a single length-delimited outer field 1 wraps the widget descriptor. The 1,208-file global inventory exposes root fields 1/2 (widget categories), 3 (descriptor identity), 4 (named parameters/defaults), 5 (additional values/overrides), 7 (composition data), 19 (animation tracks) and 23 (effect/material wiring), with several rarer metadata fields. Concrete values are now decoded: Stage SizeX=1920.0, SizeZ=720.0, SpotBrightness=1.0; Icon opacity=1.0 and IconType=standard. Added `scripts/research/mgu22_pbw_inspect.py` for schema-agnostic recursive wire inspection. Exact nested field semantics remain under validation. See [the PBW wire-format report](docs/oem-id8-pbw-wire-format-and-widget-schema-2026-12-02.md).
### Shared ID8 shell PBWs decoded — 2026-12-02

The artifact also contains 16 shared-library PBWs under `ivi/common/id8/widget/` (in addition to the 1,208 PBWs counted under `id8/`, for 1,224 recovered PBWs total). Decoded contracts cover BasicFullscreen, BasicOverlay, BasicPopup, BasicButtonRound, OnOffSwitch, GraphicFrame, PanelBackground, ShadowGraphic, StageBackground, TitlebarSharedProxy, StatusbarAreaSharedProxy and TouchFeedback. The proxy widgets expose child-widget description/state controls for shared titlebar/statusbar regions; panel and shadow are independently parameterized; buttons and switches expose focus/checked/pressed states. See [the shared shell widget report](docs/oem-id8-shared-shell-widget-contracts-2026-12-02.md).

Scope clarification: [the PBW wire-format report](docs/oem-id8-pbw-wire-format-and-widget-schema-2026-12-02.md) describes the 1,208 PBWs under the `id8/` subtree, not every PBW in the artifact. The shared `ivi/common/id8/widget/` library is a separate 16-PBW subset; its remaining directory-listed widgets still need extraction.
### Complete common ID8 widget library and OAP shell analysed — 2026-12-02

The expanded extraction succeeded (run [46757616093](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46757616093), artifact 15546046770). The inspected package contains 4,353 manifest entries, 659 paths in `ivi/widget-all-paths.txt`, and **653 PBW files** in `ivi/common/id8/widget/`. Together with the 1,208 PBWs in the separate `id8/` subtree, this artifact contains 1,861 PBWs. The earlier 16-file common-widget figure was only the first selected subset and is superseded by this complete count.

The common library census includes 86 state widgets, 78 tables, 124 buttons, 40 labels, 13 tile widgets, 18 start-menu widgets, 7 list widgets, 24 preview tables, 9 sliders and 76 import modules (filename-prefix counts; families are not mutually exclusive). Key recovered global components include BasicTile, BasicStartmenuWidget, BasicToolbelt, DirectTouchButton, Checkbox, Radiobutton, Textflat, ValueList, Progressbar, ScrollBar, NotificationElement, Tooltip, touch/focus helpers and the shared shell proxies.

The global OAP `application.xml` and `uiDescription.json` are now decoded. The sample contains 9 containers (7 states, one logical container and one overlay), 17 layout groups and 22 components; XML defines widget/layout composition while JSON schema 1.3.0 enriches the same IDs with semantic names, typed rows/properties and localized StringId references. This is an update/release-notes UI sample, not the complete installed-app catalogue.

The global model is now explicitly four-layered: OAP app/state/layout graph; reusable PBW widget library; visual resource graph (assetDB/widgetasset, textures, meshes, materials, effects and shaders); and runtime interaction/state (focus, touch, visibility, selection, scrolling and animation). Climate remains a visual case study, not the scope boundary. See [the complete shared-library and OAP shell analysis](docs/oem-id8-complete-shared-widget-library-and-oap-shell-analysis-2026-12-02.md). The schema-agnostic inventory generator is `scripts/research/mgu22_common_widget_inventory.py`; run it against the extracted `ivi/common/id8/widget/` directory to emit per-widget JSON records for root fields, widget types, parameters, imports, composition nodes, asset paths and animation-related tokens.

The shared typography/control/animation pass has now recovered the ImportTextClass contract (line limits, alignment, cutting/truncation, formatting and clipping), tokenized FontStyle/FontSize/LineHeight/BaseLineOffset bindings, Standard/Regular icon classes, and independent DirectTouchButton/Checkbox/Radiobutton/OnOffSwitch/TouchFeedback state contracts. The system_constants.pbconst registry yields global layer sort ranks, shadow values, named animation durations and float32 curve control points (including tablet position, parallax and soft-scroll curves). See [the typography, controls and animation constants report](docs/oem-id8-typography-controls-animation-constants-2026-12-02.md).\n\nA deeper pass has now decoded the start-menu tablet scene, tile layer graph, gesture-driven toolbelt drawer, statusbar composition and notification-banner contracts. In particular, the start menu has distinct cursor/menubar/shadow/render layers; BasicTile separates background, panel, shadow, content preview and header; and the toolbelt has pan/swipe/controller-driven open/close state plus a distinct 8.2 variant. See [the start-menu/tile/toolbelt/statusbar architecture report](docs/oem-id8-startmenu-tile-toolbelt-statusbar-architecture-2026-12-02.md).\n\nNext: build a machine-readable inventory of all 653 PBWs, decode BasicTile/Startmenu/Toolbelt composition graphs, join title/status proxies to OAP layouts, recover text/icon classes and typography, then resolve shared PBW asset and effect references.

### Global ID8 navigation shell contracts — 2026-12-02

Decoded the shared navigation PBWs for Titlebar, Selectionbar, Statusbar and MenuDock. Titlebar content is routed through `TitlebarSharedProxy` / `TitlebarRedirection`, with a separate conditional overwrite path. Selectionbar is composed from a tablet-cursor state, adaptive list, shared background panel, independent back-area proxy and selection buttons; the panel resolves to `deliveries/panel/id8_panel_selectionbar`. Statusbar separates its frame/layout from redirected `StatusArea` content and projected-mode state. MenuDock is a controller-aware horizontal tablet bar with focus-driven icon sizing and a cursor-line asset at `deliveries/cursor/id8_cursor_menudock_cursorline`.

The PBWs expose explicit state contracts for visibility, opacity, focus, tablet focus, container active, projected mode, controller availability, list count and animation. Typography and geometry are token-driven, but several referenced global font/line-height and layout values are not defined in the extracted `system_constants.pbconst`; numeric font metrics remain unresolved. See [the ID8 navigation shell report](docs/oem-id8-navigation-shell-titlebar-selectionbar-statusbar-menudock-2026-12-02.md).

Next: connect these shared slots to OAP app/container assignments, resolve geometry/font tokens from the complete registry set, and extract the original Selectionbar panel and MenuDock cursor-line resources.


### ID8 text/icon classes and contextual navigation variants — 2026-12-02

The common library defines role-specific icon classes (Standard/Regular, Status, Slider, Checkbox, OnOffSwitch, Radiobutton, Inline, Large, Speller, App Matrix, Navigation and ID8.2 variants) with symbolic width/height tokens. Text classes expose clipping/cut-change triggers and a reusable interface for text, variants, line limits, alignment, truncation, formatting, FontStyle/FontSize/LineHeight/BaseLineOffset and scroll clipping. Contextual Titlebar variants include Assistant, Provider, WithProviderLogo, PIN input and Speller; statusbar info/time widgets compose independently visible icon, graphic, text, small-text, counter and touch-feedback elements.

The StandardSmall typography and icon-dimension tokens are still unresolved: their references occur in PBWs, but numeric definitions/font payloads were not found in the extracted package. See [the text/icon class and navigation-variant report](docs/oem-id8-text-icon-classes-titlebar-statusbar-variants-2026-12-02.md).


### ID8 native touch-control contracts — 2026-12-02

Decoded DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch and TouchFeedback plus their list-row wrappers. DirectTouchButton is a composite host for Icon, Graphic, optional Checkbox/OnOffSwitch, background, shadow and TouchFeedback layers. Checkbox and Radiobutton share Checked/ExternalColor/Enabled/Opacity/size/scroll contracts but reference separate original assets. OnOffSwitch has an independent touch-area child, separate visible-icon and hit-area geometry tokens, and SwipeLeft/SwipeRight signals; its list wrapper composes text/icon/graphic and retains those gesture signals. TouchFeedback is a parent-sized pressed/visible layer.

The asset path inventory confirms the original RAMSES packages for these controls and navigation elements, but the current artifact did not include their binary scene/texture/effect payloads. The extraction workflow has been expanded to pull DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, TouchFeedback, Selectionbar panel, MenuDock cursor-line and Speller input-field packages. Their payload recovery is pending verification of the next workflow artifact. See [the native touch-control contract report](docs/oem-id8-directtouch-checkbox-radio-switch-touchfeedback-contracts-2026-12-02.md).


### ID8 control/navigation scene resources recovered — 2026-12-02

The expanded extraction succeeded (workflow [46760308107](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46760308107), artifact 15547102113). All eight requested DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, TouchFeedback, MenuDock cursor-line, Selectionbar panel and Speller input-field package folders now contain their binary scene/widget/mesh/effect payloads; six also contain bitmap resources. Scene inspection confirms layered geometry/material implementations: DirectTouchButton has independent background/shadow/segment branches; Checkbox separates checkmark background and mark; Radiobutton separates outer/frame; OnOffSwitch uses a dense 1,398-vertex attribute mesh and four material colour inputs; TouchFeedback uses a custom shader pair and two texture inputs including noise; MenuDock cursor-line separates glow and cursor branches; Selectionbar has panel/shadow/menubar branches and navigation-transparency input; Speller input-field is a parameterized geometry/material scene. Bitmap sidecars identify the original named resources. This is source-level structure evidence, not yet a pixel-accurate render reconstruction.

See [the native control/navigation asset-scene report](docs/oem-id8-native-control-navigation-asset-scenes-2026-12-02.md). Exact GLSL equations, mesh buffer decoding and texture export remain next steps. The latest artifact's package inventory is now complete for these eight targets; previous README wording that their payload recovery was pending is superseded.


### ID8 control/navigation materials and mesh inventory — 2026-12-02

A scene/resource pass has now inspected all eight recovered control/navigation packages (DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, TouchFeedback, MenuDock cursor-line, Selectionbar panel and Speller input field). Findings include independent background/shadow/segment branches in DirectTouchButton; separate frame/checkmark/background layers in Checkbox; outer/frame layers in Radiobutton; a shader-controlled OnOffSwitch body with `u_uncheck`; a dedicated two-texture TouchFeedback shader; layered MenuDock glow/cursor geometry; and Selectionbar panel/menubar/triangle/edge/shadow branches with explicit navigation-transparency inputs. Mesh sidecars expose vertex attribute and index counts, but exact mesh outlines, GLSL equations and bitmap appearance remain unverified until buffer decoding/export. See [the control/navigation material and mesh inventory](docs/oem-id8-control-navigation-material-mesh-inventory-2026-12-02.md).

Next: decode compact mesh buffers and bitmap payloads, then join parent PBW state/animation tracks to the scene uniforms. Do not treat printable scene strings or attribute counts as a pixel-accurate reconstruction.


### Decoded ID8 textures and mesh topology — 2026-12-02

The extraction workflow now successfully decodes all eight selected component packages. Run [46763038707](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46763038707), artifact `15548697690`, contains 20 decoded PNGs, raw vertex/UV/color/index arrays and manifests. The most significant new finding is the OnOffSwitch body mesh: 1,398 vertices and 648 triangles, unlike the quad-based Checkbox/Radiobutton layers. Selectionbar is composed from separate panel, menubar, triangle, edge and shadow geometry; DirectTouchButton's segment bar is a 40-vertex/20-triangle mesh with three UV sets. The decoded bitmaps are shader inputs/masks and must not be mistaken for final rendered colours. See [decoded textures and mesh topology](docs/oem-id8-decoded-textures-mesh-topology-2026-12-02.md).


### Start Menu tile background and masking — 2026-12-02

The global package also contains `tiles_background/wbitmaps.res`. Its single resource `tiles_mask.png` decodes to a 531×717 RGB grayscale vertical ramp (bright top → dark bottom), not a finished tile image. `ImportTileBackgroundAsset.pbw` exposes `ImageMaskedAppearance`, `Mask_POI` / `Mask_None`, image aspect-ratio fitting and calculated texture scales. `ImportTileBackground.pbw` forwards visibility, animated opacity, mask and fullscreen-graphic state. `BasicTile.pbw` confirms a layered tile composition with header, image/background, content preview, panel overlay, shadow, loading and cursor/focus paths. See [Start Menu tile background mask and composition](docs/oem-id8-startmenu-tile-background-mask-and-composition-2026-12-02.md).

### Research scope correction: application UI, not Start Menu — 2026-12-02

The reconstruction target is the **visual system inside applications**. Start Menu tiles, launcher tablet, Toolbelt and MenuDock are excluded as style references for app pages; their previous extraction notes remain historical/resource evidence only. Climate is one source of OEM graphics and component examples, not the scope boundary. The active research target is generic app page composition, settings/list rows, controls (switches, checkboxes, radio buttons, sliders, dropdowns and value lists), typography, in-app navigation/popups, original panel/control assets, and interaction/animation states. The extracted filesystem path census confirms app-oriented families such as LT_State_ListTable, LT_Table_SeatSettings, LT_Table_Equalizer, LT_Table_Efficiency, LT_Button_1Row/2Row/ValueList/Dropdown and LT_List_Regular; these paths still require payload-level verification. The new scope and extraction sequence are documented in [the application UI research scope](docs/oem-id8-application-ui-research-scope-2026-12-02.md).

### Application widget contracts: rows, value selectors and settings tables — 2026-12-02

A first payload-level pass now inspects generic application widgets rather than launcher elements. LT_Button_1Row and LT_Button_2Row expose semantic primary/secondary text classes, optional icons/graphics and tokenized layout variants. LT_Button_ValueList and LT_Button_Dropdown compose text, value-opener/input children and a stateful ValueList; dropdown layouts support multiple left/right stretch ratios. LT_List_Regular owns vertical scrolling, separators, spacing/raster, minimum row height, scrollbar and overdrag behaviour. LT_State_ListTable combines an optional static header, list, preview-content/map region and page navigation. Two non-climate page exemplars show distinct app compositions: LT_Table_Equalizer has nine slider/value channels and per-channel labels; LT_Table_SeatSettings combines driver/co-driver seat assets, focus regions, LHD mirroring and a dedicated side-switch touch area. These PBWs establish component contracts, not pixel-exact rendering or final numeric token values. See [the application widgets report](docs/oem-id8-application-widgets-list-rows-value-selectors-settings-tables-2026-12-02.md).

### Recursive application PBW inspection — 2026-12-02

A recursive wire-level pass has inspected nine app-oriented common widgets and preserved their source hashes and decoded trees in a local machine-readable snapshot. New Equalizer findings: nine separate label children, nine float slider inputs (descriptor defaults 0.0), seven additional offset inputs, explicit focused-slider state, and independent vertical label/control layout branches driven by named geometry tokens. SeatSettings contains separate driver/co-driver asset children, LHD mirroring and focus state, plus an independent empty touch-area child for switching seat sides. ListTable composes optional static header, list and a sibling preview region (map or content preview). Dropdown is a composite row with separate input/value-list children and adaptive left/right stretch ratios; the opened popup is a distinct overlay state with a list, touch separator, dimmer and position/height constraints. The compact 1Row/2Row/RegularList wrappers do not themselves expose the full implementation; their imports and parent composition must be traced before assigning their detailed visual contract. See [the recursive application PBW report](docs/oem-id8-application-pbw-recursive-inspection-2026-12-02.md).


### Application page composition: MediaPlayer, Efficiency and reusable panels — 2026-12-02

A third cross-application pass now compares MediaPlayer and Efficiency with Equalizer and SeatSettings. MediaPlayer is a composite player page with separate list, metadata and video regions, display-mode switching, scroll fades and a state-aware background-panel proxy. Efficiency is a dedicated table with EnergyFlow text and Forecast/Speed/Acceleration rating-slider groups, each with independent visibility/icon/text/rating and win/lose animation inputs. SeatSettings is confirmed as a full tablet page with static/dynamic content entry points, background overlay, cursor/shadow/foreground layers and separate headline text layouts.

The reusable app framework is also clearer: `PanelBackground` / `ImportPanels` expose panel type, corner geometry, opacity, container state, shadows, edges-only and navigation-transparency controls; WideTablet/Fullscreen templates expose distinct background, cursor, shadow, content and foreground render entry points. Popup templates are separate overlay compositions with their own dimmer, panel geometry, positioning and animation imports. This supports a shared application-page framework combined with app-specific content layouts; it does not imply one universal panel or identical screen composition.

See [application page composition, MediaPlayer, Efficiency and panel contracts](docs/oem-id8-application-page-composition-media-efficiency-panels-2026-12-02.md). Findings remain source-level; token names are not resolved dimensions and no pixel-accurate runtime reconstruction is claimed.


### Application content patterns: MyModes and VehicleStatus — 2026-12-02

The next cross-app pass adds two distinct content patterns. `LT_Table_MyModes` composes artwork, title/description text, round preview icon, flat/dim overlay, left/right time metadata and a continuous progress bar, with independent layout/render-pass branches. `LT_Button_VehicleStatus` is a specialized two-line list row with primary/secondary text classes, an icon-with-counter child, optional graphic, external icon-color controls and tokenized margins. These examples reinforce that ID8 application pages reuse text classes, list-entry contracts, geometry tokens and render/content regions while arranging content differently per app.

See [MyModes and VehicleStatus application content patterns](docs/oem-id8-application-mymodes-vehiclestatus-content-patterns-2026-12-02.md). As with earlier reports, this is PBW source evidence, not resolved pixel geometry or a runtime screenshot.


### Cross-application page archetypes and shared app shell — 2026-12-02

A payload-level comparison of `LT_State_MediaPlayer`, `LT_Table_Efficiency`, `LT_Table_Equalizer` and `LT_Table_SeatSettings` now separates four content archetypes: media playback with list/video/metadata regions; efficiency metrics with dedicated progress/rating slider assets; a nine-band equalizer with a dedicated interactive graphic and touch/controller signals; and spatial seat settings with independent seat artwork and touch targets. The 1Row/2Row imports confirm that text classes, list-scroll animation/bindings and click handling are shared dependencies rather than artwork drawn directly by each row wrapper. The regular list PBW also contains a separate Start Menu-specific variant; that branch is excluded from app-page style derivation.

The shared page templates distinguish fullscreen background/content/foreground entry points from overlay and popup compositions. Popup state owns its dimmer, panel sizing/positioning, arrow/touch/focus behaviour and removal lifecycle. `PanelBackground` is a reusable panel asset contract with corner, shadow, opacity and edge controls, but it contains several panel families including launcher-specific ones; asset variants must be classified before use. `StageBackground` spans launcher/stage states and is not treated as a definitive app-page background reference.

See [MediaPlayer, Efficiency and shared page composition](docs/oem-id8-application-pages-mediaplayer-efficiency-shell-composition-2026-12-02.md). Parent applet PBAs have been added to the temporary extraction workflow; their actual instance bindings are pending artifact completion. This report is source-level and does not claim pixel-accurate output.


### Parent PBA joins: Equalizer, SeatSettings and LiveCar — 2026-12-02

Parent applet PBA instances are now decoded for Equalizer, SeatSettings and LiveCar. The Equalizer applet is an `LT_State_Graphic` with a regular titlebar and a nine-channel Equalizer table; each channel's description is bound to a distinct text-resource FID candidate. The SeatSettings applet is an `LT_State_SeatSettings` with a seat-area table, seven dedicated seat-control widget types and a regular titlebar; its two seat-asset inputs carry three repeated AssetId FID candidates awaiting AssetDB resolution. Main/driver/co-driver seat subpages instantiate `LT_State_ListTable` with real 1Row/checkbox/stripline entries and separate standard content previews. LiveCar's `LT_Player_LiveCar` contains JourneyInfo, EnergyFlow, Efficiency and VEM regions plus separate SportContent and VehicleStatus list regions; this confirms Efficiency is a LiveCar content region, not a standalone settings page.

Launcher tile PBA (`LT_State_Wide_Bar_Tiles`) and SuperStack media widget PBA were identified as out-of-scope and excluded from app-page style derivation. The common MediaPlayer PBW remains a reusable template, but its parent application PBA has not yet been identified. See [the application PBA join report](docs/oem-id8-application-pba-joins-equalizer-seatsettings-livecar-2026-12-02.md). The SeatComfort asset packages are being pulled separately to resolve the seat AssetId candidates; no FID-to-mesh mapping is claimed yet.


### SeatSettings SeatGrafix asset scene and geometry — 2026-12-02

The SeatSettings AssetDB follow-up recovered the `ID8_SeatComfort_SeatBMW` SeatGrafix candidate. Its scene separates the base SeatImage, shadow, Rueko massage plane and seven highlight groups (Backrest, BackrestTilt, BackrestWidth, Headrest, Lumbar, Seat, SeatCushion). These correspond semantically to the seven dedicated seat-control widget types in the parent applet PBA. The mesh decoder found ten named shapes, each built from a four-vertex textured quad (two triangles), showing that the seat graphic is layered from independent planes rather than one dense 3D seat mesh. Parent AssetId values `0x50000238`, `0x5000023A` and `0x50000239` remain unjoined to the package numerically. The generic bitmap decoder rejected the seat artwork's record size, so the raw texture payload is preserved but not yet visually decoded. See [SeatGrafix AssetDB scene and geometry](docs/oem-id8-seatsettings-seatgrafix-assetdb-geometry-2026-12-02.md).


### MediaPlayer parent applets and dedicated media-entry controls — 2026-12-02

A complete census of 403 recovered applet PBAs finds 13 actual `LT_State_MediaPlayer` root instances across Connected Devices, PADI, Radio, SiriusXM and TV. Their page composition varies by applet: Titlebar/List/MetaInfo are common, while Video is independently included for video-capable pages. The richest ConnectedDevices instance mixes MediaEntry 1Row/2Row entries, icon-left rows, scroll labels, MetaInfo and VideoView. MediaEntry rows have dedicated cover/loading/gloss, playback, progress/buffer, time, frequency and download states; MetaInfo is a separate title/artist/cover/logo panel; VideoView adds progress/speedlock, popup panel background, BML touch controls and drag handling. See [MediaPlayer parent applets and media-entry widgets](docs/oem-id8-mediaplayer-parent-pbas-mediaentry-widgets-2026-12-02.md).


## MGU22 application page-system census and SeatGrafix follow-up

The 2026-12-02 application-page follow-up counts 411 physical PBA files as 403 unique payloads and 61 root-state types. `LT_Titlebar_Regular` appears 180 times across the unique PBA corpus, including ListTable, MediaPlayer, Equalizer and SeatSettings page archetypes. Launcher-only states are excluded from app visual-style inference.

The shared titlebar uses `LT_TextClass_Title` and four independent tokenized margins. MediaPlayer rows use dedicated primary/remaining-time text classes, a separate progressbar and independently laid-out cover/frequency/icon/time regions. Its metadata area is composed separately from the list and optional video region.

SeatSettings uses the `SeatGrafix` generated/model widget. The SeatBMW PBX scene has ten mesh-shape nodes: seat image, shadow, massage overlay and seven independent seat-zone highlights. Its 13 bitmap payloads use per-record 49/81/85-byte headers; all decode as RGBA8 when mip chains are accounted for (nine full chains, four single-level). The seven SeatGrafix highlight nodes share one quad geometry but use seven distinct zone textures, now mapped exactly in the PBX scene. The two main seat-rendering textures are now exported as PNG mip levels with the reproducible variable-header decoder. The decoder is `tools/decode_ramses_27_mipmap_bitmaps.py`; its size-detection tests are in `tests/test_ramses_27_mipmap_bitmaps.py` and run in the Python CI stage.

See [application page-system census and SeatGrafix shader/texture follow-up](docs/oem-id8-application-page-system-census-seatgrafix-shader-texture-followup-2026-12-02.md) for counts, token names, asset evidence, hashes and unresolved work.


## MGU22 shared application title, typography, separator and popup contracts

The 2026-12-02 follow-up documents the common `LT_Titlebar_Regular` contract and its title text class, four independent edge-margin tokens and specialist graphic variants. The 403-unique-PBA census confirms broad use across ListTable, Regular_ContentHidden, MediaPlayer, Equalizer and SeatSettings page archetypes.

Text classes expose separate font size/style, line height, baseline, alignment, opacity, truncation and scroll/fade parameters. Popup headers use independent primary/secondary text classes and a separately controlled stripline. SmallPopup content (static header/list and scrolling list) is distinct from the BasicPopup overlay/panel/cursor/focus layer. The regular list stripline is an asset-backed widget with its own height and margin tokens, not a generic CSS border.

The same report records exact SeatGrafix highlight-node-to-bitmap joins for all seven adjustable seat zones, base seat artwork and two shadow layers. All thirteen SeatBMW bitmaps now decode consistently as RGBA8 when their nine complete mip chains and four single-level textures are correctly handled.

See [shared application title, typography, separator and popup contracts](docs/oem-id8-common-application-title-typography-separator-popup-contracts-2026-12-02.md).


## MGU22 SeatSettings Rueko, adjustment-point and massage-preview pipeline

The SeatSettings follow-up traces the Rueko adjustment arrows to the dedicated `id8_seatcomfort_points` model, with seven semantic focus zones, separately controlled visibility/inactive states, four directional adjustment arrows and five dedicated material effects. The model contains 41 unique mesh shapes and 19 single-level RGBA textures.

`LT_PreviewTable_SeatMassage` composes separate Seat, SeatOverlay and Massage assets. Driver and co-driver parent PBAs correlate `High=1` with Massage resource candidate `0x50000281`, and `High=0` with `0x50000282`. The two massage model packages have materially different topology: HIGH uses ten semantic active points in two five-position rows; LOW uses three active points and a distinct simpler wobble shader. Both share the same source-derived shadow shader program. The report details the shader equations, byte layouts, animation controls and remaining FID registry uncertainty.

The extraction workflow now decodes effect shader sources from the SeatComfort point model, overlay surface and 3D seat/massage assets. See [SeatSettings Rueko, points and massage preview pipeline](docs/oem-id8-seatsettings-rueko-points-and-massage-preview-pipeline-2026-12-02.md).


## MGU22 shared application list, row and content composition census

The 403-unique-PBA census confirms that internal app pages predominantly use one-row settings entries, dedicated switches/checkboxes/radio buttons, a separate list stripline and an optional sibling content preview. Excluding launcher/tile roots, the corpus contains 304 generic `LT_Button_1Row` instances, 66 `LT_Button_1Row_1IconLeft`, 79 OnOffSwitch controls, 29 one-row checkboxes, 17 one-row radio buttons, 107 regular striplines and 121 standard preview tables.

The report follows the one-row and two-row PBW compositions, the vertical scroll-area geometry/scrollbar contract, and the stripline's separate asset/shadow pass. It distinguishes specialized MediaPlayer rows from generic application rows and excludes tile/Start Menu structures from the visual-style conclusions.

See [common application list, row and content composition census](docs/oem-id8-common-application-list-row-and-content-composition-census-2026-12-02.md).


## MGU22 internal application page shells, panel and stage-background architecture

The common widget library exposes different internal app page shells rather than one universal card/background: BasicList uses a dynamic default PanelBackground and a shared titlebar; BasicPlayer uses panels plus StageBackground; BasicWideTablet_NoPanel and SeatSettings use StageBackground without ImportPanels; BasicOverlay uses the popup panel type; BasicPopup separates outer overlay/panel/cursor from the inner popup list content.

PanelBackground is a parameterized asset surface with independent dimensions, corners, edge-only mode, background opacity, navigation/second-level states and five independent shadow regions. ImportPanels couples visibility/opacity to content and container state and puts the panel in its own dynamic render pass. StageBackground is a separate shared environment asset (id8_Background_Stage) with StageType/Visible/SpotBrightness controls. The report details these layers, source hashes and unresolved panel-type-to-asset joins.

See [internal application page shells, panel, stage and popup architecture](docs/oem-id8-internal-app-page-shells-panel-stage-and-popup-architecture-2026-12-02.md).


## MGU22 application panel and StageBackground shader assets

The new asset-level pass decoded the actual `WIDGET_PANEL_BASIC`, `WIDGET_PANEL_POPUP` and `WIDGET_BACKGROUND` packages. The basic app panel is a three-channel RGB material mask composed with three external color inputs, a 32×32 single-channel noise resource and separate geometry passes for corners, edges, shadows and navigation-selection shadow. The popup uses a different panel face material and a four-texture edge composition shader. The StageBackground is a separate full-screen quad with independent gradient, glow, home-spot and player-list-spot branches; it is not the page panel.

Mesh geometry counts, bitmap dimensions, shader equations, source hashes and unresolved Content/theme joins are documented in [application panel and StageBackground geometry and shaders](docs/oem-id8-app-panel-assets-stage-background-geometry-and-shaders-2026-12-02.md). A channel-separated visual reference sheet is included with the research artifacts.


## MGU22 application panel and stage Content bindings

The 2026-12-02 follow-up joins page shell enums to actual app-state PBWs and traces Content input names to material uniforms. BasicList uses the `default` panel mode; BasicPlayer authors `PanelType=player` and `StageType=player` with its panel hidden by default; BasicOverlay authors `PanelType=popup`; BasicPopup is a separate `ImportPanelsPopup` / `PopupTouchBG` composition. MediaPlayer uses the PlayerBasic root, while SeatSettings and Rueko import `StageBackground` in `player` mode without `ImportPanels`.

The basic panel asset's declared defaults include SizeX=600, SizeZ=700, CornerSizeZ=300, ShadowWidth=50 and ShadowStrength=0.7. The popup asset declares CornerSizeZ=10, and StageBackground declares a 1920×720 model size. These are asset defaults, not final on-screen values: PanelBackground passes size and symbolic geometry-token overrides from the page shell.

Exact shader Content bindings are now recorded: Basic panel face A/B/C uses P1/P3/P2; popup face A/B/C uses P3/P2/P1 and has five distinct edge Content inputs; StageBackground uses B1/B2/B3/B5/B6 for its gradient, glow and spot colors, while B4 is declared but unbound in this scene. The system color registry does not resolve these Content IDs to final RGB values; panel geometry tokens also remain unresolved.

See [application panel/stage Content bindings and page-type selection](docs/oem-id8-application-panel-stage-content-bindings-and-page-type-selection-2026-12-02.md) and the [machine-readable binding map](docs/data/oem-id8-application-panel-stage-content-bindings-2026-12-02.json).


## MGU22 application panel and StageBackground Content color registries

The missing Content color join is now resolved from the DIDUI BMW `colorregistry_*.ptc` files. The base `colorregistry.ptc` has 948 definitions but does not contain the generic app panel face or StageBackground B1–B6 keys. Eight mode-specific registries each contain 610 definitions, with a matching `colorMode` tag on every record.

The generic panel face colors vary by profile: Adaptive uses P1/P2/P3 `#151C25 / #1B232E / #212B39`; Sport uses `#0A0A12 / #1F2232 / #272B45`; MPA uses `#1B232E` for all three faces. Panel edge, focus and triangle accents remain constant across all eight checked profiles. StageBackground B1–B6 vary much more strongly and must be taken from the active colorMode. The static files prove that these profiles exist, but not which colorMode a particular head unit currently selects; Adaptive is a reference profile, not a proven universal default.

The source code also exposes the HMI's Color Registry Inspector (`8079/ColorRegistryWS`) and Const Registry Inspector (`8079/ConstRegistryWS`). Their read requests are documented in the report. The live Const Registry is the next source for the still-unresolved page-shell geometry tokens; generic shadow constants and asset defaults must not be substituted.

See [application panel and StageBackground Content colors](docs/oem-id8-app-panel-stage-content-colorregistry-2026-12-02.md) and the [machine-readable mode palettes](docs/data/oem-id8-content-colorregistry-app-palettes-2026-12-02.json).


### Complete common PBW inventory and parser correction — 2026-12-02

A re-download and raw-wire pass over the verified global ID8 artifact found a parser defect: the previous inventory helper assumed every PBW had exactly one outer field-1 envelope. The corpus actually uses repeated field-1 records, field-2 records and mixed field-1/field-2 roots. The corrected parser now decodes the complete wire message and preserves root field counts without assigning undocumented meanings. It successfully parsed **653/653 PBWs with zero wire-format errors**: 532 field-1-only, 76 field-2-only and 45 mixed-root files. A provisional filename filter excluding 45 explicitly launcher-oriented PBWs leaves 608 application/shared-library candidates; this is a working scope filter, not proof that every candidate is app-only. Regression tests cover single- and multi-field roots. See [the PBW inventory parser correction report](docs/oem-id8-pbw-inventory-parser-correction-2026-12-02.md). The corrected inventory tool is `scripts/research/mgu22_common_widget_inventory.py`.

**Next:** generate and retain the full corrected JSON inventory, then build the recursive PBW import/dependency graph and join it to the 403 unique parent applet PBAs. Start Menu/tile structures remain excluded from app-page style derivation.


### Common application PBW import-reference census — 2026-12-02

The corrected 653-file inventory finds 1,110 import-token occurrences across 212 distinct logical import symbols. The most common dependencies are scroll-area animation bindings/vertical-list animation and primary list text classes, followed by tablet shell/render-pass/animation/shadow/cursor modules. Only four symbols match PBW basenames inside the selected common-widget directory; this does not mean other modules are absent, because imports may resolve elsewhere in the full filesystem or through loader metadata. Application page records show distinct contracts for ListTable, SeatSettings, LiveCar, Equalizer, Efficiency, MyModes, Dropdown and Slider. See [the common application PBW import census](docs/oem-id8-common-application-pbw-import-census-2026-12-02.md) and [machine-readable inventory summary](docs/data/mgu22-common-widget-inventory-summary-2026-12-02.json).

**Next:** resolve import symbols against the complete filesystem path inventory and join parent PBA instances to their page PBWs and imported modules. Do not infer missing modules from a single-directory basename scan.


### Full-package PBW import-resolution first pass — 2026-12-02

The complete selected artifact contains 1,861 PBWs (not only the 653 common-widget PBWs), plus 1,233 RES, 1,219 IDS, 14 PBX and 14 attributes files. All 1,861 PBWs parsed with zero wire-format errors. The full scan found 1,385 Import-token occurrences across 212 symbols. A first-pass case-insensitive filename heuristic finds 55 candidate symbols; 157 remain unresolved (not missing). The most frequent unresolved families include ScrollArea animation bindings and shared text-class identifiers. Filename candidates can be ambiguous and are not yet proven runtime edges. See [the full-package import-resolution report](docs/oem-id8-full-package-import-resolution-2026-12-02.md) and [machine-readable partial census](docs/data/mgu22-full-package-import-resolution-2026-12-02.json).

**Next:** scan RES/IDS/PBX/attributes and PBVAR/PBC registries for definitions and aliases, then use OAP metadata and PBW instance context to resolve duplicate candidates. No PBA-to-PBW app-instance graph is claimed yet.
