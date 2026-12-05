# MGU22 internal application page shells, panel and stage-background architecture — 2026-12-02

## Scope

This pass distinguishes the shared composition layers used by internal application pages from launcher-specific panels and stages. Tile, MenuDock and Toolbelt artwork is not used as a design reference.

Sources: common ID8 PBWs `BasicList`, `BasicPlayer`, `BasicOverlay`, `BasicPopup`, `BasicWideTablet_NoPanel`, `PanelBackground`, `StageBackground`, `ImportPanels`, `ImportPanelsPopup`, `LT_State_ListTable`, `LT_State_SmallPopup`, `LT_State_SeatSettings` and `LT_State_SeatSettings_Rueko`. The PBA census contains 403 unique application PBA payloads, and the previous report classifies the main page archetypes found within those applets.

## 1. There is no single universal app background container

The common widget library exposes distinct page-shell paths:

| Shell / state | Panel import | Stage background | Titlebar | Main interpretation |
|---|---|---|---|---|
| `BasicList` | `ImportPanels` | not directly imported | `ImportTitlebar` | standard list/table page shell |
| `BasicPlayer` | `ImportPanels` | `ImportStageBackground` | shared titlebar import | media/player page shell |
| `BasicOverlay` | `ImportPanels`, panel type `popup` | no StageBackground import | none in this widget | overlay with a popup panel |
| `BasicPopup` | `ImportPanelsPopup` | no StageBackground import | not set by this PBW | popup composition with overlay, cursor, arrow and content area |
| `BasicWideTablet_NoPanel` | no `ImportPanels` | `ImportStageBackground` | `ImportTitlebar` | full-size page shell without a panel |
| `LT_State_SeatSettings` | no `ImportPanels` | `ImportStageBackground` | `ImportTitlebar` | spatial seat page with separate static/dynamic content layers |
| `LT_State_SeatSettings_Rueko` | no `ImportPanels` | `ImportStageBackground` | `ImportTitlebar` | full-screen Rueko adjustment page |

This is a widget-library contract comparison, not a claim that every PBA root is directly a BasicList or BasicPlayer instance. The PBA page-state child and the reusable shell are separate composition levels; their precise parent-child join must be retained where the serialized parent instance proves it.

The practical implication is important: an internal application page is not necessarily a single rounded rectangle placed on a uniform black background. Standard list pages, player pages, spatial full-screen pages and popup states select different root composition layers.

## 2. BasicList: panel-backed list/table page shell

The `BasicList` PBW root is `eWidgetType_ListBasic`. Its shared imports include:
- `ImportTabletBasic`, `ImportTouchArea`, `ImportArrow`, `ImportCursor`;
- `ImportTitlebar`;
- `ImportPanels`;
- foreground elements and tablet render passes;
- container long-press handling, shadow, list child-sort order and tablet animations.

The panel itself is not a baked image in BasicList. The shell delegates it to `ImportPanels`, which instantiates a `PanelBackground` child named `panel_BG` and passes it separate visibility, opacity, container-active, panel type, selection-panel, corner, navigation-transparency, second-level, shadow and background-opacity values.

BasicList also has explicit panel size and position inputs, list visibility, cursor/arrow geometry, tablet content opacity/visibility and independent content-preview visibility. This makes the list page a panel + tablet/content + cursor composition rather than a static backdrop.

The generic `LT_State_ListTable` remains a child/content state with separate StaticHeader, List, PreviewMap and ContentPreview siblings. Do not merge this content-state layout into the panel renderer itself.

## 3. ImportPanels: panel state is dynamic and coupled to page state

`ImportPanels.pbw` defines a child `panel_BG` with public mappings for:
- child sort order;
- internal panel visibility, opacity and container active state;
- panel type;
- selection panel;
- corner size and independent left/right corner visibility;
- navigation transparency and second-level state;
- left/right/ear shadow state;
- panel width and height adjustments.

The import maps its own panel type default to `default`, maps `List_Panel_CornerSizeZ` to the panel corner input, and binds panel visibility to content visibility / panel visibility. Panel opacity is derived from tablet-content opacity and container-active state. A `panelBGRenderPass` contains independent `background`, `default` and `content_preview` branches, with the panel size and position supplied by the owning shell.

Consequently, a panel may be partially transparent, hidden or resized as content/selection changes. It should not be implemented as an always-on opaque card with fixed dimensions.

## 4. PanelBackground: one parameterized panel renderer with asset-selected types

`PanelBackground.pbw` root type is `eWidgetType_PanelBackground`. It contains one `eWidgetType_Asset` panel child and separate shadow children.

Panel parameters include:
- `PanelType` (authored default `default`);
- `SizeX` / `SizeZ`, width and height adjustment;
- `SelectionPanel`;
- `CornerSizeZ`, left/right corner visibility;
- `NavigationTransparency`, `SecondLevel`, `OffsetX`;
- `PanelEdgesOnly`, `PanelBackgroundOpacity`;
- overall opacity, composition and container active;
- independent `ShadowRight`, `ShadowLeft`, `ShadowEarRight`, `ShadowEarLeft` and `ShadowSelectionNavi` states;
- shadow width and strength tokens.

The widget derives corner visibility from panel dimensions and size thresholds. Shadow shapes are separate scene children referencing `PanelBasicShadow`, not a baked shadow in the main panel bitmap. Thus the panel is composed from an asset-backed surface, optional edge/corner geometry and independent shadow pieces.

The widget exposes panel type as an input rather than hardcoding one visual. The exact mapping of the general `default` and `popup` types to concrete widgetasset package names is being resolved with the dedicated panel-package extraction in the next pass; this report does not guess the package mapping.

## 5. StageBackground: separate environment layer for full-screen pages

`StageBackground.pbw` root is `eWidgetType_StageBackground`. It instantiates a shared widget named `stageBackgroundControl` and an asset child with the source path:

`R0deliveries/background/Stage/id8_Background_Stage`

It also exposes:
- StageType and StageVisible state;
- StageSpotBrightness;
- an independent overlay asset/visibility input;
- an optional wireframe rectangle background/visibility branch.

The full-screen SeatSettings and Rueko states import StageBackground independently from their titlebar, content and cursor layers. This supports a layered stage/background treatment behind spatial content, rather than the list-style `panel_BG` being assumed to be the global screen background.

The stage asset should be treated as an environment/backdrop layer selected by a page shell. Its exact visual treatment is app/page-state and configuration dependent; no fixed color or gradient value is inferred from this PBW alone.

## 6. Popup has a different container/content split

`BasicOverlay` is an overlay shell that uses `ImportPanels` with the panel type set to `popup`; it calculates content preferred size, tablet position and overlay Z offset, and has its own touch-area / render-pass / shadow / animation imports.

`BasicPopup` is a different composite. It controls background-overlay visibility, content visibility, popup positioning, popup panel type/corner, cursor shadow, left arrow size, preferred content size and tablet target position. Its imports include `ImportPanelsPopup`, cursor, arrow, background overlay and popup-overlay animation.

`LT_State_SmallPopup` supplies the content state under BasicPopup:
- one static list without scrollbar;
- one scrollable popup list;
- dynamic fade tokens at top and bottom;
- glow extension and popup cursor-offset handling;
- separate minimum/maximum popup height.

Therefore, the popup panel/container and the inner list/header content remain two independently configurable layers. The opened dropdown popup follows the same broad separation, but other popup families may have their own specialised state widgets.

## 7. App reconstruction rules supported by this pass

1. Build separate page-shell variants: panel-backed list/table, player with panel + stage, full-screen stage page without panel, and popup overlay.
2. Keep panel visibility, opacity, container-active, selection, corners, edge-only mode, background opacity and all shadow edges as independent state.
3. Do not draw the global stage background as a substitute for the page panel, and do not draw the panel as a substitute for the stage.
4. Compose the panel from the panel surface plus separately controlled shadows/corners/edges.
5. Keep popup outer panel, overlay dimmer, cursor/arrow and inner list content independent.
6. Retain the list-table content split (header/list/map/content-preview) as its own content layout inside the owning page shell.

## Reproducibility / source hashes

- `BasicList.pbw`: `cd8298bfef5e428a7106dba009d599d445a12eda240f337eaba80bd9d899a04a`
- `BasicPlayer.pbw`: `575a843bfa6055699cd54955bc8fa314b6fbcda377b0302dc7af4f0763a5d0a3`
- `BasicOverlay.pbw`: `92f6517f1652be09225e95bcdc79d6b35baf8913d09f8a1c9b0ea9f230d29313`
- `BasicWideTablet_NoPanel.pbw`: `fe245a278f11a2f77a48b5f377d014c143e70d89edb59f5266ca306cdc8bfb2b`
- `BasicPopup.pbw`: `8ec2de0659d3ebe65cf34fdf877ffada465661bf1879c96c729181e601ecc842`
- `PanelBackground.pbw`: `8956fdd3fd67b97047401baa1c889773eba9c9f0366b10f2167f37ce82315dd3`
- `StageBackground.pbw`: `c1d3611f5beb27742446e18826f9bd315456ab1488e8b25d6de10d04a78c5861`
- `ImportPanels.pbw`: `046b1fd9a927746b4c2b260dea57fdb13db7c0ab09e3ec27b0839f8426b8e172`
- `ImportPanelsPopup.pbw`: `712579049e903da7523b19df897e859db64332bd6163d91f19ed689c274a2099`
- `LT_State_ListTable.pbw`: `923afdfd7ff16aee1d72e9db567bbb1b07eed862f763632a0fc89ff581d54516`
- `LT_State_SeatSettings.pbw`: `9fd21672e2f70e16ef5985fd4fec0d10a481a29dcdd76629fd737c5ef0ba44ca`
- `LT_State_SeatSettings_Rueko.pbw`: `3b7cccc13767bfbd0819f084ea41fc386c674135aa226d16dd21212e169efd96`
- `LT_State_SmallPopup.pbw`: `7b238290bac30d18dae03f11af9f6234d498174daca31a982fc619998eb56f15`

No runtime screenshots were used. This is a source-derived component architecture. Numeric panel dimensions, corner radii, colors and final texture treatment must be resolved from the actual panel asset package / variant configuration before pixel-level reconstruction.
