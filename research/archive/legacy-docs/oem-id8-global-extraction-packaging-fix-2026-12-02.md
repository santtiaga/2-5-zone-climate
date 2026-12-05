# Global ID8 extraction packaging bug — verified and corrected — 2026-12-02

## Second artifact validation

Workflow run 46754059319 completed successfully and artifact 15544266878 was downloaded and inspected. The LFS path inventory confirmed that the selected visual packages are nested under widgetasset/deliveries rather than directly under widgetasset. Examples:
- deliveries/background/Stage/id8_Background_Stage
- deliveries/background/SuperStackGradientBackground/id8_livecar_superstack_gradientbackground
- deliveries/background/SuperstackSportinstruments/id8_background_superstack_sportinstruments
- deliveries/background/graphicframe/id8_background_graphicframe and gloss/IC/shadow variants
- deliveries/background/ic_widget_background/id8_ic_widget_background
- deliveries/colorbackground/id8_colorbackground
- deliveries/PowerGauge/Superstack/id8_superstack_powergauge
- deliveries/NaviStartup/superstack/id8_superstack_navistartup

The artifact's actual FILE-MANIFEST did not contain these payloads. The copy script incorrectly looked for them at widgetasset/<basename>. The registry copy loop also still referenced system_colorregistry.pbw, despite the LFS include list having been corrected to .pbc. Therefore the successful run did not deliver the promised registry or expanded visual package payloads. This is a packaging-script defect, not an LFS retrieval failure.

## Correction committed

Updated .github/workflows/temporary-mgu22-global-id8-extract.yml:
- Corrected copy-loop filename to system_colorregistry.pbc.
- Replaced invalid widgetasset root-level assumptions with the actual deliveries/... source paths.
- Added separate copies for Stage, SuperStackGradientBackground, SuperstackSportinstruments, PowerGauge/Superstack, NaviStartup/superstack, graphicframe, ic_widget_background and colorbackground.
- Corrected the LFS include patterns to match these actual nested directories.

Commit: f3c7f71d78322c2d249638331c2a94ac816d6d3b

The push-triggered workflow must complete and its manifest must be checked before declaring these files recovered.

## Research consequence

The repository path inventory is useful as a structural map: shared widgetasset names are logical delivery groupings, not necessarily direct children of widgetasset. Future extraction rules should be generated from the inventory's exact paths rather than inferred from directory labels.

## Next validation gates

1. Confirm the new run contains system_colorregistry.pbc in FILE-MANIFEST and SHA256SUMS.
2. Confirm Stage, SuperStackGradientBackground, graphicframe, ic_widget_background and colorbackground resources are physically present in the ZIP.
3. Parse the general system colour registry and compare its semantic keys with the shader/material uniform names in PBX scenes.
4. Inspect Stage and graphicframe PBX scenes and .attributes metadata for meshes, materials, effects and reusable visual geometry.

## Confidence

- High: second artifact omission and exact nested source paths are confirmed by the artifact manifest and checked-in widgetasset path inventory.
- High: corrected copy-loop paths and registry filename are present in commit f3c7f71d78322c2d249638331c2a94ac816d6d3b.
- Pending: successful recovery of the corrected payloads in the next workflow artifact.