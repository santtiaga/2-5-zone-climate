# MGU22 global HMI rendering research

**Date:** 2026-12-01  
**Branch:** `research/mgu22-resource-id-joins`  
**Scope:** system-wide ID8/MGU22 window composition, rendering, themes, icons, interaction and animation. Climate assets are only one sample set, not the scope of the investigation.

## Source-archive audit

The uploaded `MGU_climate_upload.zip` was inspected directly. Its `manifest.json` identifies the original source roots as `ivi_fs.zip`, `ext_fs.zip` and `ROOT_rootfs.zip`, but the upload contains only selected Climate-related matches (including `hmicoredummyid8.pba`, `car_climate.xml`, ClimateMaster libraries and the Climate decoded report). It does not contain the raw shared `id8/widget` PBWs, UITheme/Hmicolor ELF payloads, or generic icon package bytes. Inventory paths therefore cannot currently be decoded as binary resources from this upload.

The manifest records a scan of 3,087 ELF files, but the separately preserved `mgu_elf_string_scan.txt` is a Climate-keyword scan: it reports matches in ClimateMaster, IPALucy and Hmi8, not interface contracts for UITheme/Hmicolor. This is a scope limitation of the preserved scan, not evidence that the full system lacks those services.

A system-wide collector already exists at `tools/collect_mgu22_global_hmi.py`. It is deliberately not Climate-filtered: it preserves the complete shared `/usr/share/hmi` tree, complete ID8 assetDB, global theme/color/context/font paths, HMI descriptors and referenced visual dependencies. It also writes source-relative paths, selection reasons, sizes and SHA-256 hashes to a manifest. This is the correct collection path for the next binary-analysis pass; the older Climate-only collector must not be used for global HMI research.

## Scope correction

The earlier MGU22 work was disproportionately centered on Climate because that was the first asset family supplied in a decodable form. That is not a valid proxy for the whole HMI. Future work must treat all applets and shared HMI infrastructure equally and use Climate only as one controlled example.

The goal is to reconstruct common platform rules:
- window/page/surface composition and layering;
- reusable widget/component contracts;
- palette, semantic colors, theme switching and opacity;
- typography, icon families, bitmap/vector resources and resource identity;
- focus, selection, pressed, disabled, loading, warning and error states;
- event routing, rotary/touch/keyboard interaction, transitions and animations;
- relationships between HAXN/PBA/PBW/PBX and RAMSES scene/resource containers.

## Evidence found in the existing filesystem inventory

### 0. Color infrastructure is more layered than the UITheme service alone

A targeted inventory search found additional BMW infotainment components:
- `ROOT_rootfs/usr/lib/libde.bmw.infotainment.systemfunctions.extdiag.hmi.Hmicolor.proxy.someip.so.3.2.3-1.0`
- `ROOT_rootfs/usr/lib/libde.bmw.infotainment.systemfunctions.extdiag.hmi.Hmicolor.stub.someip.so.3.2.3-1.0`
- `ROOT_rootfs/usr/lib/libde.bmw.infotainment.colorregistryupdateservice.stub.someip.so.3.2.3-54.1.1`
- alongside the UITheme proxy/stub pair listed below.

This establishes that the captured software image contains distinct UITheme, Hmicolor and ColorRegistryUpdateService SOME/IP library components. It does **not** yet establish their precise responsibilities or call graph. A working hypothesis is that theme selection/metadata, HMI color access, and color-registry updates are separate but related layers. Treat that as a hypothesis until interface definitions, deployment metadata, symbols or runtime consumers connect them.

The next reverse-engineering pass should compare all three interfaces rather than treating UITheme as the sole palette authority. In particular, search for generated CommonAPI/FIDL/FIDL-like interface metadata, service IDs, method/event names, and consumers in Hmi8/window-management processes. The inventory records stripped ARM64 ELF files and Build IDs, but not their bytes or symbols.


The Library's `mgu_file_inventory.txt` was searched directly; no new filesystem archive was requested.

### 1. HMI context and menu-settings services exist

The inventory contains both proxy and stub libraries for HmiContext2 and HmiMenuSettings:
- HmiContext2 proxy: Build ID `2df911c91d2804a1f3023b0944221683289c9848`
- HmiContext2 stub: Build ID `269eeebb46cff0fd8cc2b3f814d18e0aeb1187ba`
- HmiMenuSettings proxy: Build ID `42248de755ab7d0ec59901bba97f91afd94b41c8`
- HmiMenuSettings stub: Build ID `29291554192c471898469968eb66d4cce65ce1f3`

These are additional candidates for the global interaction/window-state model. Their names suggest HMI context and menu settings, but the inventory alone does not prove which state variables, events or UI transitions they own. They should be analyzed alongside UITheme/Hmicolor, not conflated with rendering resources.

### 1a. Inventory-level service matrix

The inventory can now be used to distinguish the service families and their captured binaries:

| Service family | Proxy present | Stub present | Inventory evidence |
|---|---:|---:|---|
| UITheme | yes | yes | Build IDs `667e146bd2c74805a376e160f1238e132172869c` / `9b3c23eb8599cefd0f353002e7dfad30b770ac2f` |
| Hmicolor | yes | yes | Build IDs `0fb8e3892ea7a5ca29a6c08526948d260d3537e6` / `4b56fa4881a74ddacf22fbb7d720a53cf52b3ee7` |
| ColorRegistryUpdateService | not found in inventory | yes | Stub Build ID `38350f6d6fe919f9ad53827a2c43a19d1392857` |
| HmiContext2 | yes | yes | Build IDs listed above |
| HmiMenuSettings | yes | yes | Build IDs listed above |

All listed libraries are stripped AArch64 ELF objects. Build IDs provide stable binary identities for subsequent extraction and comparison, but do not expose methods or semantics. The inventory search did not find a file named `someip-interfaces.json`; this is only a negative result against the current path inventory, not proof that no service deployment metadata exists under another name or inside an archive.

This matrix changes the working model: global appearance and interaction are likely mediated by several separate service families. It is still premature to assign palette ownership to UITheme, actual color values to Hmicolor, or menu state to HmiMenuSettings without decoding interface contracts and consumers.

### 2. Shared UI theme service exists

The full inventory contains both:
- `ROOT_rootfs/usr/lib/libde.bmw.infotainment.uitheme.proxy.someip.so.3.2.3-1.1.1`
- `ROOT_rootfs/usr/lib/libde.bmw.infotainment.uitheme.stub.someip.so.3.2.3-1.1.1`

This is a strong lead that theme information is exposed through a distinct UITheme SOME/IP service rather than being solely hard-coded in each applet. The inventory proves the libraries exist in the captured filesystem; it does not reveal their methods, fields, palette values or consumers. No theme semantics should be inferred from filenames alone.

The next binary-analysis task is to extract exported/dynamic symbols, strings, relocations and generated CommonAPI deployment metadata from the proxy and stub, then search Hmi8 and other HMI processes for the service's use. If service definitions or interface JSON exist elsewhere in the inventory, join them by exact service/interface identifiers.

### 3. Generic reusable widgets and icon assets exist

The captured inventory includes the following non-climate ID8 asset paths:
- `id8/assetDB/icons/class_default/icon_SelfLevelingSuspension_SUVUp/`
- `id8/assetDB/icons/class_default/icon_SelfLevelingSuspension_SUVDown/`
- `id8/assetDB/icons/class_default/icon_SelfLevelingSuspension_SedanUp/`
- `id8/assetDB/icons/class_default/icon_SelfLevelingSuspension_Sedan/`
- `id8/assetDB/icons/class_default/icon_SelfLevelingSuspension_SedanDown/`
- `id8/assetDB/icons/class_default/icon_SelfTimer/`
- `id8/assetDB/icons/class_default/icon_SelfLevelingSuspension_SUV/`

Each listed icon family has a `widget.pbw` and bitmap resource package; most also have a `.res.ids` sidecar. This is a useful independent sample for recovering generic icon widget structure, bitmap IDs, states, scene bindings and visual variants.

The inventory also includes:
- `id8/assetDB/00_Baukasten/Illustrations/Static/CID_CP_IPA_Superstack_TakeASelfie/widget.pbw`
- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/ImportMenuBarPanelFadeTrigger.pbw`

The latter is especially valuable: its location and name suggest a shared menu-bar/panel fade-trigger component. The filename alone does not establish its exact behavior; decode its PBW graph and any referenced scene/effect resources before assigning semantics.

### 4. Resource packages and namespaces

The prior resource-index work established that RAMSES resource sidecars and main resource TOCs require exact hash joins. In the checked climate packages, the 128-bit IDs in `.res.ids` join to TOC hashes only after reversing the first eight bytes and second eight bytes independently. This is a validated method for those packages and a candidate method for other packages, not an assumption that all resource container versions share identical layouts.

Keep these identifier spaces separate:
- PBW/PBA/PBX node and parameter references;
- RAMSES `.res.ids` hashes and TOC entries;
- HMI focus/input IDs;
- SOME/IP service and deployment IDs;
- RHMI/OAP IDs.

A semantic icon name, bitmap hash, PBA reference and focus ID are not interchangeable.

### 5. Typography inventory caveat

A wider inventory search found the system library `libfontconfig.so.1.12.0` (Build ID `47fa2eb207d213864048b846bf48fb41d997b3e5`), confirming that fontconfig is part of the captured userspace. The same path inventory search did not find loose TTF/OTF/WOFF/WOFF2 files. It did find four `font1.zip` archives under map/guidance style databases:
- `MGU22_mapStyleDB_ID81_RR_ECE_204dpi/bitmap/font/font1.zip`
- `MGU22_guidStyleDB_ID81_BMW_BMW-M_ECE_204dpi/bitmap/font/font1.zip`
- `MGU22_mapStyleDB_ID81_BMW_ECE_204dpi/bitmap/font/font1.zip`
- `MGU22_mapStyleDB_ID81_BMW-M_ECE_204dpi/bitmap/font/font1.zip`

These are navigation/map rendering resources and must not automatically be treated as the global HMI application font. The current inventory records the ZIP containers but not their member names or font metadata.

The absence of loose font files in the inventory is not proof that the system has no application fonts: fonts may be packaged in archives, Qt resources, system image layers not represented in this path list, or delivered by another process. The next step is to inspect the four ZIP contents and search fontconfig configuration/cache paths, Qt resource bundles and text-rendering configuration. No OEM HMI typeface or font-weight scale is confirmed yet.

## Existing decoder capability and limits

The repository already has:
- a PBW logic graph inspector that preserves raw node bytes and nested inline nodes;
- a PBA instance/parameter inspector;
- PBW curve extractors;
- RAMSES 27 bitmap and compact-mesh decoders;
- a resource hash verifier;
- climate-only scene/PBX investigations.

The current logic-node map (types 4, 5, 8, 9, 12, 15, 18, 19) is inferred from repeated climate-widget signatures. It is not an official BMW protobuf schema and must not be generalized to all widgets until cross-checked against unrelated components such as the menu fade trigger and chassis icons.

The existing `mgu22_scenegraph_verified.txt` is a climate-scene extraction, not a global MGU22 scene graph. Its node/mesh observations cannot be used to claim that all windows share the same composition or rendering strategy.

## Important correction: app design tokens are not OEM palette evidence

`docs/mgu22-ui-design-system.md` describes the custom 2–5 Zone Climate app's own design language. Its hex values, accent choices, panel gradients, spacing and typography rules are authored application decisions inspired by BMW's visual language. They are **not** decoded OEM MGU22 theme tokens.

Likewise, the current README description of the app shell is not evidence of BMW's original palette. Do not copy any of those values into an OEM palette table unless an actual OEM resource, shader uniform, theme service response, or screenshot measurement independently supports them.

## System-wide research plan (no new uploads)

A new general-purpose collector has been added at `tools/collect_mgu22_global_hmi.py`. Unlike the earlier climate-focused collector, it selects the complete `/usr/share/hmi` tree and ID8 `assetDB`, searches the filesystem for theme/color/font/context services and font files, and resolves visual-resource references from PBW/PBA/PBX descriptors. It writes a manifest with SHA-256 hashes and selection reasons. It is intended to run against the user's already-extracted filesystem; it has not been run here because the raw filesystem bytes are not present in the current Library materials.

### P0 — identify global HMI services and state ownership
1. Compare UITheme, Hmicolor, ColorRegistryUpdateService, HmiContext2 and HmiMenuSettings proxy/stub pairs and determine which interface definitions or deployment artifacts are present.
2. Recover service IDs, methods, events, fields and consumers from the binaries and process metadata.
3. Build a separation-of-responsibility graph: visual theme/color values versus current HMI context versus menu state. Do not infer this division from names alone.

### P0 — identify global theme ownership
1. Locate and analyze the UITheme, Hmicolor and ColorRegistryUpdateService binaries; the inventory proves the components exist, but the raw ELF bytes are not currently available in the indexed Library material.
2. Recover interface/method/attribute names, data types, enum domains and service IDs from symbols, relocations and generated deployment objects.
3. Search Hmi8, window manager, menu manager and other HMI processes for references to these interfaces.
4. Identify whether theme values are semantic tokens (background/text/accent/status), per-component styles, or a theme-selection state. Record only what the binary/interface proves.

### P0 — decode a generic shared component
1. Decode `ImportMenuBarPanelFadeTrigger.pbw`.
2. Recover input parameters, logic node graph, animation curves and output/scene references.
3. Determine whether it responds to focus, visibility, menu expansion, panel state, or an explicit animation trigger. Require graph evidence for each conclusion.
4. Compare its node signatures with the climate PBW parser's current node map to validate or revise generic node semantics.

### P1 — build an icon atlas catalogue
1. Decode the seven `class_default` chassis/self-leveling icon widget packages and their bitmap sidecars.
2. Join each `.res.ids` entry to the resource TOC using a verified container-specific hash transform.
3. Extract PNG/RAW payloads, dimensions, alpha channel, color space and any variants.
4. Record icon semantic name, state, light/dark variant, scene/effect, dimensions and exact resource hash.
5. Search other applet and shared asset roots for additional icon families before claiming the catalogue is complete.

### P1 — reconstruct common window and interaction states
For each unrelated applet/component sample, normalize:
- layout container and child hierarchy;
- transforms, coordinate units, clipping and z-order;
- material/effect/shader and bitmap references;
- input parameters and defaults;
- state/visibility conditions;
- focus and pressed-state handling;
- animation curve, trigger and duration/domain;
- transitions to/from other pages or overlays.

Separate static layout, data-driven state, input event, focus routing and animation. A visual change does not by itself prove a navigation event.

### P2 — palette and typography
1. Search decoded shaders and effect metadata for literal colors, uniform names, opacity, gradient stops and blend modes.
2. Search UITheme interface and runtime consumers for theme tokens and dynamic updates.
3. Search the complete existing inventory for font files and font registration/configuration; inspect map-style fonts separately.
4. Build a palette only from OEM-derived evidence, recording source path, resource hash, color space, alpha and confidence.
5. Compare day/night and selected/idle/disabled states only where paired resources or runtime evidence exist.

## Output format for future findings

Use a global component matrix with columns:

`family | component | source path | PBA/PBW/PBX contract | scene/effect | bitmap/icon IDs | theme/color inputs | state graph | focus/input behavior | animation | evidence | confidence`

Confidence labels:
- **Confirmed:** exact source bytes, symbol/field, hash join or explicit graph edge.
- **Strong lead:** consistent cross-file evidence, but missing one direct link.
- **Hypothesis:** plausible interpretation only.
- **Unknown:** not resolved.

Do not use the words “global palette”, “common widget behavior” or “standard transition” until at least two unrelated applet/component families support the same rule, or a shared platform service explicitly defines it.


## Parser and collection-tool audit (2026-12-01)

### Archive collector correction

Review of `tools/collect_mgu22_global_hmi_from_archives.py` found that its original `--max-global-mb` filter could discard a large global service binary merely because it exceeded 128 MiB. That is an unsafe default for ELF/interface research. The size-based exclusion has been removed: a path selected as a global theme/color/context/font candidate is now retained regardless of file size. The complete shared HMI and ID8 assetDB trees remain uncapped as before.

A new standard-library test suite, `tests/test_collect_mgu22_global_hmi_from_archives.py`, covers:
- nested filesystem prefixes in archive member paths;
- case-insensitive ID8/AssetDB matching;
- global UITheme service binary path selection;
- opkg and SOME/IP deployment metadata selection;
- archive collection and SHA-256 manifest consistency;
- duplicate member paths across source archives (kept separately under `source_0/`, `source_1/`);
- invalid ZIP rejection.

The GitHub Actions test workflow now invokes this suite on pushes to the research branch. The workflow is configured to run Python 3.12 and the existing Python regression suites. The new suite has been added to CI; its execution result must be checked from the Actions run rather than assumed from the commit.

### Existing decoder coverage and limits

**PBW logic graph — `tools/inspect_mgu_pbw_logic_graph.py`.** This is a structural protobuf-wire reader, not a complete BMW schema implementation. It reads top-level field-1 containers and field-5 named nodes, extracts node type IDs, port type IDs, source references, inline nodes, scalar/string candidates and raw hex. It is suitable as the first pass for `ImportMenuBarPanelFadeTrigger.pbw`, but node IDs and input-port meanings must be validated against independent widget families. Unknowns are preserved rather than assigned guessed semantics. There is no dedicated test file for this logic-graph parser yet.

**PBA instances — `tools/inspect_mgu_pba_instances.py`.** This parses the observed PBA subset: root inputs, component instances, child widget names, parameter maps, authored overrides and FID candidates. FIDs are only decoded from observed fixed64 wrapper fields 68/69. Existing `tests/test_mgu_pba_parser.py` tests protobuf wire reading, nested strings and observed FID wrappers. It is not a full private PBA schema and should not be used to infer unobserved field semantics.

**PBW curves — `tools/extract_mgu_pbw_curves.py`.** This extracts curve names, inputs, points, tangent type IDs and raw handles. It explicitly does not assign interpolation semantics to tangent type IDs 1/2. Existing curve decoder tests cover the previously analyzed sample set; this does not prove the same curve semantics for every MGU22 release.

**RAMSES bitmap resources — `tools/decode_ramses_27_bitmaps.py`.** The decoder targets a specific RAMSES 27.0.140 layout, keeps main-TOC index separate from payload-order data index, and resolves semantic names through the `.res.ids` sidecar. It requires the sidecar to cover every main TOC entry and rejects missing or duplicate TOC mappings. This is stronger than treating sidecar line order as resource order. The format/version guard must remain in place when using other RAMSES builds.

**RAMSES compact meshes/effects — `tools/decode_ramses_27_compact_meshes.py`.** This decodes the observed compact-mesh layout, array descriptors and optional shader effects. The sidecar-to-TOC transform reverses each 8-byte half independently, consistent with the previously validated packages. The current `read_ids()` helper does not reject duplicate semantic IDs before dictionary assignment, and `read_toc()` does not explicitly reject duplicate TOC hashes. Add duplicate/collision checks before treating it as a general-purpose resource joiner. Keep the current resource-type and metadata self-checks; they are important safeguards.

### Practical decoding order once the collected assets exist

1. Run the PBW logic-graph inspector on the shared menu fade-trigger widget and one unrelated `class_default` icon widget. Compare node and port signatures without assuming equal numeric IDs imply equal semantics.
2. Run the PBA inspector only on actual parent PBA files when the widget instance contract is needed; do not infer parent bindings from a standalone PBW.
3. For each icon package, pair the correct `.res` file with its own `.res.ids` sidecar and use the RAMSES 27 bitmap decoder only after its version check passes.
4. For widgets with mesh/effect packages, use the compact mesh decoder and explicitly check duplicate TOC/sidecar identities before relying on semantic joins.
5. Keep PBW node references, PBA parameter names, HMI FIDs, RAMSES hashes and SOME/IP IDs in separate columns/namespaces. A join is valid only when a direct source edge or a verified binary mapping establishes it.


### Additional parser regression coverage

The audit identified a gap in generic PBW graph parser coverage and a silent-collision risk in the bitmap decoder:
- Added synthetic tests for `inspect_mgu_pbw_logic_graph.py`: named node decoding, node/port IDs, named source references, inline nodes, raw-byte preservation and malformed/truncated protobuf rejection. These tests deliberately validate structure only; they do not assign universal meanings to numeric node IDs.
- Added a duplicate main-TOC hash guard to `decode_ramses_27_bitmaps.py`. Previously, repeated TOC hashes could overwrite earlier dictionary entries before sidecar completeness checks.
- Added tests for bitmap sidecar byte-order joining, complete main-TOC coverage and duplicate TOC rejection.
- Added both test suites to GitHub Actions. The run for workflow commit `9991252e1dda1397e078ceed1f7972c0385a31db` reports the PBW logic graph, compact-mesh identity and bitmap identity test steps all completed successfully. Full run: https://github.com/santtiaga/2-5-zone-climate/actions/runs/46673459372


## PBA structural comparison tool

A first reusable composition-diff tool is now available at `tools/diff_mgu_pba.py`. It reuses the existing structural PBA parser and compares two decoded PBA files by:
- top-level component instance names (including repeated-name occurrence indices);
- child widget names and repeated child instances;
- child-to-instance parameter mappings;
- authored parameter overrides, including decoded resource FID candidates;
- root input records.

The report separates added/removed component instances, added/removed child widgets, and changes to mappings/overrides. Repeated records are compared as multisets, so duplicate mappings or overrides are not silently collapsed. It deliberately does not treat matching names as proof of visual/runtime equivalence and does not infer semantics for unparsed protobuf fields.

Usage:
```bash
python tools/diff_mgu_pba.py baseline.pba candidate.pba
python tools/diff_mgu_pba.py baseline.pba candidate.pba --json out/pba-diff.json
```

Nine standard-library regression tests cover identical inputs, component addition, child addition, mapping/override changes, duplicate child names, root-input changes, an end-to-end synthetic binary PBA → parser → diff path, and serialized component/child ordering changes. The binary fixture exercises the observed protobuf field layout for component instances, child widgets, parameter mappings and authored overrides. The test is included in `.github/workflows/tests.yml`.

This creates a repeatable comparison path, but it does not create a second sample: only the already-available `LT_State_SelectionBar` PBA is currently decoded in the upload. A second unrelated PBA is still required to establish common composition conventions across applets.


### Binary-fixture integration test (2026-12-01)

Extended `tests/test_mgu_pba_diff.py` with a synthetic protobuf-wire PBA fixture. The test writes two small binary PBA files, parses them through the production `parse_pba()` implementation, and feeds the parser outputs into `diff_pba()`. It changes both a child parameter mapping and an authored text override, then asserts that the diff reports the corresponding additions and removals.

This closes a gap in the earlier tests: those exercised the diff function using hand-built dictionaries, while the new case verifies the actual parser-to-diff interface. The fixture encodes only the already-observed subset of the PBA wire layout; it is not a claim that the private BMW schema is fully decoded. The binary integration test passed in Actions run 46677613282, and the ordering regression tests passed in Actions run 46677822192.


### Serialized composition-order reporting (2026-12-01)

The PBA diff now also reports changes in the serialized order of top-level component instances and child widget instances. These are exposed separately from additions/removals and parameter changes, with before/after identity sequences and summary counts. Two regression cases cover component reordering and child-widget reordering.

This is deliberately an observation about decoded PBA structure only. It does not claim that serialized order equals draw order, z-order, layout stacking or runtime execution order. Those semantics still require corroboration from the renderer/runtime or additional independent samples.


## Cross-artifact inventory builder (2026-12-01)

Added `tools/build_mgu22_cross_artifact_inventory.py`, which consumes JSON exports from the existing PBA parser, PBW logic-graph inspector and RAMSES bitmap decoder. It emits one machine-readable inventory containing:
- PBA child widget instances, component context and parameter mappings;
- PBA fixed64 resource-reference observations, retaining full uint64, high32/low32 candidates and nested field-path provenance;
- PBW named logic nodes, node/port type IDs and named source references;
- RAMSES bitmap names, sidecar IDs, TOC/data hashes, TOC indices and payload-order indices;
- candidate PBA-child → PBW-file edges only when the child widget name matches the PBW source filename stem after case/punctuation normalization;
- unmatched and ambiguous widget-name candidates.

The builder intentionally does **not** join PBA fixed64 reference observations to RAMSES bitmap identities: the semantic interpretation of PBA wrapper fields 68/69 is not fully established, while RAMSES bitmap sidecar/TOC/data identities are 128-bit values, and no verified mapping is currently available. PBW numeric node/port IDs also remain in their own namespace. Exact-name PBA→PBW matches are labelled candidate-only, not confirmed runtime dependencies.

Usage:
```bash
python tools/build_mgu22_cross_artifact_inventory.py \
  --pba-json decoded/screen.pba.json \
  --pbw-json decoded/LT_Button.pbw.json \
  --ramses-manifest decoded/icons/manifest.json \
  --out reports/mgu22-cross-artifact-inventory.json
```

Seven standard-library tests cover exact and normalized name matching, no substring matching, ambiguous duplicate PBW stems, namespace separation for FIDs and RAMSES identities, PBW named references, and empty input. The test is included in GitHub Actions.


## Fixed64 PBA reference investigation (2026-12-01)

The observed wrapper fields 68/69 are now treated as fixed64 reference observations, not assumed 32-bit FIDs. `tools/inspect_mgu_pba_instances.py` preserves the full uint64, high32, low32 candidate, raw bytes and nested field path. The parser test uses a non-zero high32 value to ensure no upper bits are silently discarded.

Added `tools/scan_mgu22_fixed64_reference_occurrences.py` to search existing extracted roots and ZIP archives for:
- the complete uint64 in little- and big-endian byte order;
- low32 and high32 projections in both byte orders;
- common ASCII hex spellings of the low32 candidate.

Example:
```bash
python tools/scan_mgu22_fixed64_reference_occurrences.py \
  --value 0x000000005000090E \
  --archive /path/ivi_fs.zip \
  --archive /path/ext_fs.zip \
  --archive /path/ROOT_rootfs.zip \
  --out reports/fid-5000090e-occurrences.json
```

The scanner reports file/member and byte offsets. These are occurrence candidates only: 32-bit values can collide, and even a full 64-bit match needs enclosing-structure analysis to establish whether it is a definition, reference, unrelated scalar or coincidental byte sequence. The current uploaded archive subset does not contain the full raw shared widget and generic icon corpus, so no real corpus-wide resolution result is claimed yet.

Tests cover full/split pattern generation, chunk-boundary scanning and de-duplication, ZIP member offsets and textual sidecar hits. The suite is part of GitHub Actions.


## Global PBA/HMI FID registry hunt (2026-12-01)

The existing climate PBA audit documents five authored resource IDs and their parameter contexts:
- 0x20033340 in a Text parameter;
- 0x5000090E, 0x50000A00, 0x50000A01 in icon parameters;
- 0x50000137 reused as IconRight, IconVentilation and a SelectionBar button Icon.

The exact reuse of 0x50000137 is confirmed at the PBA source level. Its artwork and global registry record remain unresolved. The earlier byte-level search covered 413 entries from the Climate-filtered payload and found these IDs only in the PBA files (with 0x50000137 repeated in the main and SelectionBar PBAs); it did not cover the complete MGU22 filesystem or generic system registries.

Added tools/scan_mgu22_hmi_fid_registry.py for the wider search. It scans:
- extracted filesystem roots recursively;
- ZIP archive members;
- TAR and TAR.GZ archive members;
- each known ID as little-endian and big-endian uint32, hexadecimal text (with and without 0x), and decimal text.

Every hit records the FID, source path/archive member, byte offset, match representation and a short surrounding byte/text context. The scanner deliberately does not classify a hit as a registry definition: it may be a PBA reference, log, unrelated scalar, lookup key or a genuine mapping record.

Example for the three source filesystem archives:
```bash
python tools/scan_mgu22_hmi_fid_registry.py \
  --archive /path/ivi_fs.zip \
  --archive /path/ext_fs.zip \
  --archive /path/ROOT_rootfs.zip \
  --out reports/mgu22-hmi-fid-registry-hunt.json
```

To scan an already extracted filesystem instead:
```bash
python tools/scan_mgu22_hmi_fid_registry.py \
  --root /path/to/mgu22_filesystem \
  --out reports/mgu22-hmi-fid-registry-hunt.json
```

The scanner defaults to the five IDs above; additional --fid 0x... arguments can be supplied to narrow or extend the set. Results should be triaged by source path and enclosing structure. Priority candidates are text/localization catalogues, HMI resource manifests, applet/widget asset registries, shared HMI runtime metadata and Hmi8/resource-loader binaries. A hit in a PBA or an opaque binary without a decoded record is not a successful resolution.

The tracked research repository still contains no general FID registry or TextDB catalogue. That is a repository-content limitation, not evidence that the original filesystem lacks one. Native Hmi8/PBA/HAXN and SWFK content must remain distinct from OAP/RHMI registries.


## FID registry scanner context hardening (2026-12-01)

A review of `tools/scan_mgu22_hmi_fid_registry.py` found that byte matches crossing a read-chunk boundary were detected, but the left context could be truncated: the scanner retained only enough carry bytes to recognize the longest ID pattern, not enough to preserve the requested context window. This made boundary-hit context less useful for identifying enclosing records.

The scanner now retains `context_size + max_pattern_length - 1` bytes between reads and reports `context_start_offset`, `context_left_bytes` and `context_left_complete` for each hit. These fields make the left-hand context window auditable and allow consumers to distinguish a complete requested left context from a file-start-truncated one. This remains byte-occurrence evidence, not semantic registry classification.

A regression test places a known FID across a deliberately small chunk boundary and verifies that the complete preceding context and its absolute start offset are retained. The change is covered by the global HMI FID registry scanner CI step.


## RAMSES .res.ids sidecar format inspector (2026-12-01)

Added `tools/inspect_ramses_res_ids.py` as a format-audit utility independent of a particular RAMSES payload decoder. It parses the currently observed line grammar (`0x` plus 32 hexadecimal digits, whitespace, resource name) and preserves every record with its source line, printed 128-bit sidecar ID, resource name and derived main-TOC hash. The derived hash uses the already observed transform: reverse each 8-byte half independently.

The inspector rejects malformed records and duplicate sidecar IDs, and reports duplicate resource names without collapsing entries. It explicitly keeps the sidecar ID and derived RAMSES TOC hash in the RAMSES namespace; it does not interpret either as a PBA fixed64/FID or infer a PBA-to-bitmap mapping.

Usage:
```bash
python tools/inspect_ramses_res_ids.py path/to/resource.res.ids
python tools/inspect_ramses_res_ids.py path/to/resource.res.ids --out reports/resource-ids.json
```

Four standard-library tests cover the byte-order transform, namespace separation, duplicate IDs, duplicate names and malformed records. The test is included in GitHub Actions. This establishes and documents the observed sidecar syntax and transform; a real generic ID8 assetDB corpus is still needed to determine whether other resource families use the same sidecar grammar or additional registries.


## ID8 assetDB family and package-layout audit (2026-12-01)

This pass classifies only paths and package structures that are actually present in the retained inventory or decoded samples. It does not claim that the current inventory is a complete listing of every assetDB family.

### Observed directory families

| Family | Observed path pattern / sample | Observed companion files | What can be concluded |
|---|---|---|---|
| Generic icon widgets | `id8/assetDB/icons/class_default/icon_<semantic-name>/` | `widget.pbw`, bitmap `.res` package, and in most observed cases a matching `.res.ids` sidecar | Icon is packaged as a widget plus external bitmap resources; semantic variants are represented by separate package directories. |
| Chassis/self-levelling icon variants | `icons/class_default/icon_SelfLevelingSuspension_{SUVUp,SUVDown,SedanUp,Sedan,SedanDown,SUV}/` | Same icon-widget pattern above | SUV/Sedan and Up/Down are explicit package-name variants. Whether these are separate runtime states, vehicle-class alternatives or distinct illustrations remains unresolved. |
| Timer icon | `icons/class_default/icon_SelfTimer/` | `widget.pbw` and bitmap resource package; sidecar presence varies in the retained path list | Independent non-climate icon sample suitable for checking whether icon PBW structure is shared across unrelated semantics. |
| Illustration / Baukasten | `id8/assetDB/00_Baukasten/Illustrations/Static/CID_CP_IPA_Superstack_TakeASelfie/widget.pbw` | Companion package files not established from the currently retained path excerpt | A distinct assetDB branch from `icons/class_default`; do not assume the same package layout or renderer path. |
| Shared platform widget | `/usr/share/hmi/data/ro/common/id8/widget/ImportMenuBarPanelFadeTrigger.pbw` | No companion package set confirmed in the current accessible subset | Shared-widget candidate outside the assetDB icon tree. Its name is not proof of fade behavior. |

### Package and sidecar rules established by decoded samples

1. **PBW is a widget description/logic artifact, not the bitmap payload itself.** The current PBW inspector extracts named logic nodes, node/port type IDs, references, inline nodes and literal candidates while preserving raw bytes. It is intentionally structural; numeric node IDs are not globally assigned meanings.
2. **Bitmap payloads are separate RAMSES `.res` containers.** The decoded Climate samples use RAMSES 27.0.140, resource type 57, a 24-byte main-TOC record, 72-byte bitmap metadata record and 49-byte payload header. Those exact layout assumptions are version- and resource-family-specific until independently verified against the generic icon packages.
3. **A `.res.ids` file belongs to its corresponding resource container.** For the decoded samples, each 128-bit sidecar ID is converted to the main-TOC hash by reversing the first and second 8-byte halves independently. This produced complete one-to-one joins for the checked Climate bitmap/effect sidecars. It is a validated join for those packages, not yet a blanket guarantee for every assetDB package.
4. **Sidecar names are semantic labels, not ordering instructions.** The decoder joins by transformed hash, keeps main-TOC `toc_index` separate from payload-order `data_index`, and rejects missing/duplicate identities. Never zip sidecar lines to payload records by line number.
5. **Effects/meshes are distinct resource families.** The compact-resource decoder recognizes shader/effect descriptors and mesh attribute arrays in its observed format. Do not treat an icon bitmap `.res` as interchangeable with compact mesh/effect containers merely because both use RAMSES headers or `.res.ids` files.
6. **Names and IDs stay in separate namespaces.** PBW node/port IDs, PBA fixed64 references, HMI focus IDs, RAMSES sidecar/TOC/data hashes and SOME/IP deployment identifiers are not cross-joined without a direct structural mapping.

### What the current path evidence does not establish

- Whether all `class_default` icon packages contain exactly the same filenames and resource types.
- Whether `widget.pbw` references the bitmap resources directly, through a PBX/scene descriptor, or through an intermediate registry for every icon family.
- Whether SUV/Sedan and Up/Down variants are selected by coding, vehicle context, animation state or separate application references.
- Whether the `00_Baukasten/Illustrations/Static` branch uses the same PBW/RAMSES packaging as icons.
- Whether all assetDB families use the Climate-validated RAMSES 27.0.140 sidecar transform.
- Whether the shared menu fade-trigger PBW uses the same node/port semantics as the Climate widgets.

### Recommended decode order when local archive bytes are available

1. Decode one `class_default` icon package end-to-end: PBW graph, every sibling `.res` plus its own `.res.ids`, and any referenced scene/effect/mesh package.
2. Repeat with a semantically unrelated icon (`SelfTimer`) to test which PBW fields and resource packaging conventions are actually common.
3. Decode `ImportMenuBarPanelFadeTrigger.pbw` independently; compare raw node/port signatures, named references and literal types, not just numeric IDs.
4. Inspect the Baukasten illustration package as a separate family rather than assuming it is another icon.
5. Only after two or more unrelated families agree, promote a package-layout or node-semantics rule from sample-specific to shared-platform evidence.

### Current confidence

- **Confirmed:** assetDB contains at least the `icons/class_default` and `00_Baukasten/Illustrations/Static` branches listed above; the named chassis/self-timer icon package paths exist in the retained inventory.
- **Confirmed for decoded Climate packages only:** PBW structural extraction; RAMSES bitmap/effect sidecar-to-TOC identity transformation; TOC/data index distinction.
- **Strong lead:** icon package convention of PBW + bitmap resource container + optional/present `.res.ids` sidecar.
- **Unknown:** generic icon binary internals, cross-family PBW node semantics, theme bindings, state selection and full assetDB taxonomy.

The exact next input needed for binary decoding is already identified by the archive collector: the original filesystem ZIP archives are not present in the current accessible upload, so no additional Climate-only extraction will help.


### Normalized package inventory utility

Added `tools/index_mgu22_assetdb_packages.py` to make the next full-filesystem run reproducible. It accepts either:
- an extracted `id8/assetDB` directory;
- a filesystem root containing `id8/assetDB`;
- a ZIP archive, including the output of the global archive collector.

Example:
```bash
python tools/index_mgu22_assetdb_packages.py /path/to/ROOT_rootfs --out reports/assetdb-packages.json
python tools/index_mgu22_assetdb_packages.py mgu22_global_hmi.zip --out reports/assetdb-packages.json
```

The report groups files by source origin and package directory, records path-based family labels, file suffixes, sizes and SHA-256 hashes, and emits conservative `.res.ids` → `.res` same-directory exact-basename candidates. A candidate is explicitly not proof that the files share a compatible RAMSES version or that semantic IDs resolve. Duplicate archive origins remain separate; ambiguous and unmatched sidecars are reported rather than silently paired.

Synthetic tests cover extracted-directory input, ZIP input, `id8/assetDB` path matching, separate source origins, illustration/icon family separation, exact sidecar candidates, and ambiguous/unmatched cases. The suite is wired into the research-branch CI; check the run for workflow commit `d8983cc23cf007d04732303a5aa5ea084ea450d3` before treating it as passed.
