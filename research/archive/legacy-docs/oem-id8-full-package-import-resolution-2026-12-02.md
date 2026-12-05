# Full-package PBW import resolution — first pass — 2026-12-02

## Scope and provenance

Re-downloaded the completed global ID8 artifact from workflow run 46757616093 (artifact ID 15546046770) and unpacked its nested package. The nested package contains 5,586 entries. File inventory:

| Extension | Count |
|---|---:|
| PBW | 1,861 |
| RES | 1,233 |
| IDS | 1,219 |
| PBX | 14 |
| attributes | 14 |
| PBVAR | 2 |
| PBC | 2 |
| PBconst | 1 |
| XML | 1 |
| JSON | 1 |

The PBW scan recursively decoded all 1,861 files with zero wire-format parse errors.

## Full-package import census

| Metric | Result |
|---|---:|
| PBW files parsed | 1,861 |
| PBW parse errors | 0 |
| Import token occurrences | 1,385 |
| Unique Import symbols | 212 |
| Symbols with filename-level candidate | 55 |
| Symbols not matched by filename heuristic | 157 |
| Occurrences in matched symbols | 366 |
| Occurrences in unmatched symbols | 1,019 |

This supersedes the earlier common-widget-only import count (1,110 occurrences across 653 files). The larger full-package scan adds PBWs from the ID8 resource subtree and gives the correct scope for the next dependency-resolution phase.

## Most frequent import references

| Symbol | Occurrences | PBW files using it |
|---|---:|---:|
| ImportAnimationClass_ScrollAreaContent_Bindings | 131 | 105 |
| ImportAnimationClass_ScrollAreaContent_VerticalList | 120 | 96 |
| ImportTextClass_ColorAsExternal_List_Primary | 86 | 53 |
| ImportTextClass_Color_List_Primary | 72 | 64 |
| ImportTextClass_ColorAsExternal_List_Secondary | 52 | 12 |
| ImportTabletBasic | 31 | 31 |
| ImportTabletRenderPasses | 30 | 30 |
| ImportTabletAnimationStandard_Bindings | 26 | 26 |
| ImportTabletAnimationStandard | 25 | 25 |
| ImportTextClass_Color_List_Secondary | 22 | 16 |
| ImportShadow | 21 | 21 |
| ImportStartMenuWidgetBindings | 21 | 18 |
| ImportContainerLongpressHandling | 20 | 19 |
| ImportCursor | 19 | 19 |
| ImportTextClass_ColorAsExternal_App_Matrix | 17 | 7 |
| ImportTextClass_ColorAsExternal_List_Info_White | 17 | 7 |
| ImportTouchArea | 15 | 15 |
| ImportArrow | 14 | 14 |

The highest-frequency unresolved names are animation binding modules and text-class modules. This suggests that the common visual language depends heavily on shared animation and typography resources, but their actual definitions must be found in registries or package metadata before drawing that conclusion as a concrete resource join.

## Filename-resolution method and caveats

The first-pass resolver checks case-insensitive filenames for the import symbol, common file extensions, and a candidate with the leading `Import` removed. It finds 55 candidate symbols in the extracted package. Examples include:

- `ImportTabletBasic` → `ivi/common/id8/widget/ImportTabletBasic.pbw`
- `ImportTabletRenderPasses` → `ivi/common/id8/widget/ImportTabletRenderpasses.pbw`
- `ImportTabletAnimationStandard` → `ivi/common/id8/widget/ImportTabletAnimationStandard.pbw`
- `ImportShadow` → `ivi/common/id8/widget/ImportShadow.pbw`
- `ImportStageBackground` → both `ImportStageBackground.pbw` and `StageBackground.pbw`
- `ImportCursor` → both `ImportCursor.pbw` and `cursor.pbw`

These are filename-level candidates, not proven runtime binding edges. Multiple matches require instance-level disambiguation.

The 157 unmatched symbols are **unresolved**, not missing. The package includes 1,233 RES, 1,219 IDS, 14 PBX, 14 attributes files, PBVAR/PBC registries and OAP XML/JSON. Those resources have not yet been semantically scanned for definitions or aliases in this pass. Imports may also be logical loader identifiers rather than direct filenames.

## What is now established

1. The earlier 653-PBW corpus is only the common-widget directory; the selected package contains 1,861 PBWs in total.
2. All 1,861 PBWs parse successfully with the corrected raw-wire decoder.
3. There are 212 distinct import symbols and 1,385 occurrences across the full package.
4. A simple package-wide filename lookup yields 55 candidate module matches.
5. The remaining 157 require registry/resource/loader analysis; no absence claim is justified.
6. This pass does not yet claim an application PBA-to-PBW instance graph.

## Next investigation

1. Search the complete RES/IDS/PBX/attributes and registry payloads for the unresolved text-class, animation-class and binding identifiers.
2. Inspect OAP application XML/JSON and package manifests for module-loader or resource-ID joins.
3. Resolve duplicate filename candidates by checking import instance context and PBW composition.
4. Only then construct directed dependency edges: importing PBW → logical module symbol → canonical target resource → consuming application state/page.
5. Keep Start Menu and tile resources out of app-page visual inference; shared text/animation/render-pass modules remain in scope because they are global dependencies.

Machine-readable partial census: `docs/data/mgu22-full-package-import-resolution-2026-12-02.json`.
