# MGU22 / ID8 research index

This is the canonical index for all source-derived MGU22 / ID8 research used by the Native Shell and climate-control work. The research branch also contains the extracted MGU22 firmware filesystem, decoded OEM assets, extraction tools and the historical investigation archive. The filesystem is preserved under **../MGU22_filesystem/**; reports, decoded relationships and evidence boundaries are organized in this tree.


### Runtime reverse engineering

- [RAMSES renderer → StageBackground ELF findings (2026-12-05)](runtime/RAMSES_STAGEBACKGROUND_ELF_FINDINGS_2026-12-05.md) — ELF dependency topology, exported render/offscreen APIs, and first AArch64 disassembly of `RenderPipeline::setupBlurPass`.

## Canonical branch and source inventory

All continuing MGU22 / ID8 source research belongs on **research/mgu22-research-consolidation**. Do not create additional topic branches. The branch is based on the latest consolidated application tree and retains the resource and blur branch histories as merge parents.

- **../MGU22_filesystem/extracted/** — extracted MGU22 filesystem roots, including ROOT_rootfs, ivi_fs and the other source trees. The filesystem README records approximately 4.8 GB and 42,621 extracted files. Large payloads are represented through Git LFS; use Git LFS when cloning or fetching the payloads. See [filesystem inventory](../MGU22_filesystem/README.md).
- **assets/oem_id8/** — climate-bar and round-widget curves, cursor geometry, shader extracts and available icons.
- **assets/id8-panel-materials/** — extracted PanelBasic, SelectionBar and Functionbar bitmap, raw texture, geometry, mesh-manifest and shader resources.
- **buttonbarslider/** and **buttonbarslider_background/** — decoded button-bar slider shader resources, asset manifest and curve model.
- Root **tools/** and **scripts/** — preserved extraction, inventory and decoder utilities from the resource branch; **tools/** inside this tree contains the consolidated reproducible decoders.
- **archive/legacy-docs/** — previous research notes and data retained as a historical snapshot; current maintained reports remain in their categorized locations above.
- **archive/branch-notes/** — the two small research notes that were nested under the previous resource branch's research/research directory.
- **../.github/workflows/** — source export, LFS extraction, icon, panel material, Hmi8 and RAMSES ELF analysis workflows. The current blur export workflow is retained from the consolidation branch.

The merge preserved the latest app files from the consolidation branch, copied the complete MGU22_filesystem Git tree from the resource branch without flattening it, retained unique extracted assets and workflows, and kept the old documentation snapshot without overwriting newer documents. See [the consolidation record](BRANCH_CONSOLIDATION.md) for exact source commits and merge details.

## Research reports

- [Research audit, deduplication and next steps (2026-12-05)](RESEARCH_AUDIT_AND_NEXT_STEPS_2026-12-05.md) — exact duplicate cleanup, workflow status and prioritized source investigation.

### Widgets
- [ID8 tile, ambient-colour and spatial-light widget reconstruction (2026-12-02)](widgets/id8-ambient-color-tile-and-spatial-control-contracts-2026-12-02.md) — PBW contracts for ColorCard, AmbientLight preview, 3DTB, MyModes, Tile_Slider, Spotlight, InteriorLight and Flexlight.

### Materials and scene bindings
- [PanelBasic, SelectionBar and Functionbar material reconstruction (2026-12-03)](materials/id8-panelbasic-selectionbar-functionbar-material-reconstruction-2026-12-03.md) — panel families, meshes, masks, shader behavior and unresolved runtime colors.
- [OEM ID8 application backgrounds — rendering families and shader behavior](materials/oem-id8-application-background-rendering.md) — decoded panel/app background families, procedural gradients, RGB masks, noise, scroll fading, climate surfaces and weather overlays.
- [OEM ID8 StageBackground and SuperStack blur pipeline](materials/oem-id8-stage-background-and-superstack-blur-pipeline.md) — hydrated StageBackground GLSL and spot-mask textures, StageType selectors, app-specific SuperStack gradient, production offscreen Gaussian blur passes and the separate prototype blur family.
- [Stage runtime, prototype blur recovery and WebGL render specification (2026-12-05)](materials/oem-id8-prototyping-blur-and-webgl-render-spec-2026-12-05.md) — all-refs LFS export, full 34-file prototyping_blur package, exact four-pass/motion kernels, prototype display profile, Stage shader equations and unresolved allocation/opcode evidence.
- [OEM ID8 StageBackground runtime and blur export follow-up](materials/oem-id8-stage-runtime-and-blur-export-followup-2026-12-05.md) — global ImportStageBackground bindings, four StageType selectors, numeric PBW/PBX defaults, PBA joins and production blur pass topology.
- [OEM panel scene defaults and depth-first mesh order](materials/oem-id8-panel-scene-default-uniforms-and-draw-order.md) — PBX material shader names, serialized float32 uniform defaults and exact 21-mesh scene traversal order.
- [OEM panel mesh → material → effect → sampler → bitmap joins](materials/oem-id8-panel-mesh-material-sampler-bitmap-joins.md) — exact PBX material/sampler links, effect and bitmap main-TOC joins, decoded bitmap hashes and 27/27 GLSL sampler-set checks.
- [OEM panel PBW uniform-source joins](materials/oem-id8-panel-pbw-uniform-source-joins.md) — 130 PBW uniform bindings, 134 PBX defaults, 67 PBW graph-node records, 77 widget parameters and five field-19 custom curves, with active GLSL uniform coverage across all 21 meshes.
- [Panel PBX decoder](tools/decode_panel_scene.py) — standard-library Python utility to reproduce mesh order, scene transforms and serialized uniform extraction from the three panel scene.pbx files.
- [Panel material-chain decoder](tools/decode_panel_material_chain.py) — reproducible mesh → material → effect → sampler → bitmap decoder with exact TOC/data-hash joins and decoded bitmap SHA-256 checks.
- [Panel PBW uniform decoder](tools/decode_panel_pbw_uniforms.py) — joins PBW uniform source descriptors and graph edges to exact PBX mesh attachments and effect GLSL, with an active-uniform coverage check.
- [OEM PBX render-target decoder](tools/decode_oem_pbx_render_targets.py) — extracts raw PBX render-target resource fields, including integer dimension pairs and float scale candidates, without guessing undocumented format/filter enum mappings.
- [OEM horizontal climate bar source reconstruction](materials/oem-climate-bar-source.md) — parent inputs, scene objects, effects, texture sampler bindings, bitmap inventory, mesh inventory and shader observations.
- [ID8 climate round scene bindings](materials/oem-climate-round-scene-bindings.md) — named object → material → effect → texture relationships, now joined to exact main-TOC indices.
- [OEM ID8 application-panel Stage content bindings](materials/oem-id8-application-panel-stage-content-colorregistry-2026-12-02.md) — application and panel Stage content bindings.

### Geometry and widget topology
- [OEM round-slider cursor asset](geometry/oem-climate-cursor-asset.md) — cursor mesh geometry, state layers and shader behavior; explicitly distinct from the central round dial.
- [OEM ID8 panel mesh payloads and local transforms](geometry/oem-id8-panel-mesh-geometry-and-transform-joins.md) — exact attribute-ID → main TOC → payload joins, decoded position/UV/optional-color/index arrays and scene-node local transforms for all 21 PanelBasic, SelectionBar and Functionbar meshes.
- [Climate round parent-widget topology](geometry/oem-climate-parent-widget-topology.md) — round-slider asset, touch area, increase/decrease controls and parent input contract.

### Resource identity
- [Climate round exact effect and bitmap TOC map](resources/oem-climate-effect-toc-map.md) — exact .ids → main-TOC joins for all 14 effects and 14 bitmaps; corrects the earlier confusion between main TOC and shader payload indices.
- [ID8 Panel V4 color-token resolution](resources/oem-id8-panel-v4-colorregistry-resolution.md) — exact PBW token dependencies and LFS registry payload gaps; no guessed RGBA values.

### Runtime graph, shader math and animation
- [Climate bar animation curves and shader parameter graph](runtime/oem-climate-bar-animation-curves.md)
- [Climate bar central-gap pixel remap](runtime/oem-climate-bar-center-gap.md)
- [Climate bar recovered animation curves](runtime/oem-climate-bar-curves.md)
- [Climate bar decoded runtime math](runtime/oem-climate-bar-runtime-math.md)
- [Climate round source-derived curves](runtime/oem-climate-round-curves.md)
- [Climate round recovered runtime graph](runtime/oem-climate-runtime-graph.md)
- [RAMSES animation interpolation evidence and limits](runtime/oem-id8-ramses-curve-interpolation.md)

### Investigation log
- [BMW ID8 climate slider — OEM resource research](reports/id8-climate-slider-oem-research.md) — chronological extraction log, bitmap/resource decoding, RAMSES serialization findings, and explicit next binary-decoding tasks.
- [StageBackground and blur investigation summary](reports/id8-stage-runtime-blur-investigation-summary-2026-12-05.md) — done / learned / next record.

### Filesystem and package catalog
- [MGU22 filesystem layout and ID8 asset catalog](filesystem/mgu22-id8-filesystem-layout-and-asset-catalog.md) — SWFK/IVI resource-store separation, package counts, climate widget families, loader configuration and the 1920×720 profile's 3:1 asset workaround.

### Panel archive decoding
- [ID8 panel archive: PBW graphs, mesh inventory and scene-resource bindings](filesystem/archive-id8-panel-pbw-mesh-resource-analysis.md) — source-derived PBW defaults and graph objects, mesh attribute manifests, PBX material/effect/resource joins and GLSL behavior for PanelBasic, SelectionBar and Functionbar.

## Repository asset inventory

The following checked-in assets are concrete implementation artifacts referenced by the reports. Their presence in Git is verified; this inventory does not imply that every shader uniform, texture value or visual output has been validated against a live MGU22 display.

| Asset | Purpose / relation |
|---|---|
| `assets/oem_id8/climate_bar_base.vert`, `climate_bar_base.frag` | Climate-bar base shader extracts |
| `assets/oem_id8/climate_bar_animation_curves.json` | Normalized climate-bar animation curve records |
| `assets/oem_id8/climate_bar_curve_keyframes.json` | Climate-bar curve keyframe data |
| `assets/oem_id8/fx_divisions.vert`, `fx_divisions.frag` | Periodic division shader extracts |
| `assets/oem_id8/cursor_geometry.json` | Round-slider cursor geometry record |
| `assets/oem_id8/cursor/effect_00..02.vert/.frag` | Cursor material/effect shader extracts |
| `oem_climate_round_curves.js` | Executable evaluator for the two recovered round-slider SizeX curves |
| `assets/oem_id8/icons/` | Available climate-related icon assets; see [icon inventory](../assets/oem_id8/icons/README.md) |

## Related project documentation retained outside this tree

These files describe app architecture, vehicle/runtime interfaces or diagnostics rather than the OEM visual reconstruction reports above. They remain in `docs/` and are not duplicated here:

- [MGU22 UI design system](../docs/mgu22-ui-design-system.md)
- [Climate SOME/IP signal map](../docs/climate-signals.md)
- [IHKA diagnostics](../docs/ihka-diagnostics.md)
- [Vehicle identification](../docs/vehicle-identification.md)

## Latest research correction (2026-12-05)

The application-background pass now also decodes the global StageBackground shader and its three RGBA spot masks, including exact StageType selector outputs, geometry/UV/fade math and source hashes. A separate SuperStackGradientBackground uses four V4 colors and Vehicle/Offroad/Bargraph state masks. The production SuperStack blur is confirmed as a copy pass plus three horizontal/vertical Gaussian pairs, with a separate tinted panel sampler and scroll-area fade. The all-refs LFS export now recovered the distinct prototype family: a complete 34-file `prototyping_blur` tree with four-pass and three-pass motion blur, blur-window compositor, default blit and tablet shadow. The prototype project.ini profile explicitly enables `eva_PROTOTYPING_BLUR` at 2880×960; the 3:1 registry resolves MainScene to 2880×960×540. The four-pass and motion GLSL kernels and texture ping-pong order are now source-decoded. Stage delivery PBW numeric defaults, selector inputs, seven curve endpoints and the exact GLSL Stage composition are recorded in the new report. The PBW graph operator semantics for Stage node codes 8/19, final runtime `u_intensity`, and the offscreen target's own allocation format/filter/scale remain unresolved. Do not equate scene viewport size with a proven offscreen allocation, and do not infer RGB/RGBA format from the GLSL output type alone. Other panel/round-scene evidence boundaries remain as documented in their reports.

## Evidence and confidence rules

- **Observed** — directly present in inspected PBW/PBA, PBX, GLSL, mesh, bitmap manifest, resource table or source-code record.
- **Joined** — two or more concrete records establish a relationship, such as scene object → material → effect → sampler, or uniform → PBW token.
- **Strong interpretation** — structural meaning supported by multiple source relationships but not itself a literal serialized field.
- **Inferred / provisional** — plausible reconstruction not yet validated against the exact runtime or reference capture.
- **Unresolved** — required payload, provider, numeric runtime value, schema, transform or binary index has not been verified.

Never turn token names into guessed colors, source units into CSS pixels, a scene name into an unverified TOC index, or a referenced delivery path into proof that its payload was recovered.

## Maintenance and link policy

- Keep one canonical copy of each investigation under this tree.
- Update the relevant report in the same commit as new evidence or corrections; retain superseded conclusions as clearly marked corrections where they explain the evidence trail.
- Preserve exact source revisions, asset paths, resource IDs, units and confidence boundaries.
- Add newly decoded assets to the inventory with their role and evidence status.
- Check all relative Markdown links after moving reports. Do not claim pixel parity or runtime validation without a recorded reference capture and reproducible comparison.

## Stage runtime and blur pipeline follow-up (2026-12-05)

- [All-refs export, prototype blur package and WebGL render specification](materials/oem-id8-prototyping-blur-and-webgl-render-spec-2026-12-05.md) — current detailed report with source paths, kernel coefficients, Stage shader math and unresolved runtime allocation/opcode items.
- [Hydrated LFS export workflow](../.github/workflows/export-mgu22-prototyping-blur.yml) — canonical export workflow. It runs only from this shared research branch or manual dispatch; source files and application branches are not changed by the workflow.
- Export run [47540476518](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47540476518) completed successfully and uploaded artifact 15942280190. Its export report records 10 refs and 23,819 reachable LFS object references; the complete prototype blur directory was recovered with 34 files (56,533 bytes). The package copies across three source branches have matching package-relative hashes.
- All new research reports, README updates and summaries belong in `research/mgu22-research-consolidation`. Do not create parallel research branches or modify `main` / Native Shell during source investigation.


## PBX render-target metadata follow-up (2026-12-05)

The prototype blur PBX records now expose the 4-pass relative scale values (0.5/0.25), the derived 1440×480 and 720×240 targets for the 2880×960 profile, and explicit motion-blur target dimension pairs (960×720, 480×720, 240×720). Raw format and sampler enum codes are retained without invented symbolic mappings. The Stage graph is joined to the named `clamp3.outputR` node, but the operation types for the four-input state aggregator and two-input intensity node remain unresolved. See the [updated render specification](materials/oem-id8-prototyping-blur-and-webgl-render-spec-2026-12-05.md) and [PBX target decoder](tools/decode_oem_pbx_render_targets.py). The next required evidence is the actual MGU22 `ivi_fs` RAMSES renderer/plugin binaries (or original `ivi_fs.zip`), not another PBW-only export.

### StageBackground and blur runtime

- [ID8 StageBackground PBW/resource join](runtime/ID8_STAGEBACKGROUND_PBW_RESOURCE_JOIN_2026-12-05.md) — direct PBW asset references, Superstack StageBlur linkage, production seven-pass blur graph, and prototype four-pass graph with explicit 0.5/0.25 bitmap scales.
- [Decoded OEM blur shaders](runtime/decoded_shaders/) — extracted fragment shader sources for the prototype `blur_buffer_4pass` and production `blur_superstack_background` packages.
- [StageBackground bitmap manifest](runtime/stage_background_bitmap_manifest.json) — exact RAMSES TOC names, dimensions, format code, swizzle, decoded byte counts and SHA-256 values.
