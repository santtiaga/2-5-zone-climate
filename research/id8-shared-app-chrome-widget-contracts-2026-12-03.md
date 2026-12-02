# MGU22 shared application chrome widget contracts (2026-12-03)

## Source payloads

Hydrated common-widget PBWs from:
`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/`

The export now includes:
`LT_Titlebar`, `TitlebarSharedProxy`, `ImportTitlebarSlot`, `ImportTitlebarOverwrite`, `LT_State_SelectionBar`, `LT_Button_SelectionBar`, `LT_List_SelectionBar`, `LT_State_Controlbar`, `LT_Button_Controlbar`, `LT_List_Controlbar`, `LT_Button_ValueList_Controlbar`, `LT_State_SeatSettings`, `LT_Table_SeatSettings`, `LT_Table_Equalizer`, `LT_Table_MyModes`, `LT_Table_Graphic`, and `LT_Tile_Graphic`.

## Titlebar

`LT_Titlebar.pbw` defines `LT_Titlebar_Regular` with a `Text` parameter using `LT_TextClass_Title`. It exposes horizontal and vertical text margins through named constants:

- border-to-text and text-to-border horizontal margins;
- top-to-text and text-to-bottom vertical margins.

The `TitlebarSharedProxy.pbw` is a separate shared/proxy contract. It manages titlebar redirection, child visibility, widget-description lists, container-active/focus state, stack-consumer relationships, tablet animation state, fixed-size elements, opacity and titlebar override activation. `ImportTitlebarSlot.pbw` binds a titlebar child into the shared titlebar proxy; `ImportTitlebarOverwrite.pbw` handles conditional override exchange.

**Implication:** the visible title text is a small child widget within a shared titlebar area; titlebar placement/visibility/focus are governed by a shared proxy, not by a generic app header alone.

## SelectionBar

`LT_State_SelectionBar.pbw` is a tablet-cursor state with a `List` of `LT_List_SelectionBar` items. It separately references:

- `SelectionbarBackgroundSharedProxy` as `BGPanel`;
- `SelectionbarBackAreaSharedProxy` as `BackAreaShared`;
- a statusbar back-arrow widget and its visibility/position/size/touch parameters;
- focus, distance-to-focus, content visibility, opacity, tablet content opacity, cursor type and leaf-mode state.

The selection-bar background and back area are independent shared components. The PBW includes animation entrypoints for static/dynamic background, cursor, tablet shadow, content area and foreground layers. This is a layered navigation assembly, not simply a row of tab buttons.

`LT_Button_SelectionBar.pbw` defines a selection-bar button with a primary selection-bar text class, optional icon/graphic, text visibility, selected state and visible-element-count-dependent layout. It contains layout branches for vertical and horizontal content and supports an OnOffSwitch variant.

## Controlbar

`LT_State_Controlbar.pbw` contains static and dynamic list branches, including a second-level list. It exposes second-level active state, content visibility, scrollbar visibility, tablet cursor/focus and scroll-fade parameters.

Its `panel_BG` child is an `eWidgetType_PanelBackground` instance with explicit visibility, content visibility, panel visibility without focus, container-active, opacity, panel type, second-level-active and navigation-transparency state. The PBW names `Global_PanelNavigationTransparency`, `Functionbar_Panel_CornerSize`, `Functionbar_Width`, `Functionbar_SecondLevelBar_Width`, and separate width/position/height layout inputs.

`LT_Button_Controlbar.pbw` has distinct one-row, checkbox, radiobutton and OnOffSwitch variants. It supports icon/graphic, text, small/large sizing, selection type, visibility and second-level-active state. The button layout is parameterized by functionbar horizontal/vertical margins and separate icon/text/checkbox/radiobutton/switch arrangements.

**Implication:** Controlbar is not just a static footer. It owns a panel background and a multi-state list with second-level navigation; its panel parameters must be wired independently of the page content.

## Real applet cross-check

The seat settings PBA string inventory confirms a `Titlebar` child using `LT_Titlebar_Regular`, plus seat table/button components. The equalizer PBA confirms a `Titlebar` child using the same titlebar widget and a separate `LT_Table_Equalizer` component with nine slider value/label inputs.

The PBA structural parser currently recognizes the titlebar and table hierarchy in these examples. The raw PBA string inventory also contains selection-bar and control-bar component names; those branches require a follow-up PBA parser extension before their exact instance overrides can be claimed.

## Shell guidance

For the Native App Shell, model the application chrome as separate semantic layers:

1. shared titlebar area/proxy with a title-text child;
2. page content/table/widget layer;
3. optional SelectionBar with independent background and back-area layers;
4. optional Controlbar with its own PanelBackground and second-level list.

Do not turn this into Start Menu tiles. The My Modes PBA's `LT_State_Wide_Bar_Tiles` is a separate applet-specific state; it is not the generic application shell.

## Limits and next joins

- The PBW string inventory establishes parameter names and component contracts, but not all exact dimensions or color values.
- The PBA parser does not yet expose every nested component branch; extend it to cover the selection/controlbar components in the seat PBA.
- Join PanelBackground color inputs to exact Color Registry IDs before replacing the current provisional browser panel surface.
- Decode the shared SelectionBar background/back-area packages and any referenced textures/meshes before drawing the browser navigation layer.
