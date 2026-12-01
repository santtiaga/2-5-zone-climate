# Shared ID8 shell widget contracts — PBW component census — 2026-12-02

## Scope correction

The earlier 1,208-file PBW census covers the `id8/` subtree: 1,192 class_default icon/image widgets plus 16 widgetasset PBWs. The separately packaged `ivi/common/id8/widget/` shared library contains another 16 PBW files (18 files total including two PBC registries). Therefore the currently recovered corpus contains 1,224 PBW files across these two roots. The previous report's phrase “all PBW files in the recovered global artifact” should be read as the `id8/` subtree only.

## Shared shell library inventory

Decoded the 16 shared-library PBWs present in the artifact. These files are not app-specific climate widgets; they define shared ID8 shell primitives, overlay/popup composition, button/switch controls, frame/shadow assets and navigation/statusbar proxies.

| Shared PBW | Confirmed widget type / role tokens | Recovered parameters or interfaces |
|---|---|---|
| BasicFullscreen | eWidgetType_FullScreenBasic; eWidgetType_TabletCursor | full-screen shell and tablet cursor composition |
| BasicOverlay | eWidgetType_OverlayBasic; eWidgetType_TabletCursor | PanelSizePolicy, PanelType, PanelCornerSizeZ |
| BasicPopup | BasicPopup; eWidgetType_TabletCursor | BackgroundOverlayVisible, TouchIntersectable, PopupPositioning, PanelSizePolicy, PanelType, PanelCornerSizeZ |
| BasicButtonRound | ButtonAsset; eWidgetType_ReadingLight | Focused, TabletFocused, icon child and LT_IconClass_Standard |
| OnOffSwitch | eWidgetType_OnOffSwitch; eWidgetType_Empty; eWidgetType_Asset | Checked, Enabled, Focused, Opacity, scroll fade/direction, asset ID; SizeX |
| GraphicFrame | eWidgetType_GraphicFrame_LoadingAnim; eWidgetType_GraphicFrame; eWidgetType_Asset | AssetId, Visible, Waiting, OverridePreferredSize, PreferredSize, loading-animation width/height ratios |
| PanelBackground | eWidgetType_PanelBackground; eWidgetType_Asset | Opacity, Composition, ContainerActive, PanelType, CornerSizeZ, corner visibility, width/height adjustment, shadow and navigation transparency controls |
| ShadowGraphic | eWidgetType_ShadowGraphic; eWidgetType_Asset | AssetId, LeftWing/RightWing, offsets, Bottom, Reflection, Opacity, ContainerActive and scroll fade |
| StageBackground | eWidgetType_StageBackground; eWidgetType_Shared; eWidgetType_Asset | SharedWidgetName, StageType, StageVisible, StageSpotBrightness, WidgetWidth/Height and MainMenu/Tablestack states |
| TitlebarSharedProxy | eWidgetType_TitlebarProxy; eWidgetType_Proxy | shared widget name, child visibility, widget description list, container active, focus/stack/tablet animation states, functionbar/selection-parent flags and proxy activation |
| StatusbarAreaSharedProxy | eWidgetType_StatusbarAreaRedirection; eWidgetType_StatusbarArea; eWidgetType_StatusbarAreaProxy | ShowAsProjectedMode, Visible, Opacity, ContainerActive, WidgetDescriptionList, ProxyWidgetActive |
| TouchFeedback | eWidgetType_TouchFeedback | Pressed, Visible, SizeX, SizeZ |

Other shared files in the extraction include `system_constants.pbconst`, `system_colorregistry.pbc`, `variantregistry_ext.pbvar`, `variantregistry_ext_car.pbvar` and `VEHICLE_CARPAINT_colorregistry.pbc`.

## Architecture implications

1. ID8 has explicit shared shell primitives for fullscreen, overlay and popup layers. These are separate PBW widget types, not merely visual skins applied to an application screen.
2. Titlebar and statusbar are provided through shared proxy widgets. The proxy exposes state and child-widget description parameters, implying that app-specific content is routed into stable global shell regions.
3. PanelBackground and ShadowGraphic are independent reusable components with many state/geometry controls. This supports a layered composition model: panel surface, shadow/reflection and application content can be controlled independently.
4. BasicButtonRound and OnOffSwitch expose focus/checked/pressed states and child asset references. OEM control behavior is data-driven rather than just a static icon plus click handler.
5. StageBackground is a shared widget that wraps the Stage asset and exposes global stage state/brightness/size controls. The app shell can therefore request a shared background without duplicating its scene.

## Important boundary

The recovered shared library includes 16 PBW files, not the complete ID8 widget library. The directory inventory lists further common widgets (BasicTile, BasicStartmenuWidget, BasicToolbelt, BasicPositionWidget, DirectTouchButton, Checkbox, Radiobutton, Textflat, ScrollBar, NotificationElement and others), but their PBW payloads were not part of this artifact's LFS include set. No detailed claims about those absent payloads are made here.

## Next steps

1. Extend the temporary extraction workflow to pull the complete `common/id8/widget/*.pbw` library, not just the current 16-file subset.
2. Decode field 4/5 parameter records and field 9/10/13/14/15/16 metadata for shared shell widgets, recovering concrete default values and nested child trees.
3. Join TitlebarSharedProxy and StatusbarAreaSharedProxy widget-description lists to actual app widget descriptors and OAP app declarations.
4. Recover BasicTile/BasicStartmenuWidget/BasicToolbelt/DirectTouchButton and other missing shared controls to map the global navigation/start-menu architecture.

## Confidence

- High: the 16 shared PBW payloads and their visible widget type/parameter/interface tokens are directly parsed from the recovered files.
- Medium: interpretation of titlebar/statusbar proxy as shared shell content routing and of panel/shadow as separable composition layers, supported by explicit proxy and parameter names.
- Not established: complete library coverage, runtime lifecycle/order, proxy resolution algorithm, exact default values for every parameter, or full application navigation graph.