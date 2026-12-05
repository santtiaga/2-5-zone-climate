# MGU22 Filesystem

Workspace for the broader BMW MGU22 / ID8 filesystem research.

## Upload status

The extracted MGU22 filesystem is now present in this repository under `extracted/`.

- **Files:** 42,621
- **Approximate extracted size:** 4.8 GB
- **Directory structure:** 8 top-level directories
- **Git transport:** Git LFS (large extracted files are represented in Git history by LFS pointers)

The original upload was completed on `research/mgu22-resource-id-joins` (initial upload commit `bbc692f9`). The complete filesystem tree is now retained on the canonical branch `research/mgu22-research-consolidation`; the branch consolidation merge commit is `c8c1c362ef1dd20f385693cc8274c0cb643be0eb`.

> GitHub's `GH010` message was a warning about selective validation when more than 20,000 LFS objects are uploaded; it did not prevent the push from completing. The repository contains LFS pointers, so a normal Git checkout requires Git LFS to retrieve the corresponding file contents.

## Repository layout

- `archives/` — original filesystem ZIP archives, if/when added (keep unchanged; large binaries should use Git LFS or an external object store).
- `extracted/` — extracted filesystem trees, kept separate by source archive.
- `manifests/` — file inventories, SHA-256 manifests, package indexes, and extraction metadata.
- `research/` — derived analysis, resource maps, and investigation notes.

## Handling rules

- Preserve original archives unchanged.
- Do not merge filesystem roots from different archives; retain source provenance.
- Record file path, source archive, size, and SHA-256 in inventories.
- Keep credentials, private keys, certificates, and other secrets out of this repository.
- Check redistribution rights before committing proprietary BMW binaries.

## Verification notes

The successful push and presence of LFS pointer files in the remote branch were confirmed after upload. The figures above describe the prepared and uploaded extracted filesystem; they are not a claim that every LFS object has been independently downloaded and re-hashed from GitHub after the push.

## HMI climate research cross-reference

The uploaded `ivi_fs` tree also contains the native HMI climate applet resources:
- `rootfs/usr/lib/hmi/applet/car_climate.xml`
- `rootfs/usr/lib/hmi/applet/plugins.txt`
- `rootfs/usr/bin/Hmi8`
- `rootfs/usr/share/hmi/data/ro/applet/car_climate/` — production climate PBA resources
- `rootfs/usr/share/hmi/data/ro/common/id8/widget/` — shared climate widget PBWs

The applet directory contains 99 XML descriptors. `car_climate.xml`, `plugins.txt` and `Hmi8` are Git LFS objects; their object hashes and exact sizes are documented in [the HMI applet loader inventory](../research/archive/legacy-docs/oem-hmi-applet-loader-inventory-2026-12-01.md). The GitHub file API returns LFS pointers for these objects, not their payload bytes.

Related provider and resource analysis:
- [Hmi8 ClimateProvider and filesystem cross-check](../research/archive/legacy-docs/oem-climate-hmi8-provider-filesystem-crosscheck-2026-12-01.md)
- [Hmi8 applet resource list and provider entry points](../research/archive/legacy-docs/oem-climate-applet-hmi8-resource-list-and-provider.md)
- [ClimateMaster proxy ELF deployment analysis](../research/archive/legacy-docs/oem-climatemaster-elf-deployment-analysis.md)

These path records establish that the resources and LFS objects are represented in the repository. They do not prove that every LFS payload has been independently downloaded and re-hashed after the push.

- [Application visual-system source reconciliation](research/id8-application-visual-system-source-reconciliation-2026-12-03.md)
- [StageBackground runtime-interface follow-up](research/id8-stagebackground-runtime-interface-followup-2026-12-03.md) — hydrated-source verification of StageType selectors, shader uniforms, stage modes and remaining runtime-provider joins. — reconciles StageBackground, PanelBackground and ColorBackground as separate systems; consolidates running-app chrome, icon classes/FID boundaries, control primitives and next source joins.

## ID8 application-interface research (2026-12-02)

The current research target is the reusable interface system inside ID8 applications, not Start Menu/launcher tiles. New corpus findings are recorded here:
- [Global ID8 application widget corpus census](research/id8-application-widget-corpus-census-2026-12-02.md) — 1,872 PBW entries and distribution across icon assets, common widgets, widget assets, and high assets.
- [PBW wire-format and component vocabulary](research/id8-pbw-wire-format-and-component-vocabulary-2026-12-02.md) — protobuf-wire observations, component identifiers, and recurring state/binding parameters.
- [Application widget examples](research/id8-application-widget-examples-2026-12-02.md) — decoded identifiers and behavior clues from search buttons, overlays, sliders, seat tables, preview tables, lists, and title bars.

These notes distinguish confirmed string-level observations from interpretations that still require schema/runtime validation.

- [ID8 asset and component candidate inventory](research/id8-asset-and-component-candidate-inventory-2026-12-02.md) — cumulative register for useful OEM icons, graphics, reusable UI components, states, resource joins, and contact sheets; update it during every research pass.
- [Fan/sidebar asset classification](research/id8-fan-sidebar-asset-classification-2026-12-02.md) — distinguishes standard outline/filled/small fan glyphs from 114×114 menu-large artwork, and records the remaining `0x50000137` global FID join gap.
- [Embedded-app architecture map](research/id8-embedded-app-architecture-map-2026-12-02.md) — first filesystem-wide map of target embedded applets, shared navigation/control widgets, typography/font resources, animation imports, color registries, and graphics/material candidates. Includes LFS payload-access limitations and evidence labels.
- [Shared control primitives and OEM assets](research/id8-shared-control-primitives-and-assets-2026-12-02.md) — decoded DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, TouchFeedback, Textflat and Titlebar PBWs, plus bitmap manifests and Selectionbar animation parameters.
- [Navigation and proxy architecture](research/id8-navigation-and-proxy-architecture-2026-12-02.md) — decoded TitlebarSharedProxy/slot, Statusbar state/proxy, Selectionbar list/background/back-area/cursor architecture, and Toolbelt drawer subsystem.
- [Climate applet screen composition](research/id8-climate-applet-screen-composition-2026-12-02.md) — decoded PBA component references for the main climate player and second-/third-row settings screens, including ListTable, checkbox, value-list, slider and manual-control families.

- [Embedded apps: vehicle settings, My Modes and lighting](research/id8-embedded-apps-settings-mymodes-lighting-2026-12-02.md) — surveyed 70 applet PBAs and mapped shared settings, tile, mode-artwork and spatial-light screen patterns.
- [Tile, ambient-light and spatial widgets](research/id8-tile-ambientlight-spatial-widgets-2026-12-02.md) — decoded eight common PBW definitions, including 3D tiles, My Modes tiles, color cards, ambient/Flexlight previews, spotlight controls and tile sliders.
- [Lighting icon resource joins](research/id8-lighting-icon-resource-joins-2026-12-02.md) — exact RES/IDS IDs for AmbientLight, InteriorLighting and FlexLight icon variants; records missing ColorCard/preview delivery coverage without overclaiming.

- [Ambient-colour, tile and spatial-control contracts](research/id8-ambient-color-tile-and-spatial-control-contracts-2026-12-02.md) — detailed palette/channel bindings, missing delivery coverage, 3-slot tile and compound slider contracts, and row/seat/tier spotlight coordinate families.

- [Text classes, color registries and ColorBackground asset](research/id8-text-color-classes-and-colorbackground-asset-2026-12-02.md) — maps shared text-class parameter indirection, semantic system color tokens, exact ambient palette key families, and the recovered three-color ColorBackground shader/material delivery.
- [ColorBackground shader reconstruction and token audit](research/id8-colorbackground-shader-and-token-audit-2026-12-02.md) — decoded the embedded GLSL, two-UV scalable quad, three-color blend intervals, mask/alpha behavior, and archive-wide coverage for shared layout/font tokens.

- [Fan icon default/filled resource pair](research/id8-fan-icon-resource-join-2026-12-02.md) — decoded 84×84 outline/filled/small fan variants, exact RES/IDS IDs and LFS hashes, common Icon/IconClass contracts, and the applet-consumer scan.
- [ID8 menu-large icon family](research/id8-menu-large-icon-family-2026-12-02.md) — separate 92-package `class_menu_large` collection, dedicated Fan/Navigation/Settings/DriveSettings/seat/media icons, and guidance not to confuse menu-large assets with compact sidebar icons.
- [ID8 climate applet and shared navigation trace](research/id8-climate-applet-navigation-resource-trace-2026-12-02.md) — exact PBA targets for climate sidebar/main player and shared HMI function-bar/menu, with LFS hashes and the structural parser path for the next resource-ID join.
- [Climate PBA audit execution status](research/id8-climate-pba-audit-execution-status-2026-12-02.md) — records the missing workflow run, hardens per-PBA parser error handling, and defines the evidence gate for the compact-sidebar resource join.
- [Climate PBA resource-FID audit](research/id8-climate-pba-resource-fid-audit-2026-12-02.md) — successful parse of seven climate/shared-navigation PBAs; identifies the climate ventilation FID `0x50000137`, climate-bar icon inputs, selection-bar icon candidates, and the caller-provided icon contract of the shared function bar. The global FID-to-package join remains open.

- [Climate icon FID join investigation](research/id8-climate-icon-fid-join-investigation-2026-12-02.md) — maps repeated climate use of `0x50000137` to ventilation-related slots, records the selection-bar text/icon FID pairs, distinguishes package-local 128-bit bitmap IDs from PBA FIDs, and identifies the SQLite databases and expanded audit needed for the remaining join.
- [Selectionbar PBA composition and state boundary](research/id8-selectionbar-pba-composition-and-state-boundary-2026-12-02.md) — maps the four-entry climate `LT_State_SelectionBar` composition, child Text/Icon FID candidates, separates Selectionbar from the global Functionbar and ListTable, and records why active/inactive icon switching is not yet proven.

- [Selectionbar binary PBW audit](research/id8-selectionbar-binary-pbw-audit-2026-12-02.md) — exact binary inspection of regular icon button, OnOffSwitch variant, count-dependent list geometry, parent navigation state, Standard/Regular icon-class contract and external-color path; confirms `eParam_Selected` is bound in the switch variant, not the regular icon button.
- [Selectionbar color and cross-applet FID audit](research/id8-selectionbar-color-and-cross-applet-fid-audit-2026-12-02.md) — compares Selectionbar and MenuBar icon/text color imports, identifies the generic ExternalColor interface, and records cross-applet recurrence of climate FIDs; provider and numeric resource joins remain explicitly unresolved.
- [Cross-applet resource-FID distribution and system palette](research/id8-cross-applet-resource-fid-distribution-and-system-palette-audit-2026-12-02.md) — counts exact PBA byte occurrences of the three climate navigation candidates across the full nested archive, decodes the generic system color registry to serialized values, and keeps semantic/resource joins explicitly open.
- [PBA concatenated-record parser and full FID consumer trace](research/id8-pba-concatenated-record-parser-and-full-fid-consumer-trace-2026-12-02.md) — corrects first-record-only parsing, covers 1,832 records across 411 PBAs, maps all 15 `0x50000137`, 20 `0x5000002A` and one `0x50000911` authored resource references to component/child/parameter contexts, and audits 72 SelectionBar buttons across 31 PBAs (no authored selected/alternate icon parameter). AssetDB namespace join remains open.

- [Extracted-filesystem AssetDB coverage and LFS boundary](research/id8-extracted-filesystem-assetdb-coverage-and-lfs-boundary-2026-12-02.md) — inventories the committed `ivi_fs` PBW/PBA/PBX/RES/IDS coverage, the limited visible AssetDB package slice, and why Git LFS pointers in this tree cannot resolve the PBA FID-to-icon package join.


- [ID8 panel geometry, materials and applet-use evidence](../research/id8-panel-geometry-materials-applet-joins-2026-12-02.md) — scene-graph evidence for layered Selectionbar, Basic/Popup panels, Stage lighting shader and real applet control usage.
- [Native ID8 application shell widget contracts](../research/id8-native-application-shell-contracts-2026-12-02.md) — preliminary string-level evidence for stage/panel surfaces, titlebar/statusbar shared proxies, popup/overlay containers, graphic frames and control primitives.
- [Git LFS artifact retrieval validation](../research/id8-lfs-artifact-retrieval-validation-2026-12-02.md) — confirms a successful selective LFS pull from GitHub Actions, records the retrievable icon-audit artifact and diagnoses the later packaging-only `DB` shell failure.

- [Color-registry subsystems and SelectionBar provider boundary](research/id8-color-registry-subsystems-and-selectionbar-provider-boundary-2026-12-02.md) — separates HMI `.pbc` registries from DIDUI theme/mode `.ptc` registries, records ColorRegistry webapp/update-service path leads, and keeps the HMI SelectionBar external-color provider unresolved.

- [ID8 running-application visual implementation specification](research/id8-running-app-visual-implementation-spec-2026-12-03.md) — turns the recovered StageBackground, PanelBackground, Titlebar, SelectionBar, Functionbar, icon, control and typography evidence into a layered Native Shell implementation contract, with confirmed/partial/hypothesis boundaries and a prioritized build order.

- [PanelBasic, SelectionBar and Functionbar material reconstruction](../research/id8-panelbasic-selectionbar-functionbar-material-reconstruction-2026-12-03.md) — renderer-oriented specification of the three material families, decoded mask/shader behavior, scene-graph layers, PBW state contracts, confirmed Functionbar V4 token bindings and unresolved runtime color values.

- [ID8 color-registry source expansion and V4 provenance cross-check](../research/id8-color-registry-source-expansion-2026-12-03.md) — confirms the HMI system PBC is only a generic ten-color palette and the inspected 948-entry DIDUI PTC export does not contain Functionbar's exact V4 keys; their runtime provider and RGBA values remain unresolved.

- [ID8 PanelBasic / SelectionBar / Functionbar color provenance and geometry extraction](../research/id8-panel-materials-color-geometry-2026-12-03.md) — resolves mode-specific PTC panel colors and PBW V4-to-key bindings, records mesh bounds and vertex-shader transforms, and identifies the live ConstRegistry as the source for remaining global geometry constants.
- [ID8 panel color tokens (RGBA8)](../research/id8-panel-color-tokens-2026-12-03.json) — structured mode palettes and shared Panel/SelectionBar/Functionbar tokens extracted from DIDUI PTC registries.
