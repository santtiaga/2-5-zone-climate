# MGU22 / ID8 research index

This directory is the single home for written research reports used by the Native Shell work. The source corpus remains under `MGU22_filesystem/`; reports are grouped by the subject they establish, not by the archive or extraction directory from which they were discovered.

## Current reports

### Widgets and applet contracts
- [ID8 tile, ambient-colour and spatial-light widget reconstruction (2026-12-02)](widgets/id8-ambient-color-tile-and-spatial-control-contracts-2026-12-02.md)
  - PBW-level contracts for ColorCard, AmbientLight preview, 3DTB, MyModes, Tile_Slider, Spotlight, InteriorLight and Flexlight.
  - Records missing delivery payloads and distinguishes observed string-level bindings from unresolved runtime values.

### Materials, geometry and shaders
- [PanelBasic, SelectionBar and Functionbar material reconstruction (2026-12-03)](materials/id8-panelbasic-selectionbar-functionbar-material-reconstruction-2026-12-03.md)
  - Renderer-oriented reconstruction of the three distinct panel families, including mesh branches, mask/shader behavior, PBW contracts and unresolved runtime color joins.
  - Explicitly excludes Start Menu/Tiles as the Native Shell design target.

## Repository layout

```text
research/
├── README.md
├── widgets/       # PBW/PBA widget contracts and applet behavior
├── materials/     # material families, masks, meshes and shader inputs
├── geometry/      # decoded transforms, dimensions and mesh-space findings
├── resources/     # RES/IDS, bitmap and delivery-resource joins
├── runtime/       # provider, registry and runtime-value joins
└── reports/       # cross-domain synthesis and dated investigation logs
```

Create a category directory when its first evidence-backed report is ready; empty placeholder directories are intentionally not committed.

## Evidence rules

- **Observed** means directly present in inspected PBW/PBA, shader, mesh, bitmap manifest or registry data.
- **Joined** means two or more concrete source records establish a relationship (for example, uniform → PBW token).
- **Interpretation** means a structural explanation consistent with the source but not itself a literal source field.
- **Unresolved** means the required provider, runtime value, delivery asset, transform or schema has not been verified.

Reports must preserve these distinctions. Do not turn token names into guessed colors, source units into CSS pixels, or missing delivery references into fabricated artwork.

## Maintenance

- Keep one canonical report per investigation; update or supersede it rather than creating parallel copies in different source folders.
- Keep extracted firmware/archive contents under `MGU22_filesystem/`; only research documents and their index belong here.
- Every investigation report should end with evidence confidence and concrete next steps.
- Native Shell implementation and its preview are separate from this research archive.
