# ID8 navigation shell: Titlebar, Selectionbar, Statusbar and MenuDock — 2026-12-02

## Scope and evidence

This pass inspects the recovered `ivi/common/id8/widget/` PBW corpus from artifact `mgu22-global-id8` (653 common-widget PBWs). It focuses on the navigation/shell graph rather than climate-specific behaviour. The observations below are derived from decoded printable strings, widget type identifiers, parameter names, import names and composition references in the named PBWs. They establish structural contracts, not a complete runtime execution trace or pixel-perfect geometry.

Files inspected:
- `LT_Titlebar.pbw`
- `TitlebarSharedProxy.pbw`
- `ImportTitlebarSlot.pbw`
- `ImportTitlebarOverwrite.pbw`
- `LT_State_SelectionBar.pbw`
- `LT_List_SelectionBar.pbw`
- `LT_Button_SelectionBar.pbw`
- `SelectionbarBackgroundSharedProxy.pbw`
- `SelectionbarBackAreaSharedProxy.pbw`
- `LT_State_Statusbar.pbw`
- `StatusbarAreaSharedProxy.pbw`
- `LT_State_MenuDock.pbw`
- `LT_Button_MenuDock.pbw`
- `system_constants.pbconst`

## 1. Titlebar is a redirected shared region

`TitlebarSharedProxy.pbw` defines a proxy/shared pair:
- proxy type: `eWidgetType_TitlebarProxy`;
- shared-widget name: `TitlebarRedirection`;
- shared type: `eWidgetType_TitlebarShared`;
- shared child region: `TitlebarArea` / `eWidgetType_TitlebarArea`.

The proxy contract carries more than visibility. Its parameter surface includes:
- `ChildWidgetVisible`, `WidgetDescriptionList`, `ContainerActive`, `Opacity`;
- focus/stack context: `NoStackConsumerFocused`, `StackConsumer`, `TabletFocused`, `DistanceToFocus`, `LeafMode`;
- composition context: `FunctionbarChild`, `HasFunctionListChild`, `HasSelectionAsParent`, `Parent_ChildSortOrderRank`;
- tablet transition context: `TabletAnimationState`, `TabletAnimationValue`;
- override controls: `ActivateTitlebarProxyCustomOverride`, `IgnoreXParamTitlebarOverride`.

The import module `ImportTitlebarSlot.pbw` exposes the app-facing `Titlebar` slot and forwards state such as container active, tablet focused, visible/content visible, distance to focus, leaf mode, stack consumer, function-list/selection-parent flags and child sort rank. This is strong structural evidence that app widgets are inserted into a global titlebar slot through a shared proxy, with the shell retaining control over focus, visibility and ordering.

`ImportTitlebarOverwrite.pbw` is a separate conditional override path. It references `TitlebarOverwriteCondition`, `TitlebarOverwriteExchangeTrigger`, `TitlebarOverwriteHiddenExchangeTrigger`, `TitlebarOverwriteRemovedExchangeTrigger` and `xParam_TitlebarOverrideActive`. Do not collapse this into the normal slot path: it is a distinct override mechanism.

The concrete `LT_Titlebar.pbw` is comparatively small. It instantiates `LT_Titlebar_Regular`, uses `LT_TextClass_Title`, and binds title text plus four layout margins (left/right/top/bottom) through named geometry tokens. Its text is arranged in horizontal and vertical layouts and exposes list-entry bindings. Exact margin values are not in this PBW.

## 2. Selectionbar is a composite state, not one monolithic widget

`LT_State_SelectionBar.pbw` composes:
- a `eWidgetType_TabletCursor` root;
- `LT_List_SelectionBar` as its list;
- `SelectionBarBackgroundShared` through a `eWidgetType_SelectionBarBackgroundShared` shared reference;
- `SelectionBarBackArea` through a `eWidgetType_SelectionBarBackAreaShared` shared reference;
- a left statusbar/back arrow child and visibility/animation controls.

The state exposes list/content visibility and opacity, tablet content opacity, focus distance, cursor type, leaf mode, function-list presence, left/right shift capability, cursor composition direction and limited-shadow-area data. It also computes arrow positions and touch allowance using named tokens such as `Global_BackAreaWidth`, `Global_StatusbarHeight`, `Global_ClimateAreaHeight`, `Global_Selectionbar_StatusbarBackAreaPosZ` and `MenuNavigationArrow_DefaultLeftBorderOffset`. These token names establish dependency points, but the numeric values are not present in the inspected PBWs.

The list PBW `LT_List_SelectionBar.pbw` uses a scrollbar-free regular list and switches layout parameters by visible element count. It contains distinct top-margin tokens for one through five elements, spacing tokens for two through five elements, a five-element height token, a general element-height token, a separator template and cursor offset. This indicates adaptive vertical layout rather than a fixed single-row list.

`LT_Button_SelectionBar.pbw` uses `eWidgetType_BasicButtonSelectionbar`, the `LT_TextClass_Selectionbar_Primary` text class, an icon with `LT_IconClass_Standard`, and optional OnOffSwitch content. It adapts max text lines and icon top margin for the five-element layout, uses a preferred-size script and text-child preferred-size callback, and binds list-entry/scroll-content animation interfaces. Its switch variant uses the OnOffSwitch render pass and selected state.

### Selectionbar shared background and back area

`SelectionbarBackgroundSharedProxy.pbw` defines proxy/shared types for `SelectionBarBackground`. The shared implementation uses a background asset:
`deliveries/panel/id8_panel_selectionbar`.
It binds opacity, tablet focus, container active, widget height, corner size, navigation transparency and multiple usage modes (including list, navigation, video player, player, transparent and menubar left/right). There are explicit override inputs for background panel and opacity when not focused. This is evidence that panel appearance is a shared service with contextual variants, not a hard-coded part of each selection list.

`SelectionbarBackAreaSharedProxy.pbw` is a smaller proxy/shared contract for `SelectionBarBackArea`, with `BackAreaMode`, proxy activation and On/Off signals. It is separate from the background panel and can therefore change independently.

## 3. Statusbar separates its global container from redirected content

`LT_State_Statusbar.pbw` creates a tablet-cursor state with:
- `PanelBackgroundStatusbar` using panel type `statusbar`;
- a redirected status area;
- separate Home and Time regions;
- a titlebar shared region;
- tablet shadow and render-pass imports;
- projected-mode and statusbar-specific imports.

Its layout graph names separate statusbar base, alignment, background/horizontal, panel positioning, actual bar elements, Home positioning, bar sizing and Time sizing layouts. Geometry depends on `Global_StatusbarHeight`, `Global_Statusbar_HomeIconWidth`, `Global_Statusbar_PanelCorner_Width`, `Global_Toolbelt_DrawFlap_Width` and `ProjectedMode_StatusbarWidth`. The state also tracks panel width adjustment, shadow visibility/area, statusbar mode, projected mode, time visibility, menu-left and LHD steering configuration.

`StatusbarAreaSharedProxy.pbw` defines a redirection/proxy/shared chain around `StatusArea` and `StatusbarRedirection`. Its contract includes visibility, child visibility, opacity, container active, widget-description list, proxy activation and `ShowAsProjectedMode`. The shared status area uses a horizontal scroll-area widget and layout-orientation/LHD inputs. This indicates that the shell owns the statusbar frame while applications contribute redirected status-area content subject to projected-mode and visibility state.

## 4. MenuDock is a controller-aware tablet bar

`LT_State_MenuDock.pbw` is another tablet-cursor state. Its main child is a `eWidgetType_MenuDockBar` with horizontal scroll-area behaviour. It includes:
- controller-enabled state and down-shift blocking;
- tablet focus and opacity/content-opacity state;
- down-arrow visibility/orientation/touch controls;
- climate-bar menu-dock background custom proxy;
- widget-size, target/current tablet rotation and position;
- limited-shadow-area computation;
- left/right shift blocking and focus-in-menu-dock signals;
- imports for tablet basics, touch area, render passes, long-press handling, shadow, standard tablet animation and swipe-up-to-close-toolbelt behaviour.

The bar's background line has independent visibility/opacity and controller-enabled animation. Additional animation tokens control the grey-line fade and container-active transition. This is a hybrid navigation/input surface: it responds to touch gestures and controller focus/shift state, not merely a static strip of app icons.

`LT_Button_MenuDock.pbw` uses `LT_IconClass_Dynamic`, external colour binding, a cursor-line asset:
`deliveries/cursor/id8_cursor_menudock_cursorline`,
and separate focused/pressed/active/opacity states. Icon size changes between reduced and enlarged focus sizes. The button also has explicit width, side margins, top/bottom margins, cursor-line height/position and list-entry bindings. This provides a concrete example of focus-driven icon geometry and feedback.

## 5. Typography token resolution remains incomplete

The navigation PBWs refer to tokens such as:
- `Global_LineHeight_SelectionBar`;
- `Global_FontSize_StandardSmall`;
- `Global_LineHeight_StandardSmall`;
- `Global_BaseLineOffset_StandardSmall`;
- `Global_LineCursorOffset_StandardSmall`;
- `Titlebar_HoriMargin_BorderToText`, `Titlebar_HoriMargin_TextToBorder`;
- `Titlebar_VertMargin_TopToText`, `Titlebar_VertMargin_TextToBottom`.

The four StandardSmall typography tokens are referenced by `ImportCustomTextclass.pbw` and multiple widgets, but are not defined in the extracted `system_constants.pbconst`. Searching the recovered package finds the tokens in import/widget PBWs, not a corresponding numeric definition. The base/general font registry or another resource package is therefore still missing from this artifact or uses a different registry format. No numeric font sizes, font family, weight or line-height values should be inferred from these symbolic references.

## 6. What this establishes about ID8 shell architecture

The inspected navigation graph supports the following model:
1. State widgets assemble the screen-level navigation scene (Selectionbar, Statusbar, MenuDock).
2. Shared proxies route app-owned child content into stable shell regions (Titlebar, Statusbar, Selectionbar background/back area).
3. Reusable panel, arrow, icon, text-class, shadow and touch/animation imports provide visual and interaction primitives.
4. Runtime state is explicit: visibility, opacity, focus, tablet focus, distance to focus, container active, projected mode, controller availability, list count and animation state.
5. Layout is token-driven and adaptive; PBW names expose geometry dependencies, but this pass does not resolve every token to a numeric value.

This architecture is consistent with the previously recovered four-layer model (OAP application graph, PBW shared library, visual resource graph and runtime interaction/state).

## Confidence boundaries

- **High confidence:** named widget types, imports, parameter names, shared-widget names, asset paths and explicit composition references in the inspected PBWs.
- **Medium confidence:** architectural interpretation of proxy redirection and state composition; it follows the explicit proxy/shared widget graph but still needs runtime trace confirmation.
- **Unresolved:** exact numeric geometry tokens, actual titlebar/statusbar layout dimensions, focus transition timing for these specific navigation states, complete OAP app-to-slot assignments, font files/families and exact colour values.

## Next investigation

1. Trace the app-level OAP/container assignments that instantiate `ImportTitlebarSlot`, `ImportTitlebarOverwrite`, statusbar and selectionbar proxies.
2. Resolve geometry tokens from all available constant/variant registries and search the complete package for omitted global registries.
3. Join the Selectionbar and MenuDock cursor/panel asset IDs to widgetasset and RAMSES resources; export the actual panel/cursor textures and inspect their alpha channels.
4. Decode the remaining Titlebar/Selectionbar/Statusbar text-class and animation imports, then compare their state inputs and transition curves.
5. Build a machine-readable navigation component graph with nodes, imports, shared-widget names, asset paths and parameter dependencies.
