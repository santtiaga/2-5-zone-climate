# PBW inventory parser correction and complete common-library pass — 2026-12-02

## Source and reproducibility

This pass re-opened the nested payload from the verified global ID8 artifact:

- workflow run: [46757616093](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46757616093)
- artifact ID: `15546046770`
- extracted source directory: `ivi/common/id8/widget/`
- source PBW files: **653**
- artifact was downloaded and unpacked again for this pass; all 653 files were enumerated locally.

## Parser defect found

The previous inventory helper called `unwrap_pbw()`, which accepted only a wire message containing exactly one length-delimited field 1. That is not a valid general assumption for this corpus.

Raw-wire inspection of representative files found multiple valid root layouts:

- `BasicFullscreen.pbw`: one field-1 record;
- `BasicTile.pbw`: field 1 and field 2 records;
- `DirectTouchButton.pbw`: five repeated field-1 records;
- `LT_Button_1Row.pbw`: seven repeated field-1 records;
- `LT_Table_Equalizer.pbw`: field 1 and field 2 records;
- `LT_State_SeatSettings.pbw`: repeated field-1 records and a field-2 record.

The corrected parser decodes the complete PBW wire stream and retains the actual top-level field numbers/counts. It does not assign undocumented semantic meanings to fields 1 or 2.

## Corpus result

The corrected raw-wire pass parsed **653/653 files with zero wire-format errors**.

Root-field layout distribution:

| Root layout | Files |
|---|---:|
| Field 1 only | 532 |
| Field 2 only | 76 |
| Fields 1 and 2 | 45 |
| **Total** | **653** |

This establishes that the earlier single-envelope assumption was too restrictive. It does not establish a complete protobuf schema or the semantic meaning of each root field.

A provisional filename-family filter excluding 45 explicitly launcher-oriented PBWs (tile, StartmenuWidget, BasicTile/BasicStartmenuWidget, Toolbelt and related state/button/list families) leaves **608 application/shared-library candidates**. This is a scope filter, not an OEM semantic classification: shared modules may be imported by multiple contexts, so each candidate still needs parent-PBA and import-graph context before being labelled app-only.

The recovered non-launcher candidate set includes reusable app-page shells and controls such as BasicList/BasicPlayer/BasicPopup, LT_State_ListTable, LT_State_SeatSettings, LT_State_PlayerLiveCar, LT_Table_Equalizer, LT_Table_Efficiency, LT_Table_MyModes, LT_Button_Dropdown, LT_Button_ValueList, LT_Slider and the shared titlebar/status proxies.

## Scope implications

The full PBW inventory is now a viable basis for cross-application analysis. The next useful unit of work is not another filename census: it is a dependency graph that joins each application PBA root to its PBW state/table/button children, recursive imports, asset IDs, and render/effect resources.

Start Menu and tile PBWs remain excluded from visual-style inference. Their presence in the same common library is historical/source inventory only. Climate-specific PBWs remain available as graphic/control resource examples, not as the global app-page template.

## Repository changes

- Updated `scripts/research/mgu22_common_widget_inventory.py` to parse raw PBW wire messages and preserve root field counts.
- Added regression tests for single-field and multi-field root layouts.
- This report records the artifact provenance, parser defect, corpus counts and evidence boundaries.
- All changes are confined to `research/mgu22-resource-id-joins`; `main` and the working application branch are untouched.

## Next investigation

1. Run the corrected inventory against all 653 files and retain the complete JSON output as a research artifact.
2. Build an import/dependency graph for application-oriented PBWs and identify leaf modules versus page-level compositions.
3. Join the PBW inventory to the 403 unique parent applet PBAs, prioritising app pages (settings, media, equalizer, seats, vehicle status and popups).
4. Resolve asset/effect references only where parent PBA and PBW instance bindings support the join; keep unresolved candidates explicitly marked.
