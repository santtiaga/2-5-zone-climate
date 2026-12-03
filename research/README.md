# MGU22 / ID8 research index

This is the canonical index for source-derived MGU22 / ID8 research used by the Native Shell and climate-control work. Extracted firmware/archive payloads remain in their source locations; this tree contains reports, decoded relationships and evidence boundaries.

## Research reports

### Widgets
- [ID8 tile, ambient-colour and spatial-light widget reconstruction (2026-12-02)](widgets/id8-ambient-color-tile-and-spatial-control-contracts-2026-12-02.md) — PBW contracts for ColorCard, AmbientLight preview, 3DTB, MyModes, Tile_Slider, Spotlight, InteriorLight and Flexlight.

### Materials and scene bindings
- [PanelBasic, SelectionBar and Functionbar material reconstruction (2026-12-03)](materials/id8-panelbasic-selectionbar-functionbar-material-reconstruction-2026-12-03.md) — panel families, meshes, masks, shader behavior and unresolved runtime colors.
- [OEM horizontal climate bar source reconstruction](materials/oem-climate-bar-source.md) — parent inputs, scene objects, effects, texture sampler bindings, bitmap inventory, mesh inventory and shader observations.
- [ID8 climate round scene bindings](materials/oem-climate-round-scene-bindings.md) — named object → material → effect → texture relationships.

### Geometry and widget topology
- [OEM round-slider cursor asset](geometry/oem-climate-cursor-asset.md) — cursor mesh geometry, state layers and shader behavior; explicitly distinct from the central round dial.
- [Climate round parent-widget topology](geometry/oem-climate-parent-widget-topology.md) — round-slider asset, touch area, increase/decrease controls and parent input contract.

### Resource identity
- [Climate round effect TOC identity map](resources/oem-climate-effect-toc-map.md) — scene-effect to resource-TOC candidates with evidence and confidence labels.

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
