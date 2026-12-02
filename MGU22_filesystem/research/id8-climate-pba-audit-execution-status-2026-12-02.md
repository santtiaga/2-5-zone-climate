# Climate PBA audit execution and parser hardening — 2026-12-02

## Current execution status

The research branch contains the temporary workflow `.github/workflows/temporary-mgu22-icon-resource-audit.yml` with both `push` and `workflow_dispatch` triggers. The workflow is intended to fetch only the selected Git LFS objects, decode the icon packages, and structurally parse the climate sidebar/bar/main-player/settings PBAs plus shared HMI function-bar/menu/general PBAs.

A run for commit `585b2c624f82015c2c0ade2aea9e74d60a89e7ac` was queried using the GitHub Actions run lookup for the `push` event and returned no runs. The available GitHub connection exposes run inspection and rerun operations, but no workflow-dispatch operation. Therefore this pass cannot claim that the latest workflow revision has executed or that any of the target PBA payloads have been parsed.

## Workflow hardening

The parser stage previously used `set -e` with direct parser invocations. One malformed/unexpected PBA could terminate the job before the audit ZIP was produced, hiding successful results from the other targets.

The workflow now:
- captures stdout and stderr separately for every PBA;
- records per-file `OK` / `ERROR` status in `pba-json/PARSE-STATUS.txt`;
- continues to the remaining PBA targets when one parser invocation fails;
- preserves JSON and summary output for successful parses and the stderr file for failures.

This changes only the temporary research workflow. It does not modify the production app or `main`.

## Next evidence gate

The next useful step remains a successful manual dispatch of **Temporary MGU22 icon resource audit** from the Actions tab on branch `research/mgu22-resource-id-joins`. Once the artifact exists, inspect in this order:

1. `st_car_climate_2023_sb_haxn.pba` — actual sidebar child widgets and authored overrides;
2. `hmicorefunctionbar.pba` and `hmicoremenu.pba` — shared compact navigation/function-bar consumers;
3. `st_car_climate_2023_bar_haxn.pba` — cross-check repeated navigation/control instances;
4. `st_car_climate_2023_main_player_haxn.pba` — distinguish page controls from sidebar navigation;
5. join candidate FIDs against the matching AssetDB resource delivery and widget contracts.

Do not substitute `class_menu_large/icon_Menu_Large_Fan` for the compact sidebar icon based on its name. The exact sidebar consumer and state pair remain unconfirmed until the PBA structure and resource references are available.

## Evidence boundary

Confirmed in this pass: workflow configuration, target PBA paths from the repository inventory, absence of a run for the queried push commit, and the parser error-handling improvement.

Not confirmed: successful LFS payload retrieval in the latest workflow run, decoded PBA structure, resource FID semantics, or the OEM compact-sidebar icon/state mapping.
