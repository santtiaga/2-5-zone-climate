# ID8 Selectionbar binary PBW audit — pass 14 (2026-12-02)

## Scope and source

This pass inspected the original binary PBW payloads from the existing Library archive `mgu22-id8-all-applet-pbas.zip`, extracting its nested `mgu22-global-id8.zip` and decoding the exact files:

| Widget | Source path inside nested archive | Bytes | SHA-256 |
|---|---|---:|---|
| `LT_Button_SelectionBar` | `ivi/common/id8/widget/LT_Button_SelectionBar.pbw` | 2,582 | `6726a3c1332fe2db1859dfa7178ea4747e4e964e686ba7cf6ae50148f95f3ac9` |
| `LT_List_SelectionBar` | `ivi/common/id8/widget/LT_List_SelectionBar.pbw` | 1,079 | `e680d45bf4214e18ad374aab2e45ccf03e65824fae4795bedec9d4a1a3656481` |
| `LT_State_SelectionBar` | `ivi/common/id8/widget/LT_State_SelectionBar.pbw` | 6,028 | `623040b172bc38ca7aacff1df1d2fbf1bab4ef9be09241a45d6e38b7bb75957c` |

Outer source archive SHA-256: `8020f82f78c892e2e32ab3d1c6aef457e8dfd6dcf9dbece3625e5d1754169751`.

The parser recursively walked protobuf wire records and retained nested field paths, strings and scalar values. Numeric protobuf field meanings are not assigned where no schema exists.

## 1. Base Selectionbar button: icon is a standard icon child

The binary `LT_Button_SelectionBar.pbw` defines:

- root widget `LT_Button_SelectionBar`;
- root/type `eWidgetType_BasicButtonSelectionbar`;
- child `Icon` with class `LT_IconClass_Standard`;
- child `Text` with class `LT_TextClass_Selectionbar_Primary`;
- icon graphic input `Graphic` mapped from `Icon`;
- external and regular Selectionbar primary text-color imports;
- horizontal content layout `Layout_Content_Horizontal`;
- icon top-margin parameter `Button_SelectionBar_IconTopMargin`;
- left/right margins `Button_SelectionBar_LeftMargin` and `Button_SelectionBar_RightMargin`;
- list-entry interface/bindings and `BasicClickInputHandling`.

Crucially, the regular icon child is an `LT_IconClass_Standard` and its graphic is supplied through the `Icon` input. The PBW does not declare a second icon child, a `SelectedIcon` input, or an explicit `eParam_Selected` binding on this base button.

## 2. Selected state: special OnOffSwitch variant only

The same PBW contains a separate widget definition named `LT_Button_SelectionBar_OnOffSwitch`:

- child `OnOffSwitch` uses `eWidgetType_OnOffSwitch`;
- child state `Checked` is mapped from `eParam_Selected`.

This is direct binary evidence that `eParam_Selected` is consumed by the Selectionbar's OnOffSwitch variant. It is not evidence that the regular icon button uses `eParam_Selected` to switch between outline and filled icon resources.

The generic corpus contains selected/focused/pressed parameters in many unrelated widget families; their presence elsewhere cannot be used to infer a contract for this base icon button.

## 3. Text and icon visibility / count-dependent layout

The base button exposes `TextVisible` and `eParam_VisibleElementCount`. Its PBW includes count-aware layout selectors and the following named values:

- `LayoutingFor5Elements`;
- `Button_SelectionBar_MaxLines_5Elements` and `Button_SelectionBar_MaxLines`;
- `Button_SelectionBar_IconTopMargin_5Elements` and `Button_SelectionBar_IconTopMargin`;
- `Button_SelectionBar_LeftMargin` and `Button_SelectionBar_RightMargin`;
- `Global_LineHeight_SelectionBar`;
- `TextChildPreferredSizeScript` / `hmi_getWidgetPreferredSize`.

The list PBW independently exposes count-specific layout constants:

- top margins: `SelectionBar_TopMargin_1Element` through `SelectionBar_TopMargin_5Element`;
- spacing: `SelectionBar_Spacing_2Element` through `SelectionBar_Spacing_5Element`;
- element heights: `SelectionBar_Element_Height` and `SelectionBar_Element_Height_5Elements`;
- `eParam_VisibleElementCount`;
- `SelectionBarCursorOffset` and `ContentAnimation_ContentOffsetStart_VerticalLists`.

This confirms that the native Selectionbar adapts its vertical geometry to the number of visible entries. The scalar wire values are preserved in the raw audit but are not converted into pixel dimensions or enum meanings without the corresponding schema and parameter providers.

## 4. Parent state remains responsible for navigation composition

The `LT_State_SelectionBar.pbw` root composes:

- `List` → `LT_List_SelectionBar`;
- `BGPanel` → `eWidgetType_SelectionBarBackgroundShared`;
- `BackAreaShared` → `eWidgetType_SelectionBarBackAreaShared`;
- `StatusbarBackArrowLeft` → `eWidgetType_Arrow`;
- cursor, tablet shadow and separate static/dynamic background, content and foreground entrypoints.

The parent exposes navigation state such as `eParam_ActivePathDepth`, `eParam_LeafMode`, `eParam_LeftShiftPossible`, `eParam_RightShiftPossible`, `eParam_CursorCompositionFromRight`, `eParam_HasFunctionListChild`, `eParam_DistanceToFocus` and `eParam_TabletFocused`.

This reinforces the architectural boundary: navigation/cursor/path state is coordinated by the parent Selectionbar state, while the ordinary button receives its icon graphic and text through its own child inputs. The parent state does not establish an outline/filled icon pair for the ordinary button.

## 5. Consequence for fan icon integration

The visual assets `icon_Fan` (outline) and `icon_Fan_filled` (filled) remain a plausible visual pair. However, the actual standard Selectionbar button PBW does not show a selected-icon input or a state-to-image swap. Its child uses `LT_IconClass_Standard`, whereas the filled fan package was previously found to use an Image/`eParam_ImageId` contract rather than the same IconType contract as the outline package.

Therefore:

1. Do not yet implement `icon_Fan` → `icon_Fan_filled` as a proven native Selectionbar selected-state transition.
2. Keep the outline icon as the structurally compatible candidate for the regular `LT_IconClass_Standard` slot, subject to resolving its actual resource ID.
3. Treat selected appearance as a separate unresolved question: it may be expressed through class color/opacity/focus treatment, a parent cursor/overlay, or runtime-provided alternate content. The inspected base PBW alone does not choose between these possibilities.
4. The OnOffSwitch mapping is a distinct special case and should not be generalized to normal navigation icons.

## Evidence boundary

**Confirmed from exact binary PBWs:** widget hierarchy, standard icon class, Graphic→Icon mapping, text class/imports, count-aware layout names, list count variants, parent navigation-state names, and the OnOffSwitch `Checked`→`eParam_Selected` mapping.

**Not confirmed:** semantic meaning of each scalar field, numeric pixel dimensions, the visual selected-state treatment of a regular icon button, the global FID→AssetDB package join, or runtime class-to-resource resolution.

## Next targets

1. Resolve the Selectionbar's `LT_IconClass_Standard` parameter provider and resource-ID path.
2. Trace the climate PBA's four icon FIDs through the global FID registry and the standard icon class to RES/IDS package IDs.
3. Inspect the text-color imports and focus/active path state to determine whether regular selected entries change glyph color/opacity rather than image identity.
4. Compare a non-climate applet that uses the same Selectionbar and verify whether its ordinary icon buttons follow the same contract.
