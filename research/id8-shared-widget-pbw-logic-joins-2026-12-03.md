# MGU22 shared widget PBW logic graph findings (2026-12-03)

## Decoded definitions

The PBW logic-graph decoder was run after the common widget PBWs were hydrated. The export contains JSON graphs for 38 PBWs. The important shared app-shell results are:

### SelectionBar background override proxy

`SelectionbarBackgroundSharedProxy.pbw` exposes the node `UsedBGPanel`, which selects between:
- `OverrideBGPanel`;
- `OverridingBGPanel`;
- `BGPanelMode`.

This confirms the SelectionBar background is not a fixed bitmap or fixed panel instance. It supports a dynamic background override path. The browser implementation should preserve a separate background slot/override state rather than bake the bar into a single static image.

### PanelBackground geometry logic

`PanelBackground.pbw` has named logic nodes `CornerRight` and `CornerLeft`. Both calculate the visible corner region from:
- `eParam_WidgetWidth`;
- `eParam_WidgetHeight`;
- `List_Panel_RightCornerVisible_minSizeX/Z` or `List_Panel_LeftCornerVisible_minSizeX/Z`;
- the corresponding `eParam_CornerRightVisible` / `eParam_CornerLeftVisible` flags.

This confirms that corner visibility and size are responsive to panel dimensions and panel-type-specific minimum sizes. A single fixed CSS border-radius does not reproduce this contract.

### SelectionBar button layout

`LT_Button_SelectionBar.pbw` contains:
- `LayoutingFor5Elements`, derived from `eParam_VisibleElementCount`;
- `Button_SelectionBar_IconTopMargin`, which selects a five-element-specific margin or `Button_SelectionBar_IconTopMargin_5Elements`;
- the shared line-height constant `Global_LineHeight_SelectionBar`.

The number of visible navigation elements changes the icon layout; the button is not a fixed-size tile.

### Controlbar button layout

`LT_Button_Controlbar.pbw` includes:
- `IsSmall`, based on `ExternalSize == Small`;
- `VerticalSize`, selecting `Functionbar_ButtonSize_Small` or `Functionbar_ButtonSize_Large`;
- separate visibility nodes for `Checkbox`, `Radiobutton`, and `OnOffSwitch` selection types.

The functionbar button is a parameterized stateful control, not a generic button with a label.

### Other useful shared logic

- `BasicList.pbw` contains 13 named logic nodes for list sizing/visibility and cursor behavior.
- `BasicPopup.pbw` contains 6 named logic nodes for popup positioning/size.
- `BasicToolbelt.pbw` contains 22 named logic nodes for toolbelt content/fade/layout.
- `ShadowArea.pbw` contains 10 named logic nodes for shadow geometry/state.
- `TouchAreaSeparators.pbw` contains 5 named logic nodes for touch-area separator behavior.

## Browser implications

1. Keep the SelectionBar background as its own layer with an overrideable panel reference.
2. Build panel corner/edge geometry from width/height and visibility states; do not rely on one generic radius.
3. Recalculate SelectionBar icon spacing when the visible item count changes.
4. Model Controlbar button variants explicitly (small/large, checkbox, radiobutton, switch).
5. Preserve BasicList, BasicPopup, BasicToolbelt and ShadowArea as separate component families.

## Evidence boundary

These findings are from decoded PBW logic nodes and named references. They establish the dependency graph and branch conditions, not every runtime parameter value or the final pixel colors. Panel color tokens and actual applet instance overrides still need their own FID/resource-ID joins.
