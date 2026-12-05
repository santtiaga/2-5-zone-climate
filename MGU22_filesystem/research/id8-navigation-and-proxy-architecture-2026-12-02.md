# MGU22 / ID8 navigation chrome and proxy architecture — pass 03 (2026-12-02)

## Source

Decoded directly from the nested `mgu22-global-id8.zip` contained in `mgu22-id8-all-applet-pbas.zip`. All files below are in `ivi/common/id8/widget/`. Findings are based on PBW payload decoding; names and references are observed, while runtime contracts remain subject to applet-level validation.

## Titlebar proxy: redirection and shared slot

### `TitlebarSharedProxy.pbw` (2,882 bytes)

Observed types and identifiers:
- `eWidgetType_TitlebarProxy`, `eWidgetType_Proxy`
- `eParam_SharedWidgetName`, `TitlebarRedirection`
- `eParam_ChildWidgetVisible`, `eParam_WidgetDescriptionList`
- `eParam_ContainerActive`, `eParam_NoStackConsumerFocused`, `eParam_StackConsumer`, `eParam_TabletFocused`
- `eParam_FunctionbarChild`, `eParam_HasFunctionListChild`, `eParam_HasSelectionAsParent`
- `Parent_ChildSortOrderRank`, `eParam_Opacity`, `eParam_LeafMode`
- `ProxyStateFocused`, `eParam_TabletAnimationState`, `eParam_TabletAnimationValue`, `eParam_FixedSizeElements`
- `eParam_DistanceToFocus`, `eParam_ActivateTitlebarProxyCustomOverride`, `eParam_IgnoreXParamTitlebarOverride`, `eParam_ProxyWidgetActive`, `eParam_Visible`
- shared child: `eWidgetType_TitlebarShared`, `eWidgetType_Shared`, `TitlebarArea`, `eWidgetType_TitlebarArea`, `Title`, `eWidgetType_StaticArea`, `Layout_1`, `eLayoutElementTemplate_Default`, `eLayoutElementTemplate_Separator`

### `ImportTitlebarSlot.pbw` (1,100 bytes)

Observed:
- imports `Titlebar` as `eWidgetType_TitlebarProxy`
- forwards `eParam_ContainerActive`, `eParam_TabletFocused`, `eParam_Visible`, `eParam_ContentVisible`, `eParam_DistanceToFocus`, `eParam_LeafMode`, `ProxyStateFocused`
- exposes `TitlebarFixedSizeElements`, `eParam_ActivateTitlebarProxyCustomOverride`, `Entrypoint_ContentArea`, `eParam_StackConsumer`, `eParam_HasFunctionListChild`, `eParam_HasSelectionAsParent`, `Parent_ChildSortOrderRank`, `eParam_ChildSortOrderRank`, `eParam_NoStackConsumerFocused`, `eParam_FixedSizeElements`

### Architecture interpretation

Titlebar is not just an independently placed header. The proxy redirects/hosts a shared titlebar area and forwards navigation-stack/focus/visibility/animation-related state. The slot import is the reusable insertion point. This suggests a screen/app composition contract where a screen declares or fills a titlebar slot while shared chrome handles stack/focus context.

Confirmed relationship: proxy + shared area + import slot are separate reusable PBW definitions. Exact priority rules and all consumers still need applet PBA joins.

## Statusbar state and shared area

### `LT_State_Statusbar.pbw` (6,204 bytes)

Observed composition and state:
- root: `LT_State_Statusbar_Regular`, `eWidgetType_TabletCursor`
- panel: `PanelBackground`, `eWidgetType_PanelBackgroundStatusbar`, `eParam_PanelType`, `PanelVisible`, `PanelWidthAdjustment`, `ShadowVisible`
- shared/title relationship: `TitlebarShared`
- status area: `Bar`, `eWidgetType_StatusbarAreaRedirection`
- time: `Time`, `StatusBarShowTime`, `SizePolicy_Time`, `TimePreferredSizeScript`, `TimeSize_Layout`
- state: `eParam_Opacity`, `eParam_TabletContentOpacity`, `eParam_ContainerActive`, `eParam_Visible`, `eParam_ContainerActiveTarget`, `ShowAsProjectedMode`
- geometry/layout: `eParam_WidgetSize`, `eParam_WidgetWidth`, `eParam_WidgetHeight`, `eParam_LayoutOrientation`, `PanelSize`, `PanelPosition`, `Global_StatusbarHeight`, `ProjectedMode_StatusbarHeight`, `MainScene_Height`, `Global_ClimateAreaHeight`
- shadow: `eParam_ShadowArea_Position`, `eParam_ShadowArea_Size`, `eParam_LimitedShadowArea`, `ShadowArea`, `computeShadowArea`, `Entrypoint_TabletShadow`
- responsive scripts: `triggerStatusbarLayout`, `BarPreferredSizeScript`, `hmi_getChildLayoutPreferredSize`, `UpdateDrawerFlapX`
- imports: `ImportTabletBasic`, `ImportTabletRenderPasses`, `ImportShadow`, `ImportTabletAnimationStandard`, `ImportProjectedModeFadingAnimation`, `ImportStatusbarBasic`

### `StatusbarAreaSharedProxy.pbw` (2,033 bytes)

Observed:
- redirection: `eWidgetType_StatusbarAreaRedirection`, `StatusArea`
- proxy/shared: `eWidgetType_StatusbarAreaProxy`, `eWidgetType_StatusbarAreaShared`, `eWidgetType_Proxy`, `eWidgetType_Shared`
- `eParam_Visible`, `ShowAsProjectedMode`, `StatusAreaRedirected`, `eParam_ProxyWidgetActive`, `eParam_Opacity`, `eParam_ContainerActive`, `eParam_WidgetDescriptionList`, `eParam_SharedWidgetName`, `StatusbarRedirection`
- content: `eWidgetType_ScrollAreaHorizontalWithoutScrollbar`, `LayoutOrientation`, `Statusbar_InfoArea_Spacing`, `IconClass_Status_Width`

### Interpretation

The statusbar is a stateful panel with separate status-area redirection, time element, layout sizing and shadow/render-pass support. Its height can be influenced by projected mode and global scene/climate dimensions. It therefore participates in global screen geometry rather than being a static top strip. The status-area proxy is a distinct mechanism from the titlebar proxy.

## Selectionbar: list, background, back area, cursor and navigation signals

### `LT_State_SelectionBar.pbw` (6,028 bytes)

Observed:
- root: `LT_State_SelectionBar`, `eWidgetType_TabletCursor`
- list: `List`, `LT_List_SelectionBar`
- background shared: `BGPanel`, `eWidgetType_SelectionBarBackgroundShared`, `BGPanelMode`
- back-area shared: `BackAreaShared`, `eWidgetType_SelectionBarBackAreaShared`
- back arrow: `StatusbarBackArrowLeft`, `eWidgetType_Arrow`, `eParam_Orientation`, `eParam_AllowTouch`, `IsStatusbarBackArrowLeft`, `StatusbarBackArrowLeftVisible`
- visibility/opacity: `eParam_Visible`, `eParam_ContentVisible`, `eParam_Opacity`, `eParam_TabletContentOpacity`, `eParam_ContentVisibleTarget`, `ContentVisible`
- navigation: `eParam_CursorType`, `eParam_LeafMode`, `eParam_HasFunctionListChild`, `eParam_RightShiftPossible`, `eParam_LeftShiftPossible`, `eParam_CursorCompositionFromRight`, `eParam_ActivePathDepth`, `eParam_DistanceToFocus`, `eParam_TabletFocused`
- back-area mode/signals: `BackAreaMode`, `BackAreaOn`, `BackAreaOff`, `eSignal_BackAreaOn`, `eSignal_BackAreaOff`
- geometry: `Global_BackAreaWidth`, `Global_StatusbarHeight`, `Global_ClimateAreaHeight`, `eParam_MenuWidth`, `eParam_MenuHeight`, `ArrowRightOffset`, `ArrowRightBorderOffset`, `ArrowLeftOffset`, `ArrowLeftBorderOffset`, `ArrowLeftWidth`, `StatusbarBackArrowLeftPosition`, `StatusbarBackArrowLeftSize`
- render/scene entry points: `Entrypoint_BackgroundStatic`, `Entrypoint_BackgroundDynamic`, `Entrypoint_Cursor`, `Entrypoint_TabletShadow`, `Entrypoint_ContentArea`, `Entrypoint_ContentAreaStatic`, `Entrypoint_ForegroundStatic`, `Entrypoint_ForegroundDynamic`
- scene state: `TabletCurrentRotation`, `TabletCurrentPosition`, `TabletTargetPosition`, `TabletTargetRotation`, `eParam_WidgetSize`, `eParam_WidgetDepth`, `touchPos`, `touchSize`, `panelBGRenderPass`
- animation/imports: `AllowAnimation`, `ExternalLeftArrowAnimation`, `ImportTabletBasic`, `ImportTouchArea`, `ImportArrow`, `ImportCursor`, `ImportForegroundElements`, `ImportTabletRenderPasses`, `ImportContainerLongpressHandling`, `ImportShadow`

### `LT_List_SelectionBar.pbw` and `LT_Button_SelectionBar.pbw`

- list base: `LT_List_Regular_WithoutScrollbar`
- list templates: `eLayoutElementTemplate_Default`, `eLayoutElementTemplate_Separator`
- cursor offset: `SelectionBarCursorOffset`, `eParam_TargetXOffset`
- list animation: `ContentAnimation_ContentOffsetStart_VerticalLists`
- button text class: `LT_TextClass_Selectionbar_Primary`
- text/layout: `eParam_Text`, `eParam_MaxLines`, `eParam_TextAlignment`, `Layout_Vertical`, `Layout_Content_Horizontal`
- geometry: visible-element-count-driven icon top margins and left/right margins
- switch option: `LT_Button_SelectionBar_OnOffSwitch`, `eWidgetType_OnOffSwitch`, `eParam_Selected`
- imports: `ImportAnimationClass_ScrollAreaContent_VerticalList`, `BasicClickInputHandling`, `ImportTextClass_ColorAsExternal_Selectionbar_Primary`, `ImportTextClass_Color_Selectionbar_Primary`

### Selectionbar proxy families

- `SelectionbarBackAreaSharedProxy.pbw`: shared `SelectionBarBackArea`, `BackAreaMode`, and `BackAreaTrigger` with `eSignal_BackAreaOn/Off`.
- `SelectionbarBackgroundSharedProxy.pbw`: shared `SelectionBarBackground`, background override/opacity controls, `BGPanel`, and asset delivery `deliveries/panel/id8_panel_selectionbar`; it binds closed-selection width, panel height, corner size, navigation transparency, shadow and tablet-focus state.

### Interpretation

Selectionbar is a multi-part navigation surface: list + selected entry + background panel + back-area/arrow + cursor + shadow/foreground layers. It exposes left/right shift capability and active-path depth, indicating it is aware of navigation hierarchy. Its panel is backed by a dedicated texture/mesh delivery. This is a strong candidate for a reusable app-level navigation pattern, but individual applet usage still needs to be mapped.

## Toolbelt: separate global drawer subsystem

### `BasicToolbelt.pbw` (12,952 bytes)

Observed identifiers include:
- drawer flap: `DrawerFlapClosed`, `eWidgetType_DrawerFlap`, `DrawerFlapOpened`, `eWidgetType_DrawerFlapOpened`
- open/close state: `ToolBeltOpen`, `ToolBeltOpen_Internal`, `DrawerFlapVisible`, `ArrowVisible`, `eSignal_CloseToolBelt`
- drag/pan: `DragArea`, `TouchArea`, `eParam_TouchInputGlobalDragOffset`, `eParam_TouchInputDown`, `PanActive`, `PanOffset`, `PanOffsetStart`, `PanOffsetValue`, `PanOffsetDirection`, `PanOffsetDelta`, `PanOffsetCurrentOpen`, `PanOffsetCurrentClose`
- animation: `AnimationRunning`, `ActiveAnimation`, `ActiveDuration`, `ActiveTarget`, `AnimationStartOffset`, `ActiveAnimationComposite`, `AnimationValue`, `Animation`, `CalculateActiveDuration`, `PanSetStart`, `PanSetValue`, `PanChangeDirection`
- opacity/visibility: `eParam_Opacity`, `eParam_TabletContentOpacity`, `eParam_DrawerFlapClosedOpacity`, `eParam_DrawerFlapOpenedOpacity`, `eParam_ContentVisible`, `eParam_ContainerActive`, `eParam_PanelVisible`, `BackgroundOverlayOpacity`
- geometry: content width/height/position/size, flap width/height/size/extension/touch size, global statusbar height and panel corner width
- render entrypoints: background overlay/dynamic, cursor, tablet shadow, content area, foreground dynamic

### `LT_State_Toolbelt.pbw` and `LT_List_Toolbelt.pbw`

- categories: Recommendations, System, Shortcuts
- child lists: `LT_List_ToolbeltRecommendations`, `LT_List_ToolbeltSystem`, `LT_Matrix_ToolbeltShortcuts`
- layout parameters for margins, vertical sizes, shortcut button sizes and compact mode
- signals: `eSignal_ShortcutsLong`, `eSignal_ShortcutsShort`

### Scope decision

Toolbelt is a well-defined drawer/pan subsystem, but its category names and applet-level PBA provenance tie it to the global toolbelt/start-menu environment. Preserve it in the architecture inventory as a separate global-chrome subsystem. Do not copy its Recommendations/System/Shortcuts composition into embedded settings apps unless an embedded-app PBA explicitly references it.

## Confirmed architectural relationships

1. **Proxy/shared/slot pattern:** titlebar and statusbar each have proxy redirection and shared-area definitions. Titlebar additionally has an explicit import slot.
2. **Stateful shell:** visibility, opacity, focus, container activation, content visibility and projected-mode flags recur across the shell widgets.
3. **Geometry is parameter-driven:** global statusbar height, climate area height, menu widths/heights, panel sizes and preferred-size scripts are exposed as parameters rather than baked into one fixed image.
4. **Scene/render composition:** selectionbar and statusbar expose multiple entrypoints and separate shadow/background/foreground/cursor layers.
5. **Navigation hierarchy is explicit:** selectionbar exposes active path depth, left/right shift capability, leaf mode and function-list child flags.
6. **Toolbelt is structurally different:** it is a draggable drawer with flap, pan and duration/animation parameters; keep separate from embedded-app page navigation.

## Candidate inventory additions

| Candidate | Relevance | Confidence | Evidence |
|---|---|---|---|
| TitlebarSharedProxy + ImportTitlebarSlot | high-value | high | Decoded PBW strings and shared/titlebar redirection contract |
| LT_State_Statusbar + StatusbarAreaSharedProxy | candidate | high | Decoded state composition, sizing, shadow and status-area proxy |
| LT_State_SelectionBar + selectionbar list/background/back-area proxies | high-value | high | Decoded list/panel/back-area/cursor/arrow/scene relationships |
| Selectionbar left/right shift and active-path model | high-value | high | Exact state/parameter identifiers in PBW |
| BasicToolbelt drawer/pan animation | candidate (global chrome only) | high | Decoded drag/pan/flap/duration/entrypoint identifiers |
| Toolbelt Recommendations/System/Shortcuts categories | rejected for embedded-app reuse pending evidence | high | Present in toolbelt state; no embedded-app use established |

## Next pass

1. Join titlebar/statusbar/selectionbar proxy imports to actual embedded-app PBA consumers.
2. Decode numeric defaults for panel widths/heights, global sizing, corner size, animation duration and curve controls.
3. Inspect the panel delivery scene/PBX and material attributes to resolve selectionbar texture composition.
4. Determine whether rear climate, vehicle settings, My Modes and interior-light applets use these same shared navigation primitives or applet-specific substitutes.
5. Add exact consumer references and visual previews to the cumulative component/asset inventory.
