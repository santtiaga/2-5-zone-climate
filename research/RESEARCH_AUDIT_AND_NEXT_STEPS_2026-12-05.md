# Research audit, deduplication and continuation

Date: 2026-12-05

## Scope and method

Audited the canonical `research/mgu22-research-consolidation` branch after branch consolidation. Exact duplicates were identified by Git blob SHA within the research subtree; matching filenames alone were not treated as proof of duplication.

## Deduplication performed

Removed ten byte-identical copies from `research/archive/legacy-docs/`. The canonical copies remain in their maintained locations:

- `climate-signals.md`, `ihka-diagnostics.md`, `mgu22-ui-design-system.md`, `vehicle-identification.md` — canonical copies remain in `docs/`.
- `oem-climate-bar-animation-curves.md`, `oem-climate-bar-center-gap.md`, `oem-climate-bar-curves.md`, `oem-climate-bar-runtime-math.md` — canonical copies remain in `research/runtime/`.
- `oem-climate-cursor-asset.md`, `oem-climate-parent-widget-topology.md` — canonical copies remain in `research/geometry/`.

The archive remains a historical record for unique earlier investigations; it no longer stores these exact duplicates.

## Duplicates intentionally retained

- The panel SelectionBar shader files `fx_edge.vert` and `fx_shadow_outer.vert` currently have identical Git blob content. Their OEM resource names and material roles differ, so both paths are retained until source-level identity is established.
- The filesystem contains identical JSON/configuration blobs in multiple vSomeIP, language/locale and applet directories. These are path-specific firmware payloads. They are not removed: identical bytes do not prove that the firmware paths or deployment variants are interchangeable.
- No LFS source tree or extracted firmware path was flattened or deleted as part of this cleanup.

## Workflow audit

Ten source/export workflows were retargeted to the canonical branch. In the first post-retarget run set, seven succeeded and three failed. Two failures were corrected and rerun successfully; the current result is **9 of 10 distinct workflows successful**, with the panel-material publication workflow still unresolved:

- RAMSES ELF analysis failed after the three requested LFS payloads hydrated. The inspection script's checksum step passed a directory to `sha256sum`; it has been changed to hash files recursively. The corrected run **47556601544** completed successfully and uploaded artifact **15947514930** (8,567,968 bytes). This confirms the targeted binaries can be hydrated and the inspection job can complete; it does not itself establish the renderer's internal runtime semantics.
- Icon resource audit failed during preparation because it assumed two SQLite files (`sqltext.db` and `sqlspeech.db`) existed under the extracted HMI data tree, although the targeted tree contains no such files. Those unrelated database requirements were removed; corrected run **47556921697** completed successfully and uploaded artifact **15948740279** (968,722 bytes).
- Panel materials/ColorRegistry extraction completed its decode and geometry steps but failed at the final commit/push step. The connector exposes the failed step but not its detailed runner log, so the exact push failure is not asserted. Its decoded results were not uploaded because the upload step was after the failed commit step. Existing committed panel geometry/material reports remain the current evidence; this run is not counted as a new published dataset.

The other seven workflows completed successfully. Individual runs are linked from the [Actions page](https://github.com/santtiaga/2-5-zone-climate/actions).

## Research status and next work

### Established by source joins

- Panel scene draw order, PBX material/effect/sampler/bitmap joins, mesh payloads/local transforms and PBW-to-PBX uniform-source relationships are documented in the maintained panel reports.
- StageBackground shader/masks and the separate SuperStack production blur path are source-decoded.
- The distinct prototype blur package has been recovered; its four-pass/motion kernels, target scale metadata and Stage graph joins are recorded. Prototype values are not used to infer production SuperStack dimensions.
- The production `scene_base_superstack` PBX now has a complete size path: `TBitmap`/`TRenderTarget` semantic fields select `ScreenWidth` and `ScreenHeight`, both SuperStack targets use scale 0.25, and `GalLoader` applies that scale before creating Ramses render buffers. See `research/runtime/SUPERSTACK_OFFSCREEN_PIXEL_DIMENSIONS_2026-12-06.md`.
- Profile-specific SuperStack dimensions are resolved: 720×240 for the embedded 14.9-inch 2880×960 coding snapshot; 480×160 for the 12.3-inch physical 1920×720 profile whose HMI logical render height is 640.
- Remaining Stage items include PBW graph operator semantics, the final runtime `u_intensity` producer, and offscreen allocation format/filter. The exact active display profile must still be confirmed per target vehicle when applying these values.

### Priority next steps

1. Capture the successful RAMSES ELF analysis text outputs into a durable research report (the Actions artifact is temporary and expires).
2. Review the successful icon audit artifact from [run 47556921697](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47556921697); verify the icon consumers and applet PBA references before changing any Native Shell assets.
3. Repair the panel extraction workflow's publication path: upload its decoded output before attempting a branch push, then determine the exact push failure from the runner log. Do not overwrite the existing maintained reports with generated output.
4. Continue Stage runtime analysis only with the hydrated `ivi_fs` renderer/plugin ELF evidence. Do not infer render-target allocation enums or graph operator meanings from PBW/PBX labels alone.
5. Resolve offscreen allocation format/filter separately from the now-confirmed pixel dimensions; do not reuse the external-scene `setupOffscreenBuffer` API as a proxy for PBX render targets.
6. After the ELF evidence is available, join runtime symbols/strings and call sites to the already-decoded Stage PBW/PBX/GLSL chain. Keep the live-device validation boundary explicit.

## Safety boundaries

This audit changed only the canonical research branch. It did not modify `main` or `work/mgu22-native-climate-shell`. It did not remove firmware files, LFS pointers, resource paths or semantically distinct shader files. It does not claim that the firmware can be executed in a live MGU22 emulator or that visual parity has been validated.
