# Common application PBW inventory summary and import-reference census — 2026-12-02

## Verified corpus

Using the corrected raw-wire parser against the re-downloaded artifact from workflow 46757616093 (artifact 15546046770), the 653 files in `ivi/common/id8/widget/` all parse successfully. Root-field distribution is 532 field-1-only, 76 field-2-only and 45 mixed field-1/field-2 records. The provisional exclusion of 45 explicitly launcher-oriented filenames leaves 608 application/shared-library candidates; this is a working filter, not a definitive semantic boundary.

## Import-reference census

The 653-file pass found **1,110 import-token occurrences across 212 distinct import symbols**. The most frequent are:

| Import symbol | Occurrences |
|---|---:|
| ImportAnimationClass_ScrollAreaContent_Bindings | 105 |
| ImportAnimationClass_ScrollAreaContent_VerticalList | 96 |
| ImportTextClass_Color_List_Primary | 64 |
| ImportTextClass_ColorAsExternal_List_Primary | 53 |
| ImportTabletBasic | 31 |
| ImportTabletRenderPasses | 30 |
| ImportTabletAnimationStandard_Bindings | 26 |
| ImportTabletAnimationStandard | 25 |
| ImportShadow | 21 |
| ImportCursor | 19 |

Only four import symbols match a PBW basename inside this specific 653-file directory after case-insensitive normalization: Arrow, StageBackground, Cursor and DragAndDrop. This is **not** evidence that the other import modules are missing. The import names are logical module identifiers and their source files may live in other filesystem directories, be generated/packed differently, or be exposed through a loader registry. The next join must use the full filesystem path inventory and package metadata rather than basename matching alone.

## Application-component evidence

Representative decoded records show distinct page-level composition signatures:

- `LT_State_ListTable` contains nine repeated field-1 records and exposes list, static-area, external-scene, event/touch separator, filter-bar, stripline and navigation-button widget types.
- `LT_State_SeatSettings` has four field-1 records and one field-2 record, with dedicated seat-table, seat-button and general seat-area widget types; it references 17 imports.
- `LT_State_PlayerLiveCar` uses PlayerBasic, StaticArea, Vehicle_Content and SelectionBarBackgroundProxy.
- `LT_Table_Equalizer` exposes the Equalizer graphic plus internal equalizer text class and has 43 parameter/property/signal tokens.
- `LT_Table_Efficiency` uses EfficiencySlider, Asset and JourneyInfo stripline types.
- `LT_Table_MyModes` combines Asset and continuous Progressbar types.
- `LT_Button_Dropdown` composes InputFieldDropdown, an internal dropdown input and ValueList.
- `LT_Slider` exposes several horizontal slider-bar variants and left/right standard slider buttons.

These records support a reusable application component catalogue with distinct page archetypes. They do not prove final dimensions, resolved colors, complete child semantics or runtime binding.

## Next investigation

1. Join the 212 import symbols against the complete extracted filesystem path inventory, not only the common-widget directory.
2. Resolve applet PBA instances to the PBW page roots and their imported modules.
3. Build a dependency graph with source path, source hash, import token, target path, and confidence.
4. Prioritise the shared list/table, popup, slider, text/icon class and page-shell dependencies used by SeatSettings, Equalizer, LiveCar and MediaPlayer.
5. Keep Start Menu/tiles out of app-page style derivation; retain climate resources as a graphics/control specimen only.

The machine-readable summary is `docs/data/mgu22-common-widget-inventory-summary-2026-12-02.json`. All work remains on `research/mgu22-resource-id-joins`.
