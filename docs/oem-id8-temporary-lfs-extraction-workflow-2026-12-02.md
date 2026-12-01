# Temporary global ID8 LFS extraction workflow — 2026-12-02

## Objective

Provide an isolated GitHub Actions route to fetch selected Git LFS payloads directly on GitHub and package them as a downloadable artifact. This avoids relying on GitHub's ordinary source-file API for LFS objects and does not modify the working application or `main`.

## Workflow added

`.github/workflows/temporary-mgu22-global-id8-extract.yml`

Commit: `629789f67fef6465bcb42c65285b7a01358342da`

Branch: `research/mgu22-resource-id-joins`

The workflow:
- checks out only the research branch with automatic LFS disabled;
- runs a targeted `git lfs pull --include=...` for global OAP ID8 descriptions, shared shell PBWs, system registries, default ID8 icons and selected shared widgetasset background/cursor packages;
- copies available payloads into a staging directory with existence checks, recording missing paths instead of aborting on the first absent optional resource;
- writes a SHA-256 manifest and a file manifest;
- uploads `mgu22-global-id8.zip` as artifact `mgu22-global-id8` with seven-day retention.

The selected asset scope is deliberately global: shared shell, icon library and reusable visual packages. Climate-specific backend libraries and climate-only widget payloads are excluded from this temporary extraction.

## Failure analysis from the previous extraction attempt

The earlier run `46752882285` completed with failure. Its job steps show:
- checkout succeeded;
- selected LFS download succeeded;
- payload verification succeeded;
- packaging failed;
- artifact upload was skipped.

Thus the LFS retrieval mechanism itself was not the failure point. The previous packaging step used unconditional `cp` calls for a mixed list of mandatory and optional paths, so one missing path could stop the entire package. The new workflow replaces those unconditional copies with checked copy helpers and a manifest.

## Run status

The workflow file commit is verified. Immediately after the commit, the Actions runs listing had not yet returned a run for this new workflow. Therefore no successful run or artifact is claimed yet. If GitHub does not trigger it from the branch push, use Actions → Temporary MGU22 global ID8 HMI extraction → Run workflow, selecting `research/mgu22-resource-id-joins`.

## Next steps after artifact upload

1. Download `mgu22-global-id8` and inspect the two OAP description files.
2. Parse app identifiers, view/screen definitions, navigation and shared-region references.
3. Decode the shared PBWs and system registries; extract exact resource IDs, geometry, colours, typography, states and animations.
4. Join PBW references to assetDB/widgetasset resources. Mark confirmed references separately from filename-based candidates.
5. Expand the extraction to other global ID8 asset domains (Media, Communication, Navigation, LiveCar and Apps) after this first package is validated.

## Evidence boundary

- **Verified:** workflow file committed on the research branch; previous run's LFS and verification steps succeeded while packaging failed.
- **Not yet verified:** new workflow execution, artifact upload, payload completeness and contents of OAP descriptions.
- **Safety boundary:** no changes to `main` or the working application branch.
