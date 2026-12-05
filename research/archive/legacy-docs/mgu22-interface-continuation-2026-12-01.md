# MGU22 climate interface — continuation checkpoint

**Date:** 2026-12-01  
**Branch:** `research/mgu22-resource-id-joins`  
**Scope:** continue native MGU22 research without requesting new user uploads. The current research focus is global ID8/MGU22 window rendering, shared components, theme/color infrastructure, icons, typography, focus and interaction—not Climate-only analysis. Climate findings remain one reference sample.

## Conversation-history boundary

The retained cross-chat context covers the substantive MGU22 findings from the numbered `Проверка данных IHKA` discussions, including the 1–31 workstream. The complete verbatim bodies of all numbered conversations are not available in this session, so this note does not claim to have replayed every message. It carries forward the recorded evidence and checks it against the current branch contents.

## Repository audit

At the time of this checkpoint, the branch head is `ae962ca0921e7deacd1672e8f28b25a3e3b087a2` (`Make exact CAFD decoding the next BDC research step`). The branch contains the detailed climate UI research documents, parsers, decoded resource manifests, shader sources and tests. No changes were made to `main`.

Key source-of-truth documents:

- `docs/oem-main-climate-page-topology.md` — actual production main-page widget topology.
- `docs/oem-main-climate-pba-parameter-flow.md` — PBA-authored parameter maps/defaults.
- `docs/oem-climatemenu-slider-contract.md` — ClimateMenu and manual-slider PBW contracts.
- `docs/oem-buttonbarslider-decoded.md` — decoded five-position progress slider, shaders, curves and procedural background.
- `docs/oem-climatemenu-value-provenance-followup.md` — negative controls and unresolved live `Value` provider.
- `docs/oem-climate-hmi-fid-registry-and-navigation-map.md` — recovered HMI resource references and 28 HAXN identifiers.
- `docs/oem-mgu22-hmi-fid-registry-hunt.md` — global registry search and identifier namespace boundaries.
- `docs/oem-climate-applet-hmi8-resource-list-and-provider.md` and `docs/oem-climate-applet-native-services.md` — Hmi8 applet/provider and native-service evidence.

## Consolidated UI findings

### Production page — not the demo round dial

The production PBA is `st_car_climate_2023_main_player_haxn.pba`. Its main visual components include:

- automatic and manual climate tables;
- seven manual-mode buttons;
- three numeric manual sliders (left/right/center);
- two side `LT_Slider_ClimateMenu_8_2` sliders and one center touch variant;
- lower climate-menu/selection controls and title/bar components.

The circular `LT_Slider_ClimateRound` is present in a separate reusable/demo asset set, not in this production main PBA. Its geometry/shader work is useful OEM reference material but is not evidence of the production page's central control.

### ClimateMenu slider

The exact chain is:

`main PBA → LT_State_ClimateMenu_8_2 → LT_Slider_ClimateMenu_8_2 → id8_button_bar_slider.Value`.

The button-bar resource delivery has been recovered and decoded; the earlier statement in the initial PBA-flow report that it was missing is now corrected there. Its display contract has five positions (0–5), with independent fill/glow curves, four shader-defined gaps and a procedural background.

This proves only the mapping from numeric `Value` to visual progress. It does not identify the vehicle function. The separate `LT_Slider_ClimateBar` is explicitly temperature-typed, but that contract cannot be transferred to ClimateMenu.

The `fan_speed_overlay` PBA is only a generic information overlay and contains no direct slider/value link. The wider PBA string report has two additional ClimateMenu widget-name occurrences in `hmicoredummyid8.pba`, but the raw dummy PBA bytes are not currently present to recover parent bindings.

### Other main-page parameter families

- Automatic table: `LevelDriverUpper`, `LevelCoDriverUpper`, `LevelDriverLower`, `LevelCoDriverLower`, `LevelWindscreen`, `Recirculate`, `AnimationEnabled`, `Off`, `OffText`, plus steering-wheel heating/touch fields.
- Manual table: `IconWindscreenDemister`, `IconVentilation`, `WindscreenDemisterActive`, four seat-zone active flags, `Climate2Zone`, animation levels, off state/text and left/right seat heating/ventilation values.
- Manual numeric sliders: `TextValue`, `TextSeparator`, `TextMaxValue`, `IconTop`, `IconBottom`, `Value`, `TopButtonFID`, `BottomButtonFID`. Authored display defaults are `0 / 5`; this does not prove a five-step fan signal.
- ClimateMenu: `Text`, `TextBig`, `IconLeft`, `IconRight`, `Value`, `RightButtonFID`, `LeftButtonFID`.

For both slider families, the button FIDs terminate at `eParam_InputSubWidgetFocusId`: they are HMI focus/navigation IDs, not vehicle commands.

### HMI resource IDs

Five PBA references have been recovered but not resolved to the global registry:

- `0x20033340` — `Text`
- `0x5000090E` — `IconLeft`
- `0x50000137` — reused as `IconRight`, manual-table `IconVentilation`, and selection-bar `Icon`
- `0x50000A00` — `IconBottom`
- `0x50000A01` — `IconTop`

The four generic climate slider icon widgets (ArrowDown, ArrowUp, Minus, Plus) exist, but no direct FID-to-bitmap join was found. RAMSES 128-bit `.res.ids` hashes, RAMSES TOC/payload indexes, PBA 32-bit references, HMI focus IDs, SOME/IP deployment IDs and RHMI/OAP IDs remain separate namespaces.

### HAXN/activity graph

Hmi8 reports establish 28 strings under `applet/car_climate/`, including main player, bar, selection bar, settings, driver/passenger preferences, air-quality pages, auxiliary/2nd/3rd-row pages, popups and overlays. `ClimateApplet::createActivities()` registers a subset through `addActivity()` under repeated `isCoded()` checks. `getAppletXmlFiles()` returns HAXN resource identifiers; they are not proven literal XML/PBA filenames. Names alone do not prove navigation transitions. A real transition graph still requires explicit event/action wiring or Hmi8 call sites.

### Native applet/provider

`car_climate.xml` registers `ClimateAppletServices`, `ClimateApplet`, `CClimateAppletVariantClient`, `CarClimatePublish` and `CAppletDeveloperSidPublish205` under AppletId `0x205`.

Hmi8 disassembly confirms `ClimateApplet::onInitialize()` constructs `ClimateProvider`; the constructor is at `0x7c660e4` in the inspected build. Hmi8 strings support binding `ACTIONURI_CAR_CLIMATE` and acquisition of `IDevCarClimateMaster`. The available notes list getter/status callbacks and setters for blower level/style, temperature, distribution, recirculation, A/C, seat climate, steering-wheel heating, rear climate, air quality and scent.

The native provider-to-PBA mapping is still unresolved. The ClimateMaster proxy is a direct Hmi8 dependency in the inspected build; the separate climate proxy DSO is not listed in that Hmi8 NEEDED list. The proxy symbols are useful leads but do not prove which interface drives a particular widget.

## Negative checks retained

1. The main production PBA does not instantiate `LT_Slider_ClimateRound`.
2. The fan-speed overlay PBA does not contain the ClimateMenu slider or a `Value` field.
3. No `fan_speed` semantic string was found in the indexed PBA string content.
4. The five 32-bit HMI references were not resolved in the focused climate payload or current branch registry search.
5. The OAP/RHMI SOME/IP catalog and resource IDs are not the native ClimateApplet PBA/HAXN registry.
6. The current branch has no global FID/TextDB/icon registry or complete HAXN transition graph.
7. No live HMI model trace or target-car SOME/IP capture is available in this research context.

## Next no-upload work

1. **Native provider path:** continue from the already recorded Hmi8 constructor address and method/symbol notes. Build a call-pair inventory for each `DevClimateMaster::set*` / `onStatus*` pair, beginning with blower level, recirculation, A/C sync and auto status. Only mark a PBA field join where a call site or shared model object proves it.
2. **Variant/activity graph:** map each `isCoded()` branch in `createActivities()` to its activity string and coding predicate, then produce a resource/activity table. Do not invent page transitions.
3. **Text/icon registry hunt:** search the existing filesystem inventory for non-climate shared HMI registries, localization catalogs, applet manifests and asset indexes. Search decimal and byte-encoded forms of the known FIDs only after validating the representation against multiple known references.
4. **UI model normalization:** create a table separating widget input, authored default, runtime producer, requested command, reported status, display formatting and confidence. Keep unresolved fields explicitly unresolved.
5. **Round out component coverage:** after the provider/activity pass, audit actual production widgets (automatic/manual tables, manual buttons, numeric sliders and overlays) rather than spending more time on the non-instantiated round dial.

## Evidence labels

- **Confirmed:** direct PBA/PBW/PBX, XML, ELF symbol/disassembly or exact resource-hash evidence.
- **Strong lead:** consistent cross-source evidence, but missing a direct binding.
- **Hypothesis:** plausible interpretation requiring a further join.
- **Unknown:** not resolved.

No new vehicle-control semantics, actuator IDs or command mappings are inferred in this checkpoint.


## Scope update — global HMI, not climate-only (2026-12-01)

The next research phase is system-wide MGU22 rendering. Climate is retained only as one decoded sample family. See [global HMI rendering research](mgu22-global-hmi-rendering-research.md) for the UITheme service lead, generic shared-widget and icon samples in the filesystem inventory, evidence boundaries, and no-upload research plan.

Important correction: `docs/mgu22-ui-design-system.md` and README palette values describe the custom 2–5 Zone Climate application. They are not recovered OEM MGU22 theme tokens. Do not treat them as BMW's original palette.

Priority has changed from ClimateProvider-to-widget mapping to:
1. UITheme proxy/stub interface and runtime consumers;
2. shared `ImportMenuBarPanelFadeTrigger.pbw` behavior;
3. generic `assetDB/icons/class_default` widgets and bitmap packages;
4. cross-applet PBW/PBX/PBA comparison for layout, colors, focus, state and animation;
5. global font and resource registry discovery.


## Scope pivot — global MGU22 HMI rendering

The user explicitly redirected the investigation away from Climate-specific work. The active scope is now platform-wide:
- common window and panel composition;
- reusable widgets and PBW/PBA/PBX contracts;
- OEM theme/color services and palette;
- icon families and bitmap/resource-ID joins;
- typography;
- focus, selection, enabled/disabled states and event routing;
- transitions and animation behavior.

The global research ledger is `docs/mgu22-global-hmi-rendering-research.md`.

### Archive audit and next extraction step

The currently uploaded `MGU_climate_upload.zip` was inspected: it is a Climate-filtered subset selected from the original `ivi_fs.zip`, `ext_fs.zip` and `ROOT_rootfs.zip`, not the complete filesystem archives. It contains neither raw UITheme/Hmicolor ELF payloads nor the shared generic PBW/icon binaries needed for global rendering analysis. The separate ELF string scan is also Climate-keyword scoped.

Use the existing system-wide `tools/collect_mgu22_global_hmi.py` against the extracted full filesystem. It collects the complete shared HMI tree and ID8 assetDB, global theme/color/context/font resources, descriptors and referenced visual dependencies, with hashes and a manifest. This is the intended route to unlock actual binary decoding; no additional Climate-only extraction is needed.

### New inventory findings

The existing filesystem inventory contains these separate SOME/IP families (all captured as stripped AArch64 ELF objects):
- UITheme proxy/stub — Build IDs `667e146bd2c74805a376e160f1238e132172869c` / `9b3c23eb8599cefd0f353002e7dfad30b770ac2f`;
- Hmicolor proxy/stub — Build IDs `0fb8e3892ea7a5ca29a6c08526948d260d3537e6` / `4b56fa4881a74ddacf22fbb7d720a53cf52b3ee7`;
- ColorRegistryUpdateService stub only — Build ID `38350f6d6fe919f9ad53827a2c43a19d1392857`;
- HmiContext2 proxy/stub — Build IDs `2df911c91d2804a1f3023b0944221683289c9848` / `269eeebb46cff0fd8cc2b3f814d18e0aeb1187ba`;
- HmiMenuSettings proxy/stub — Build IDs `42248de755ab7d0ec59901bba97f91afd94b41c8` / `29291554192c471898469968eb66d4cce65ce1f3`.

This is evidence that appearance/color infrastructure and HMI context/menu state are split across several service families. Exact interface contracts, service IDs, methods, event fields and responsibilities remain undecoded; do not assume UITheme alone owns all palette values or infer menu behavior from library names. The current inventory search did not find a file named `someip-interfaces.json`, but that negative search does not rule out differently named deployment metadata or interface data embedded in packages.

The inventory also contains a generic shared widget:
`ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/ImportMenuBarPanelFadeTrigger.pbw`,
and independent icon packages under `id8/assetDB/icons/class_default/`, including SelfLevelingSuspension SUV/Sedan variants and SelfTimer. These are the next non-climate PBW samples for validating generic node semantics and resource joins.

### New collection utility

Added `tools/collect_mgu22_global_hmi.py` on this branch. It collects the complete shared HMI tree and ID8 assetDB, global theme/color/font/context components, font files, descriptor references and visual dependencies, with a SHA-256 manifest. It has not been run in this session because the raw filesystem bytes are not present in the current indexed Library material.

### Evidence boundary

The current Library materials include a filesystem inventory and climate-oriented extracted reports/scripts, not the raw bytes of the generic PBW/icon packages or global theme/color ELF files. Therefore this pass identifies concrete targets and improves the collection workflow; it does not claim to have decoded those binaries or recovered OEM color values.


## Pause marker — resume global HMI research later

**Status:** paused on 2026-12-01 at the user's request. Resume from this section; do not restart the Climate-only investigation.

### Work completed during this continuation
- Audited the uploaded archive manifest and confirmed it is a Climate-filtered subset, not the original full filesystem ZIPs.
- Re-read and reviewed the extracted-filesystem collector. It requires an extracted root directory, so it was not directly usable when only the original filesystem ZIP archives are available.
- Added `tools/collect_mgu22_global_hmi_from_archives.py` to collect the global HMI dataset directly from `ivi_fs.zip`, `ext_fs.zip` and `ROOT_rootfs.zip`, without unpacking the full images. It preserves the complete shared `/usr/share/hmi` tree and ID8 `assetDB`, plus global theme/color/context/font candidates and selected package/service metadata. Each copied member is SHA-256 indexed in a manifest.
- The archive collector has been committed but has **not** been run: the original three filesystem archives are not present in the current accessible files. No binary decoding or OEM palette recovery is claimed.

### Next actions that can be done without another upload
1. Inspect the repo's PBW/PBA/PBX parsers and resource-container readers; identify which can decode the generic shared menu widget and icon packages once collected.
2. Review the archive collector against known archive path conventions and add tests using synthetic ZIP fixtures (including nested root prefixes, duplicate member names across source archives, large service binaries and malformed archives).
3. Add a generic component-analysis report template and a resource-join utility that keeps PBW/PBA references, RAMSES resource hashes, focus IDs and SOME/IP IDs in separate namespaces.
4. Continue searching existing repository artifacts and the already indexed filesystem inventory for package/deployment metadata, without treating absence from the Climate-filtered upload as a negative finding.
5. When the original archives become available locally, run the archive collector and proceed directly to ELF interface analysis, shared PBW graph decoding and icon resource joins.

### Resume point
Start with the archive collector and parser/test audit. The current research branch remains `research/mgu22-resource-id-joins`; do not commit to `main`. Latest change at this pause marker: archive collector addition (commit SHA recorded in the GitHub history).


## Continued work after the pause marker — 2026-12-01

The user resumed the work. The investigation remained on the global MGU22 HMI track.

### Collector fix and regression coverage
- Removed the 128 MiB exclusion from the archive collector. Large global theme/color/context service binaries are no longer silently dropped based on size.
- Added `tests/test_collect_mgu22_global_hmi_from_archives.py` for nested archive prefixes, case-insensitive ID8 paths, service/deployment metadata, duplicate member paths across archives, manifest SHA-256 integrity and corrupt ZIP rejection.
- Added the collector test to `.github/workflows/tests.yml`.
- Verified GitHub Actions run **46673150926** completed successfully, including the new collector test and the full existing regression sequence:
  https://github.com/santtiaga/2-5-zone-climate/actions/runs/46673150926

### RAMSES identity-join hardening
- Audited the compact RAMSES decoder and found that duplicate TOC hashes and duplicate `.res.ids` semantic IDs could silently overwrite earlier dictionary entries.
- Added explicit duplicate checks in `tools/decode_ramses_27_compact_meshes.py`.
- Added `tests/test_decode_ramses_compact_resource_ids.py` for the per-64-bit-half byte-order transform and duplicate TOC/sidecar rejection.
- Added that test to CI.
- The same successful Actions run **46673150926** includes the new RAMSES identity test.

### Parser audit conclusions
See the “Parser and collection-tool audit” section in `docs/mgu22-global-hmi-rendering-research.md`. In short:
- PBW logic graph parser exists, but lacks its own regression test and still exposes structural node/port IDs without universal semantic labels.
- PBA parser covers the observed subset and has tests; fields outside that subset remain unknown.
- RAMSES bitmap decoder is version-specific and enforces complete sidecar-to-main-TOC coverage.
- Compact mesh/effect decoder now rejects duplicate TOC and sidecar identities; the 27.x format checks remain essential.

### Current state and next steps
No original filesystem archives were available, so no OEM PBW/icon/ELF binary was newly decoded and no BMW global palette values are claimed. The archive collector and identity-join safeguards are now CI-tested.

Resume next by:
1. Add focused synthetic tests for `inspect_mgu_pbw_logic_graph.py` (named nodes, source references, inline nodes, unknown/raw fields and malformed/truncated protobuf).
2. Add fixture-driven tests for RAMSES bitmap sidecar coverage and TOC/data-index separation.
3. Review archive collector path matching against the actual member prefixes recorded in the source archive manifest; when the three original ZIPs are accessible, run it and decode `ImportMenuBarPanelFadeTrigger.pbw` plus independent `class_default` icon widgets.
4. Continue interface/deployment metadata discovery for UITheme, Hmicolor, ColorRegistryUpdateService, HmiContext2 and HmiMenuSettings.

Latest CI-tested workflow commit: `dd837138424291cbf0dfe27838ed4d1cba1e1f36`. All work remains on `research/mgu22-resource-id-joins`; `main` was not changed.


### Further no-upload parser hardening
- Added synthetic PBW logic-graph tests in `tests/test_mgu_pbw_logic_graph.py` and enabled them in CI. The tests cover named nodes, source references, inline nodes, raw bytes and malformed protobuf input. GitHub Actions run **46673326935** passed.
- Added a duplicate main-TOC hash guard to the RAMSES 27 bitmap decoder and tests for semantic sidecar joins and full TOC coverage in `tests/test_decode_ramses_bitmap_resource_ids.py`.
- Enabled bitmap identity tests in CI. GitHub Actions run **46673459372** shows the PBW logic graph, compact-mesh identity and bitmap identity test steps all completed successfully.
- The compact mesh decoder's duplicate TOC/sidecar checks and their tests also passed in run **46673150926**.

The next useful code-only task is to add fixture tests for the full bitmap decoder's TOC-index versus payload-order behavior, and then review the archive collector against the exact original ZIP member prefixes. No OEM binary decoding has been performed because the full filesystem ZIPs are still not available in the accessible files.


## PBA structural diff added (2026-12-01)

At the user's request, added:
- `tools/diff_mgu_pba.py` — compares component instances, child widget instances, parameter mappings, authored overrides and root input records across two PBA files;
- `tests/test_mgu_pba_diff.py` — six regression tests, including duplicate child names and multiset changes;
- CI step in `.github/workflows/tests.yml`;
- usage and evidence limitations in `docs/mgu22-global-hmi-rendering-research.md`.

The tool was verified by fetching all four committed files from `research/mgu22-resource-id-joins`. The workflow is configured to run the new test on branch pushes. A completed Actions result for this latest push has not yet been verified, so do not report the new test suite as CI-passing until the run is checked.


### PBA parser-to-diff integration hardening (2026-12-01)

- Extended `tests/test_mgu_pba_diff.py` from six to seven cases.
- Added a synthetic binary PBA fixture using the observed protobuf-wire subset: top-level PBA name, component instance, child widget, parameter mapping and authored text override.
- The integration test writes baseline/candidate PBA bytes, calls the real `parse_pba()` parser on both, then verifies that `diff_pba()` detects changed mappings and overrides.
- Commit: `e37b8dfd2ebc3832ce97e2b70b0d8b66e0c65d68`.
- CI for this exact commit has not yet been checked. Previous PBA structural-diff commits did pass the workflow, including run **46675576865** for checkpoint commit `69b355d9ce4875d920206343dc0bf445a5d5f4f0`.


### PBA serialized-order diff

- Extended `tools/diff_mgu_pba.py` to report before/after order for top-level component instances and child widget instances.
- Added regression tests for component reordering and child-widget reordering.
- Ordering is reported as a structural observation only; it is not interpreted as draw order, z-order, layout stacking or runtime execution order.
- Commits: `cd9be2637d1603c6379bfadf72ccdbb3b7a832ad` (tool), `9f3a1054a0e2bff1cbea187fa6f9cf6a10362827` (tests), `741b4ff46f50710a53219963db442530654e9545` (research note).
- The binary parser-to-diff integration test passed in GitHub Actions run **46677613282**. The new ordering regression tests passed in GitHub Actions run **46677822192**: https://github.com/santtiaga/2-5-zone-climate/actions/runs/46677822192


### Cross-artifact inventory builder

- Added `tools/build_mgu22_cross_artifact_inventory.py`: consumes decoded PBA/PBW JSON and RAMSES bitmap manifests, then emits a unified JSON inventory.
- Candidate PBA-child → PBW-source edges are emitted only for exact normalized widget-name / PBW filename-stem matches; duplicate matches are reported as ambiguous.
- PBA 32-bit FIDs, PBW node/port IDs and RAMSES 128-bit identities remain separate namespaces. No FID-to-bitmap mapping is claimed.
- Added seven tests in `tests/test_build_mgu22_cross_artifact_inventory.py` and enabled them in `.github/workflows/tests.yml`.
- Commits: tool `87810fcb4912b96d0bb80865d227e3a4ee710768`; tests `fbb6e7489f7c60ed6629f19867012a31744e7c07`; workflow `fe39e79ccb26944c6b6672da49a5e5566ee23d05`; research doc `ed359d172dfd4ff0f9fe78d900cd4c0fd61ebfea`.
- The workflow commit passed in GitHub Actions run **46678465938**; the explicit `Run cross-artifact inventory tests` step completed successfully.


### PBA fixed64 reference investigation

- Corrected the parser to retain the complete fixed64 value from observed wrapper fields 68/69, including high32, low32 candidate, raw bytes and nested protobuf field path. The former `fid` low32 field is retained only as a backwards-compatible alias and explicitly labelled unverified.
- Updated the cross-artifact inventory to keep the full observation and avoid labelling it a confirmed 32-bit FID.
- Added `tools/scan_mgu22_fixed64_reference_occurrences.py` to scan extracted directories and ZIP members for full uint64 and split 32-bit byte patterns in both endiannesses, plus textual hex forms.
- Scanner output records offsets and is explicitly candidate evidence only; no mapping to RAMSES bitmap hashes is claimed.
- Added parser and scanner regression tests; scanner suite is wired into CI.
- Commits: parser `e0301aa677e498249a692d658bba9ab384c296fa`; parser tests `a5923081ff62a97081766fa51057157ba5b4d3eb`; inventory update `1b722455883bdf83d056ae74b440de1160646db5`; scanner `97bc24a33a528c9ecfdec126b3aa106b7725d62d`; scanner tests `3addd3cc6e20903348ace5894e91face273b61e7`; CI workflow `5950d225eb29f46dd1a35c115742b4ace4f2acad`.
- The parser path fix and scanner suite passed in GitHub Actions run **46679048411**; the complete latest workflow, including the inventory and scanner tests, passed in run **46679096938**: https://github.com/santtiaga/2-5-zone-climate/actions/runs/46679096938.


### Global HMI FID registry hunt

- Revisited existing source-level PBA evidence: five authored IDs are known (0x20033340, 0x5000090E, 0x50000A00, 0x50000A01, 0x50000137). The last is reused across several parameter/component contexts, but its global registry record and final artwork remain unresolved.
- The previous 413-entry scan was Climate-subset-only. It cannot answer whether a registry exists elsewhere in the full MGU22 image.
- Added tools/scan_mgu22_hmi_fid_registry.py: scans extracted filesystem roots and ZIP/TAR/TAR.GZ members for uint32 little/big endian, hex and decimal spellings, recording source/member, offset and surrounding context.
- Added regression coverage for pattern variants, offsets/context, chunk-boundary deduplication, ZIP, TAR and extracted-root scanning. The suite is wired into GitHub Actions.
- No new filesystem upload was required. The actual global scan has not been run because the full source archive bytes are not available in the current working context.


### FID registry scanner context fix

- Code review found that cross-chunk matches were detected, but their left context could be shorter than the requested window because the scanner retained only pattern-length carry bytes.
- Updated the scanner to retain the context window plus pattern overlap and to report the context's absolute start offset, available left-context byte count and completeness flag.
- Added a regression test with a deliberately small chunk size and a FID crossing the boundary.
- The CI workflow already runs `tests/test_scan_mgu22_hmi_fid_registry.py`; verify the new push's run before calling this change CI-passing.


### RAMSES .res.ids inspector

- Added `tools/inspect_ramses_res_ids.py` to parse observed sidecar records independently of the bitmap/mesh decoders.
- Output retains printed 128-bit sidecar ID, resource name, source line and the derived TOC hash (reverse each 8-byte half).
- Duplicate IDs and malformed rows are rejected; duplicate names are reported without dropping rows.
- Explicitly does not join these RAMSES identities to PBA fixed64/FID values.
- Added four tests and a dedicated CI step. Await the workflow result before marking CI fully green.


## Resume checkpoint — ID8 assetDB family audit (2026-12-01)

- Verified GitHub Actions run `46682003170`: completed successfully; all listed steps passed, including `Run RAMSES .res.ids sidecar inspector tests` (step 17).
- Continued the system-wide ID8 investigation without requesting new uploads.
- Added the section **“ID8 assetDB family and package-layout audit (2026-12-01)”** to `docs/mgu22-global-hmi-rendering-research.md`.
- The audit separates observed assetDB families: `icons/class_default`, `00_Baukasten/Illustrations/Static`, and the shared `/usr/share/hmi/.../common/id8/widget` path.
- It records the observed icon package convention (`widget.pbw` + bitmap resource container + sidecar where present), while explicitly marking the generic icon internals and cross-family semantics as unverified.
- It preserves the resource namespace boundaries and the limitation that the Climate-validated RAMSES 27.0.140 layout/sidecar transform must be revalidated against generic icon packages.
- No raw generic icon PBW, generic RAMSES payload, or shared menu widget bytes were available; no binary decode or OEM palette recovery is claimed.

### Next no-upload step

Audit the collector and inventory-generation paths for whether they can emit a normalized directory/package manifest (per assetDB directory: files, suffixes, sizes, SHA-256, sidecar pairing candidates). Add a synthetic test corpus that exercises multiple package families and ambiguous sidecar pairing. This improves the next local run without pretending the missing raw packages have been inspected.


### AssetDB inventory tool — verification update

- Added `tools/index_mgu22_assetdb_packages.py`, supporting extracted roots, direct assetDB directories and ZIP archives.
- Added `tests/test_index_mgu22_assetdb_packages.py` and wired it into CI.
- The first regression run correctly caught a source-origin grouping defect. Fixed ZIP handling to preserve `source_0/`, `source_1/` origins rather than grouping solely by the outer ZIP filename; updated the test to assert this behavior.
- Corrected run **46683165049** for commit `a4428821dcb38f0b0e50676bfc607a5dd2acb9f6` completed successfully.
- The latest research changes remain on `research/mgu22-resource-id-joins`; no changes were made to `main`.

### Next continuation

When the original filesystem ZIPs are available in the user's local Downloads folder, run the global archive collector, then run the new package indexer against its output. Use the resulting package manifest to select one generic icon, one unrelated icon and the shared menu PBW for binary decoding. Until then, keep conclusions at the path/package-family level and do not claim decoded global theme, icon-state or transition semantics.
