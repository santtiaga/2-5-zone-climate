# Native ID8 application shell: recovered widget contracts (2026-12-02)

## Scope and evidence level

This pass inspects the actual PBW payloads recovered by the successful bounded LFS extraction documented in [the artifact retrieval validation](id8-lfs-artifact-retrieval-validation-2026-12-02.md).

The observations below are literal string-level evidence from the common-widget PBWs. They establish available widget types and parameter vocabulary, but do not by themselves prove runtime ownership, default values, exact animation curves, or screen composition. Those require structured PBW decoding and comparison with applet PBA instances.

## Confirmed common-widget families

### Application stage and panel surfaces

- `StageBackground.pbw` declares `eWidgetType_StageBackground`, shared/proxy and asset children. Its exposed parameter vocabulary includes `eParam_AssetId`, `eParam_WidgetWidth`, `eParam_WidgetHeight`, `eParam_StageSpotBrightness`, `eParam_StageVisible`, and `eParam_StageType`.
- `PanelBackground.pbw` declares `eWidgetType_PanelBackground` and asset children. Its parameter vocabulary includes `eParam_PanelType`, `eParam_CornerSizeZ`, `eParam_CornerLeftVisible`, `eParam_CornerRightVisible`, `eParam_SecondLevelBar_Width`, `eParam_WidgetWidth`, `eParam_WidgetHeight`, `eParam_Opacity`, and `eParam_Composition`.

This confirms that the native shell has explicit reusable stage and panel surface components. Panel corner visibility and second-level-bar width are authored parameters, not merely CSS assumptions.

### Titlebar and statusbar shared interfaces

- `TitlebarSharedProxy.pbw` contains `eWidgetType_TitlebarProxy`, `eWidgetType_TitlebarShared`, `eWidgetType_TitlebarArea`, and `eWidgetType_StaticArea`.
- Its string vocabulary includes `eParam_SharedWidgetName`, `eParam_WidgetDescriptionList`, `eParam_ContainerActive`, `eParam_StackConsumer`, `eParam_FunctionbarChild`, `eParam_HasFunctionListChild`, `eParam_HasSelectionAsParent`, `eParam_LeafMode`, `eParam_FixedSizeElements`, `eParam_TabletAnimationState`, `eParam_TabletAnimationValue`, `eParam_DistanceToFocus`, and `eParam_Opacity`.
- `StatusbarAreaSharedProxy.pbw` declares `eWidgetType_StatusbarArea`, `eWidgetType_StatusbarAreaProxy`, and `eWidgetType_StatusbarAreaShared`, with shared-widget, child-visibility, description-list, container-active and opacity parameters.

The titlebar is therefore a shared/proxy subsystem with explicit navigation/stack-consumer and tablet-animation state inputs. It should not be modelled as a static page heading. The statusbar is likewise a shared area/proxy contract.

### Popup, overlay and fullscreen containers

- `BasicFullscreen.pbw` declares `eWidgetType_FullScreenBasic` and `eWidgetType_TabletCursor`, with `eParam_HasFunctionListChild`.
- `BasicOverlay.pbw` declares `eWidgetType_OverlayBasic` and tablet-cursor content; its parameter vocabulary includes `eParam_PanelSizePolicy`, `eParam_PanelType`, `eParam_PanelCornerSizeZ`, `eParam_ContainerActiveTarget`, and `eParam_DistanceToFocus`.
- `BasicPopup.pbw` contains tablet-cursor, touch-intersection and content-visibility parameters, including `eParam_TouchIntersectable`, `eParam_ContentVisible`, `eParam_ContentVisibleTarget`, `eParam_PanelSizePolicy`, `eParam_PanelType`, `eParam_PanelCornerSizeZ`, `eParam_Visible`, `eParam_TabletFocused`, `eParam_CursorShadowVisible`, and `eParam_DistanceToFocus`.

These containers expose focus, visibility, panel sizing/type and touch-intersection state. The popup/overlay treatment is part of the shared HMI component system.

### Graphic and control primitives

- `GraphicFrame.pbw` declares `eWidgetType_GraphicFrame`, `eWidgetType_FadingGraphicFrame`, `eWidgetType_Asset`, and `eWidgetType_FadingAsset`. Parameters include preferred-size overrides, fit-to-frame, inner graphic position, background colors, loading dimensions/ratios, and fade-in/delay/out values.
- `ShadowGraphic.pbw` declares `eWidgetType_ShadowGraphic` and asset children, with opacity, container-active, scroll-area fade/direction and widget dimensions.
- `OnOffSwitch.pbw` declares `eWidgetType_OnOffSwitch` with enabled/focused/opacity and touch gesture/state/drag-offset parameters.
- `BasicButtonRound.pbw` contains focus, tablet-focus, shadow-enabled and custom-cursor-visible parameters.

This establishes that image frames, fading frames, shadow graphics, round buttons and switches are native reusable components with their own state and layout contracts.

## Practical design implications

1. Keep the application stage, panel background, titlebar proxy and statusbar proxy as separate conceptual layers.
2. Model titlebar and popup focus/visibility as stateful components; avoid flattening them into static decorative elements.
3. Preserve panel type, corner visibility and second-level-bar width as independent inputs when recreating panel geometry.
4. Use GraphicFrame/FadingGraphicFrame for framed and animated artwork, rather than approximating every image transition with a generic CSS opacity.
5. The next evidence pass should decode PBW wire fields and join them to real applet PBA instances to identify parent ownership, actual parameter values, proxy activation and screen-level usage.

## Source corpus

Recovered from workflow artifact `mgu22-minimal-application-ui` (run `46961387710`), under `common-widget/` and `widgetasset/deliveries/`. The artifact includes a complete file manifest and SHA-256 inventory.
