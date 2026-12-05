# MGU22 / ID8 research index

This is the canonical index for source-derived MGU22 / ID8 research used by the Native Shell and climate-control work. Extracted firmware/archive payloads remain in their source locations; this tree contains reports, decoded relationships and evidence boundaries.

## Research reports

### Widgets
- [ID8 tile, ambient-colour and spatial-light widget reconstruction (2026-12-02)](widgets/id8-ambient-color-tile-and-spatial-control-contracts-2026-12-02.md) — PBW contracts for ColorCard, AmbientLight preview, 3DTB, MyModes, Tile_Slider, Spotlight, InteriorLight and Flexlight.

### Materials and scene bindings
- [PanelBasic, SelectionBar and Functionbar material reconstruction (2026-12-03)](materials/id8-panelbasic-selectionbar-functionbar-material-reconstruction-2026-12-03.md) — panel families, meshes, masks, shader behavior and unresolved runtime colors.
- [OEM ID8 application backgrounds — rendering families and shader behavior](materials/oem-id8-application-background-rendering.md) — decoded panel/app background families, procedural gradients, RGB masks, noise, scroll fading, climate surfaces and weather overlays.
- [OEM ID8 StageBackground and SuperStack blur pipeline](materials/oem-id8-stage-background-and-superstack-blur-pipeline.md) — hydrated StageBackground GLSL and spot-mask textures, StageType selectors, app-specific SuperStack gradient, production offscreen Gaussian blur passes and the separate prototype blur family.
- [OEM panel scene defaults and depth-first mesh order](materials/oem-id8-panel-scene-default-uniforms-and-draw-order.md) — PBX material shader names, serialized float32 uniform defaults and exact 21-mesh scene traversal order.
- [OEM panel mesh → material → effect → sampler → bitmap joins](materials/oem-id8-panel-mesh-material-sampler-bitmap-joins.md) — exact PBX material/sampler links, effect and bitmap main-TOC joins, decoded bitmap hashes and 27/27 GLSL sampler-set checks.
- [OEM panel PBW uniform-source joins](materials/oem-id8-panel-pbw-uniform-source-joins.md) — 130 PBW uniform bindings, 134 PBX defaults, 67 PBW graph-node records, 77 widget parameters and five field-19 custom curves, with active GLSL uniform coverage across all 21 meshes.
- [Panel PBX decoder](tools/decode_panel_scene.py) — standard-library Python utility to reproduce mesh order, scene transforms and serialized uniform extraction from the three panel scene.pbx files.
- [Panel material-chain decoder](tools/decode_panel_material_chain.py) — reproducible mesh → material → effect → sampler → bitmap decoder with exact TOC/data-hash joins and decoded bitmap SHA-256 checks.
- [Panel PBW uniform decoder](tools/decode_panel_pbw_uniforms.py) — joins PBW uniform source descriptors and graph edges to exact PBX mesh attachments and effect GLSL, with an active-uniform coverage check.
- [OEM horizontal climate bar source reconstruction](materials/oem-climate-bar-source.md) — parent inputs, scene objects, effects, texture sampler bindings, bitmap inventory, mesh inventory and shader observations.
- [ID8 climate round scene bindings](materials/oem-climate-round-scene-bindings.md) — named object → material → effect → texture relationships, now joined to exact main-TOC indices.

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

The application-background pass now also decodes the global StageBackground shader and its three RGBA spot masks, including exact StageType selector outputs, geometry/UV/fade math and source hashes. A separate SuperStackGradientBackground uses four V4 colors and Vehicle/Offroad/Bargraph state masks. The production SuperStack blur is confirmed as a copy pass plus three horizontal/vertical Gaussian pairs, with a separate tinted panel sampler and scroll-area fade. This is distinct from the LFS-backed four-pass/motion prototyping_blur packages. The application-background pass also decodes source shader construction for the panel archive's main families: PanelBasic/Tile masks, StatusBar gradient/noise, AppIconDragBackground scroll-area fade, Climate Drawer procedural seven-color gradient, ClimateArea two-color mask, Toolbelt 8.2 layered moving gradients/glows, and weather day/night overlays. This does not yet include every applet-specific background or the full assetDB illustration catalog. The climate-round resource identity pass is complete for this RAMSES 27.0.140 build: all 14 effect and 14 bitmap sidecar IDs join exactly to their main TOC hashes, and all 14 scene effect/texture names join to those TOC entries. The old candidate table used shader data-resource order as if it were the main TOC; the corrected indices are in the resource map. For the three panel families, all 21 meshes now have exact attribute-ID → main TOC → payload joins, decoded geometry arrays and source local transforms (64 unique attribute payloads across 89 attribute rows). The UInt16Array 53-byte metadata prefix is now handled correctly. Derived world transforms and depth-first mesh order are documented using RAMSES 27.0.140 conventions; PBX serialized material defaults are decoded for all 21 meshes. The static mesh → material → effect → sampler → bitmap chain is exact for all 21 meshes, with 27/27 sampler-set checks and all 22 target bitmap payloads decoded and hashed. PBW uniform sources are now joined for all 21 meshes: 130 PBW bindings, 134 PBX defaults, 67 nested graph-node records, 77 widget parameters and five field-19 custom curves; all active shader uniforms are accounted for. Blend/depth/cull state, active V4 registry values, graph output evaluation, screen-unit conversion and pixel parity remain unresolved. The V4 PBW token names and required registry LFS object IDs are now recorded separately; actual registry payloads and RGBA values remain unavailable.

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

- [PBW uniform-source joins and graph nodes](materials/oem-id8-panel-pbw-uniform-source-joins.md)
- [Panel runtime parent bindings and PanelType asset map](materials/oem-id8-panel-runtime-parent-bindings.md)
- [Parent/import PBW binding decoder](tools/decode_panel_parent_bindings.py)


## Stage runtime and blur pipeline follow-up (2026-12-05)

- [Investigation summary and next actions](reports/id8-stage-runtime-blur-investigation-summary-2026-12-05.md) — what was done, what was learned and the remaining work.

- [StageBackground runtime values, real PBA evidence and blur export status](materials/oem-id8-stage-runtime-and-blur-export-followup-2026-12-05.md) — global ImportStageBackground bindings, four StageType selectors, numeric PBW/PBX defaults, LiveCar/MyModes/HMI SuperStack PBA instances, production blur pass flags and exact evidence gaps for offscreen allocation.
- [Hydrated LFS export workflow](../.github/workflows/export-mgu22-prototyping-blur.yml) — canonical export workflow. It runs only from this shared research branch or manual dispatch; source files and application branches are not changed by the workflow.
- Export status: run 47540177190 completed and produced artifact 15940504424, but its source inventory was empty (0 PBA, 0 PBW, 0 Stage/blur package files and 0 LFS objects on the current research branch). The workflow now fetches all remote refs and all reachable LFS objects to locate source files held on another branch; that scan is in progress.
- Research scope is consolidated in `research/mgu22-research-consolidation`. New source findings, reports, tools and summary updates belong here; do not create parallel research branches for this investigation.
