# Global ID8 OAP entry-point recovery checkpoint — 2026-12-02

## Scope

This pass continues the global BMW MGU22 / iDrive 8 HMI investigation. Climate remains a visual case study and asset source; it is not the scope boundary. The immediate objective is to recover the global OAP ID8 application description files and use them to reconstruct application composition, screen/navigation structure and shared-region integration.

## Verified repository facts

The research branch contains both expected global OAP entry points at:

`MGU22_filesystem/extracted/oap_fs/rootfs/usr/lib/oap-mainapp/rhmiData/uiDescriptions/ID8/application.xml`

`MGU22_filesystem/extracted/oap_fs/rootfs/usr/lib/oap-mainapp/rhmiData/uiDescriptions/ID8/uiDescription.json`

GitHub's repository file API returned Git LFS pointer records, not the underlying file bytes:

| File | LFS object SHA-256 | Size |
|---|---|---:|
| `application.xml` | `89159c82ea179de4114c7108614934ef31e221582c85c53435f7444edf36b3b1` | 4,940 bytes |
| `uiDescription.json` | `9f939ac1f65a5309f74e24f6d8e7829029f25458fd1d8fca044d054576c8f085` | 9,142 bytes |

The pointer sizes and hashes are direct repository evidence. The XML/JSON contents have **not** yet been inspected, so no claims are made about their schema, app list, navigation graph, view IDs or screen composition.

## Retrieval boundary

An attempt to read the LFS payloads through the linked GitHub fetch connector did not succeed: its URL allowlist rejected the `media.githubusercontent.com` host. The existing GitHub Actions workflow is therefore the appropriate retrieval path because it checks out the repository and explicitly pulls selected LFS objects.

The extraction workflow was reviewed and corrected in this pass:
- Renamed its workflow and artifact labels from climate-only wording to global ID8 HMI wording.
- Fixed a literal escaped newline that had joined two shell commands in the inventory step; the commands are now separate YAML block lines.
- Removed a stale trailing comment.
- Preserved the workflow's selected global shell PBWs, system registries, icon tree, representative background/cursor packages, OAP ID8 descriptions and full path inventories.

The workflow edit is committed, but successful execution and artifact creation have **not** been verified. Do not treat the payloads as recovered until a workflow run completes and the artifact is inspected.

## Why these two files matter

The global OAP ID8 descriptions are the natural starting point for the application-level layer above the reusable PBW library. Once decoded, they should be correlated with:
1. shared shell widgets such as `BasicFullscreen`, `BasicOverlay`, `PanelBackground` and `StageBackground`;
2. title/status/selection shared proxies;
3. app-specific OAP descriptions and HMI applet registration;
4. assetDB and widgetasset resource identifiers;
5. screen transitions, lifecycle and focus/navigation contracts.

The shared PBW directory inventory already establishes that these component families exist, but directory names alone do not prove their runtime composition or visual parameters.

## Next investigation steps

1. Run `mgu22-lfs-assets.yml` manually from GitHub Actions (`workflow_dispatch`) if the push-triggered run is not created.
2. Download and inspect the `mgu22-global-id8-hmi-assets` artifact; verify both OAP payload hashes against the LFS pointers.
3. Parse `application.xml` and `uiDescription.json` into a normalized app/screen/navigation inventory, preserving source paths and exact IDs.
4. Decode the representative shared PBWs and system registries; extract resource references, node types, geometry, colours, fonts and state/animation bindings.
5. Join the OAP descriptions to shared PBW widgets and assetDB/widgetasset resources. Record confirmed joins separately from filename-based candidates.
6. Extend the global research beyond climate to Media, Communication, Navigation, LiveCar and Apps asset domains.

## Evidence confidence

- **High:** both exact paths exist in the research branch; LFS pointer SHA-256 values and sizes; workflow text correction committed.
- **Medium:** the existing extraction workflow is intended to collect the listed global resources; this is based on workflow source, not a successful run.
- **Not established:** actual OAP XML/JSON contents, screen graph, navigation logic, exact runtime widget composition, OEM design tokens and resource-to-screen joins.

## Repository changes in this pass

- Corrected and renamed `.github/workflows/mgu22-lfs-assets.yml` for global ID8 HMI asset extraction.
- Added this dated checkpoint.
- Updated the root README with the OAP LFS retrieval boundary and the next global-HMI analysis stage.

All changes remain on `research/mgu22-resource-id-joins`; the application branch is untouched.
