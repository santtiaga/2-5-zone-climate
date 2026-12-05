# Global ID8 extraction correction and expanded visual asset pass — 2026-12-02

## Correction from path inventory

The first artifact did not contain the general system colour registry. The workflow's selected filename was incorrect: the actual repository path is system_colorregistry.pbc, not system_colorregistry.pbw. The path inventory from the successful artifact confirms the .pbc extension. The earlier report correctly noted that general UI colour tokens were not yet decoded, but this pass now corrects the extraction workflow so the actual registry is pulled.

## Expanded shared visual package selection

The artifact's widgetasset path inventory revealed reusable global packages beyond the initially selected four: Stage, SuperStackGradientBackground, Superstack, graphicframe, background, ic_widget_background and id8_colorbackground. The temporary extraction workflow now includes these packages alongside blur_superstack_background, blur_superstack_panel, tiles_background and cursor.

The expanded selection is intended to sample shared backgrounds, stage surfaces, superstack presentation and graphic-frame primitives. It remains a targeted package, not a full copy of all 1,714 widgetasset paths.

## Workflow change

Updated .github/workflows/temporary-mgu22-global-id8-extract.yml on research/mgu22-resource-id-joins. The LFS include list and guarded copy list now use system_colorregistry.pbc and include the expanded visual package set.

Commit: e2abdd86d4e6086124e8356d1be7f30708149b22

The push-triggered workflow run must complete before claiming the registry and additional visual packages were recovered.

## Newly identified research targets

- Decode system_colorregistry.pbc as the actual general system colour registry; keep VEHICLE_CARPAINT_colorregistry.pbc separate.
- Inspect Stage and Superstack assets to understand stage backgrounds, menu surfaces, transitions and composition.
- Inspect graphicframe and id8_colorbackground for reusable card/panel primitives.
- Locate shader source files referenced by PBX scenes; current widgetasset path inventory does not show standalone .vert/.frag files, so shader code may be packaged elsewhere or embedded in resource payloads.

## Confidence

- High: actual system registry extension and expanded package directory names are present in the repository's widget inventory.
- Not yet established: successful LFS retrieval of the corrected registry, content/values of the system colour registry, and visual details of expanded packages.