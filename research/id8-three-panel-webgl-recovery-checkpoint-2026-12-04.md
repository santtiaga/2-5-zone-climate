# MGU22 three-panel WebGL reconstruction: PBW recovery checkpoint

Date: 2026-12-04  
Branch: `research/mgu22-resource-id-joins`  
Scope: read-only recovery and structural inspection of the original panel payload artifact. No Native Shell, legacy app, or OEM source assets changed.



## Successful Import PBW parser export and graph-level follow-up (2026-12-04)

The corrected dual-checkout workflow completed successfully:

- Run: [47411698890](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47411698890)
- Artifact: `mgu22-panel-runtime` (ID `15880399643`, 1,171,953 bytes)
- Research parser was checked out separately from the OEM source branch; all export steps passed.
- The artifact contains seven decoded Import PBW files under `decoded-import-pbw/`, including `ImportPanels.json`, `ImportMenuBarPanel.json`, `ImportBackArrowPanel.json`, and the three shared ImportDefinitions files.

### Additional PanelBackground graph detail

The decoded common `PanelBackground.pbw` has exactly two logic outputs:

- `CornerRight` (node 28): `eParam_WidgetWidth` is compared against `List_Panel_RightCornerVisible_minSizeX`, and `eParam_WidgetHeight` against `List_Panel_RightCornerVisible_minSizeZ`; the result is gated by `eParam_CornerRightVisible`.
- `CornerLeft` (node 29): same structure, independently referencing `List_Panel_LeftCornerVisible_minSizeX/Z` and `eParam_CornerLeftVisible`.

The PBW graph confirms the dependency shape but still does not provide numeric values for the four minimum-size constants.

### Additional SelectionBar graph detail

The decoded `LT_State_SelectionBar.pbw` exposes the following named outputs:

- `ArrowLeftBorderOffset` (18): selects between zero and `MenuNavigationArrow_DefaultLeftBorderOffset` based on `BackAreaMode`.
- `ArrowLeftWidth` (19): in the BackAreaMode branch, takes `Global_BackAreaWidth`; otherwise zero.
- `ArrowLeftVisible` (22): combines the no-stack-consumer-focus state, distance-to-focus logic and `xParam_FocusInMenuDock`.
- `StatusbarBackArrowLeftVisible` (23): requires `BackAreaMode`, `Global_Selectionbar_StatusbarBackAreaEnabled`, and `eParam_LeftShiftPossible`.
- `StatusbarBackArrowLeftPosition` (24): combines `ArrowLeftOffset` with `Global_Selectionbar_StatusbarBackAreaPosZ`.
- `StatusbarBackArrowLeftSize` (25): uses `Global_BackAreaWidth`.
- `eParam_WidgetSize` (31), `eParam_MenuHeight` (32), `BGPanelMode` (35) are also explicit graph outputs.

This confirms the wiring and conditional branches, not the numeric global values. The independent fader branches and the separate Menubar/SelectionBar mesh materials remain mandatory in the eventual renderer.

### Import PBW parser status

The new `tools/inspect_mgu_pbw_import_graph.py` successfully emitted structured JSON for the alternate top-level field-2 Import PBW containers. It preserves raw protobuf fields and nested messages rather than guessing unknown schema fields. The import data confirms widget declarations and defaults, but does not resolve the remaining external globals. No source file on `main` or `work/mgu22-native-climate-shell` was modified.

### Updated next gate

The current blocker is no longer decoding the Import PBW containers. It is locating the *definition site* (not merely the references) for the external global variables and the four corner thresholds, then resolving per-scene PBX resource IDs, transforms and render state. Until those joins are available, a complete WebGL image would still require invented values and is therefore not being represented as finished.
