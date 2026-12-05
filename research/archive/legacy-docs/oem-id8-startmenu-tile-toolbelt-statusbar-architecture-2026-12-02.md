# ID8 start menu, tile, toolbelt and statusbar interaction architecture — 2026-12-02

## Purpose

This pass follows the complete 653-PBW common library into the global interaction surfaces. It focuses on the start menu, tile composition, toolbelt, statusbar and notification banners. The findings come from decoded printable strings and the protobuf-wire tree of the named PBWs. They establish interface names and composition references, not yet all numeric geometry or runtime event order.

## Start menu is a composed tablet scene, not a simple grid

`LT_State_Startmenu.pbw` identifies a state composition with:

- `LT_List_Startmenu` as the list/content structure;
- `LT_Bar_MainMenuBelt` as the menu belt;
- separate child sort ranks for menu-belt content and widget area;
- extended visible-area boundaries, left/right menu orientation and layout orientation;
- explicit config-mode, scrollbar visibility and scroll-area fade controls;
- separate tablet shadow, menubar shadow-killer rectangle, menu-bar panel and cursor layers;
- cursor focus-group and child-sort-order inputs;
- stage-type/visibility inputs and tablet content opacity/target position/rotation;
- imports for tablet base behavior, arrows, cursor, titlebar, menubar panel, foreground elements, render passes, long-press handling, shadow, stage background, group focus and standard tablet animation.

The state also includes layout entrypoints for MenuBarPanel, Cursor, TabletShadow, BackgroundStatic, BackgroundDynamic, ContentArea, ForegroundStatic and ForegroundDynamic.

**Interpretation:** start-menu rendering is a multi-layer tablet scene with an independently ordered menubar, cursor and shadow system. It coordinates focus groups, list content, scroll visibility and stage state. A recreation that draws only a tile grid would omit major shell behavior and depth ordering.

## BasicTile composition and asset contract

`BasicTile.pbw` declares:

- a `TileHeader` child with primary/secondary text and front/back/below icon slots;
- header visibility, max-line and header-type controls;
- a loading asset and loading/waiting state;
- cursor offset/size-increase parameters;
- total element count, large-tile/navigation-tile variants and tile width/height controls;
- overlay/panel visibility, corner size, left/right shadow-wing offsets and tile spacing;
- distinct render-pass entrypoints for graphic/background, content preview, tile background, panel overlay and shadow;
- a content layout and background layout;
- imports for TileBackground, TilePanel, Dropdown and horizontal scroll-area content animation;
- ListEntryInterface/ListEntryBindings.

This gives a clear layer graph: tile background and panel surface are separate; shadow and foreground graphic are separate; content preview and header are independently controlled; loading can hide content; horizontal list behavior is imported rather than embedded as a one-off tile animation.

`BasicStartmenuWidget.pbw` complements this with panel assets for `id8_panel_tiles` and `id8_panel_widget`, configurable SizeX/SizeZ, CornerSizeZ, Navigation, Opacity and scroll-area fade/direction controls. The config overlay is a separate direct-touch delete control with visibility, opacity, icon and focus ID.

## Toolbelt: gesture-driven drawer plus content state

`BasicToolbelt.pbw` exposes a substantially richer interaction model than a static shortcut tray:

- drawer-flap closed/opened widgets and visibility;
- touch area, drag area and background overlay;
- global drag offset, touch-down and pan-active inputs;
- content width/height/position/size and pan offset;
- active animation, duration, start offset, open/close thresholds and direction;
- signals including CloseToolBelt, OpenToolBelt and background-rectangle touched;
- swipe-open and pan-to-animation transitions;
- SouthTrigger / controller-key handling;
- background-overlay inner-rectangle geometry and opacity;
- shared imports for tablet, panels, cursor, render passes, shadow and background overlay.

`LT_State_Toolbelt.pbw` organizes the drawer into Recommendations, System and Shortcuts sections. It exposes separate visibility and title fields, list/matrix child widgets, compact-mode capability, long/short shortcut slots and signals for long/short shortcut layout. Preferred-size calculations and per-section heights/margins are part of the layout contract.

The `LT_State_Toolbelt_8_2.pbw` is a distinct variant. It composes a system bar and drag-and-drop shortcut matrix, with explicit cell size, shortcut button width/height/spacing, touch-area separator type, cursor glow/shadow visibility and an animation data-exchange trigger. This version should be treated as its own layout contract, not assumed to be a rename of the older toolbelt.

## Statusbar and shared title/status regions

`LT_State_Statusbar.pbw` composes a `PanelBackgroundStatusbar` with panel type `statusbar`, opacity, tablet content opacity, container-active and panel-visible inputs. It includes a statusbar area redirection widget, projected-mode visibility, a time element, shadow-area geometry and several layout entrypoints.

Together with `StatusbarAreaSharedProxy` and `TitlebarSharedProxy`, this indicates that app-specific content can be redirected into stable shell regions. The titlebar proxy exposes child-widget descriptions, child visibility, container activity, stack/tablet focus states, functionbar/selection-parent flags, proxy activation and tablet animation state/value. The statusbar state is similarly not just a painted strip: it owns panel/shadow layout and projected-mode/time behavior.

## Notification banner structure

`LT_Table_NotificationBanner.pbw` and `LT_Table_NotificationBannerWithCTA.pbw` expose a reusable notification row/banner composition:

- standard icon class and optional graphic;
- primary and secondary text with separate text classes;
- secondary-text visibility;
- optional arrow;
- notification counter element and visibility;
- opacity/container-active state;
- optional CTA background/button state with enabled/pressed/focused inputs;
- preferred-size and horizontal layout calculations.

This separates notification content, counter, CTA interaction and banner surface into independently configurable children.

## Concrete design-system leads

The PBWs expose named global geometry variables rather than embedding all dimensions as isolated literals, for example:

- `Global_Toolbelt_Content_Width`, `Global_Toolbelt_Content_Height`;
- `Global_Toolbelt_Button_SideMargin`;
- `Toolbelt_8_2_SystemButton_Spacing`, `Toolbelt_8_2_ShortcutButton_Width/Height/Spacing`;
- `Global_StatusbarHeight`, `Global_Statusbar_PanelCorner_Width`;
- `MainMenuWidget_Cursor_CornerSizeZ`, `Global_Cursor_Offset`, `Global_Cursor_SizeIncrease`;
- `Tiles_Width`, `Tiles_Large_Width`, `Tiles_Height`, `Tiles_Spacing`, `Tiles_CornerSizeZ`;
- `Global_ShadowWingOffset`.

These names point to shared constants/registries as the next source for exact numbers. The variable names alone do not establish units, default values or scale conversion.

## Implementation model for a native-style reconstruction

The source evidence suggests this decomposition:

1. **Stage:** global background and dimming state.
2. **Start menu state:** tablet/list/menu-belt composition, focus groups, cursor, shadows and scrolling.
3. **Tile primitive:** background/panel/shadow/content/header/loading layers.
4. **Tile content:** application-specific child widgets using shared text/icon classes.
5. **Toolbelt:** separate gesture-driven drawer state with its own content and animation machine.
6. **Status/title regions:** proxy-driven shared slots with independent panel and shadow composition.
7. **Notifications:** shared banner rows and optional CTA controls.

For an implementation, model visibility, focus, selection, enabled/pressed state, container activity, opacity and animation progress as independent state variables. Avoid collapsing them into a single selected/unselected flag.

## Remaining uncertainties

- Exact numeric values and units for the global layout constants.
- Whether the toolbelt state transition signals map directly to runtime events or to an intermediate binding layer.
- Exact animation curve/keyframe semantics for pan-to-open and pan-to-close.
- Full OAP container/state graph for the production home screen and its component IDs.
- The exact PBW child field mapping and source asset IDs for each tile layer.
- Version-specific differences between toolbelt variants beyond the fields visible in their descriptors.

## Next steps

1. Join the named global constants to `system_constants.pbconst`, variant registries and any global colour registry.
2. Decode the field-7 composition trees for BasicTile, BasicStartmenuWidget and BasicToolbelt into explicit parent/child graphs.
3. Resolve each `deliveries/...` asset path through widgetasset/assetDB and export panel, shadow, cursor and tile artwork.
4. Decode the standard tablet animation imports and toolbelt animation tracks to recover timing/curve semantics.
5. Cross-reference the OAP app/state catalogue with titlebar/statusbar proxy widget descriptions.
6. Extract text-class and icon-class registries before choosing font metrics, colours or tint behavior.

## Reproducibility

All inspected PBWs are from the verified artifact in workflow run 46757616093 (artifact 15546046770). The report is committed to `research/mgu22-resource-id-joins`; no main or application branch files were changed.
