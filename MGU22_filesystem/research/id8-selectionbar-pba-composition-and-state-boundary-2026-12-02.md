# ID8 selectionbar PBA composition and state-boundary audit — pass 13 (2026-12-02)

## Scope and evidence

This pass re-opened the extracted audit artifact at `/mnt/data/mgu22_audit_latest/icon-audit/` and compared three parsed PBA structures with the previously decoded shared PBW architecture:

- `st_car_climate_2023_sb_haxn.pba` → `LT_State_SelectionBar`
- `hmicorefunctionbar.pba` → `LT_State_Controlbar`
- `hmicoremenu.pba` → `LT_State_ListTable`

The PBA JSON preserves component hierarchy, parameter mappings, authored overrides and candidate resource FIDs. The shared PBW architecture report provides the corresponding selectionbar list/button and functionbar widget vocabulary. This pass does not have the global FID registry or the complete applet runtime binding graph.

## 1. Climate selectionbar is a four-entry composition

The climate `sb` PBA is not merely a resource-name container. Its root is `LT_State_SelectionBar`, and its `List` component contains four repeated `LT_Button_SelectionBar` children.

Each child maps two caller-facing parameters:

- `Text` → `Text`
- `Icon` → `Icon`

The PBA has no root inputs in the extracted decode. Its child-level authored resource overrides are:

| Child index | Text FID candidate(s) | Icon FID candidate |
|---:|---|---|
| 0 | `0x20033398` | `0x50000137` |
| 1 | `0x20033468` | `0x50000911` |
| 2 | `0x20033470` | `0x5000002A` |
| 3 | `0x200365D8`, `0x200365E0`, `0x200365E8` | `0x5000002A` |

These are observed fixed64-wrapper low-32-bit candidates from the parser, not yet globally resolved BMW resource IDs. The last child has three authored Text overrides; without the full parameter/state schema, it would be unsafe to collapse them into one label or assign them to specific conditions.

## 2. What the shared Selectionbar PBW tells us

The decoded common PBW family identifies the navigation structure as a compound surface:

- `LT_State_SelectionBar` owns the list, background panel, back area/arrow, cursor and foreground/background render entrypoints.
- `LT_List_SelectionBar` is based on `LT_List_Regular_WithoutScrollbar` and uses vertical-list animation and cursor-offset parameters.
- `LT_Button_SelectionBar` uses `LT_TextClass_Selectionbar_Primary`, horizontal content layout, icon margins that depend on visible-element count, and a dedicated text color import.
- A separate `LT_Button_SelectionBar_OnOffSwitch` option exists and embeds an OnOffSwitch widget.

This confirms that the climate PBA's repeated children are entries in the native selectionbar system, not arbitrary standalone icon buttons. The common PBW architecture also exposes navigation hierarchy signals such as active-path depth and left/right shift capability at the parent state level.

## 3. Selected/active appearance is not yet resolved

The current PBA child mappings expose only `Text` and `Icon`. They do not author an explicit `Selected`, `Focused`, `Pressed` or `IconVariant` override on those four entries.

The common widget corpus does use generic state parameters such as `eParam_Selected`, `eParam_Focused`, `eParam_Pressed` and `eParam_Enabled`, but corpus-wide occurrences do not prove which of them is consumed by this specific button. The selectionbar's cursor/active-path machinery suggests that selection is coordinated by the parent navigation state; the exact child rendering contract still needs the full PBW parameter graph or runtime caller.

Therefore the visual hypothesis `icon_Fan` = inactive and `icon_Fan_filled` = selected remains plausible, but is not proven by this PBA. Do not implement the pair as a confirmed BMW state transition yet.

## 4. Distinguish Selectionbar from Functionbar

The shared `hmicorefunctionbar.pba` is a different state, `LT_State_Controlbar`, with root inputs:

- `Mode`
- `SecondLevelActive`

Its first-level `LT_Button_Controlbar` maps caller-provided `Icon`, `Text`, `SelectionType` and `SpeedlockForClick`. Its second-level `LT_Button_1Row` maps `Text`, `Icon`, `IconVisible` and `SpeedlockForClick`.

This means the global functionbar does not hardcode a fixed icon set in this PBA; the caller supplies the icon/text values. It should not be confused with the climate app's four-entry `LT_State_SelectionBar` composition.

The shared `hmicoremenu.pba` is yet another state, `LT_State_ListTable`, containing titlebar, label, checkbox and preview-table content. It is not the source of the compact selectionbar icon list.

## 5. Implications for sidebar icon matching

1. The correct structural target for the climate left navigation is the `LT_State_SelectionBar` / `LT_Button_SelectionBar` chain.
2. The climate PBA supplies four icon FID candidates and corresponding text FID candidates; this is a stronger join target than a filename-only guess.
3. `0x50000137` is attached to the first selectionbar entry and also appears in ventilation-related climate controls elsewhere in the main-player PBA.
4. The other icon FIDs, `0x50000911` and `0x5000002A`, need global resolution before selecting replacement assets.
5. The selected state appears to be handled above or inside the shared selectionbar widget contract; the climate PBA alone does not establish a separate filled-image resource per entry.

## 6. Next research targets

- Resolve the four icon FIDs and all text FIDs against the global resource/text registry.
- Inspect the complete `LT_Button_SelectionBar.pbw` and `LT_List_SelectionBar.pbw` parameter graph, including nested field numbers and defaults, rather than only printable strings.
- Trace the provider/runtime caller that instantiates `LT_State_SelectionBar` and supplies the dynamic values for the last entry.
- Compare the resulting FID-to-package joins with `class_default` outline/filled icon contracts and their actual consumer state parameters.

## Evidence boundary

**Confirmed from the current extracted artifact:** four `LT_Button_SelectionBar` children; their Text/Icon parameter mappings; authored FID candidates; the three distinct shared PBA state identities and functionbar inputs.

**Confirmed from the previously decoded common PBW research:** selectionbar list/button architecture, navigation hierarchy signals, and functionbar caller-supplied Icon/Text/SelectionType contract.

**Not confirmed:** global FID-to-package resolution, exact semantic labels for every selectionbar entry, active/inactive icon switching, or the specific parameter that paints the selected entry.
