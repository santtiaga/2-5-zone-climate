# MGU22 application UI: MediaPlayer, Efficiency and shared page composition — 2026-12-02

## Scope

This pass continues the internal application-screen investigation. Start Menu launcher tiles, launcher card styling, Toolbelt and MenuDock are not used as visual references. The inspected sources are common ID8 widget PBWs recovered from the global ID8 extraction package. Parent applet PBAs are being added to the extraction workflow so instance-level asset IDs and overrides can be resolved in a subsequent pass.

## Sources and method

Inspected the following exact common widget PBWs from `ivi/common/id8/widget/`:

- `LT_State_MediaPlayer.pbw`
- `LT_Table_Efficiency.pbw`
- `LT_Table_Equalizer.pbw`
- `LT_Table_SeatSettings.pbw`
- `LT_Button_1Row.pbw`
- `LT_Button_2Row.pbw`
- `LT_List_Regular.pbw`
- `BasicFullscreen.pbw`
- `BasicOverlay.pbw`
- `BasicPopup.pbw`
- `PanelBackground.pbw`
- `StageBackground.pbw`

PBW length-delimited records were recursively traversed as protobuf wire data. Text tokens, child names, parameter names, import names and asset references were collected. Unknown field numbers are not assigned undocumented semantics.

## Findings

### 1. MediaPlayer is a distinct application-page archetype

`LT_State_MediaPlayer` declares a `eWidgetType_PlayerBasic` state with several sibling content regions and state-specific controls:

- `List` is an instance of `LT_List_Regular`, with vertical scroll-area fade/visible-area parameters.
- `Video` is a `eWidgetType_VideoWidgetArea` with `VideoDisplayMode`.
- `MetaInfo` is a separate `eWidgetType_StaticArea`.
- `Player` and `VideoPlayer` appear as separate proxy/content identities.
- `SelectionBarBackgroundCustomProxy` uses `eWidgetType_SelectionBarBackgroundProxy` and an `OverridingBGPanel` input.
- The state has `VideoWithList`, `NavigationTransparency`, `PanelVisible`, `PanelSize`, `DistanceToFocus`, left/right arrow visibility and shift-possible state.
- Its page composition has distinct `Entrypoint_ContentAreaStatic` and `Entrypoint_ContentArea` branches. The static branch includes `ContentArea_Horizontal`, `Media_MetaInfo_MarginLeft` and `Media_Player_MetaInfo_Width`; the dynamic content branch includes `MainScene_Width`, `MainScene_Height`, `Bar_Layout` and `ListScroll_Horizontal`.

This is not a generic list with a decorative header: the player, metadata, video, selection background and list are separate semantic regions. It provides a useful contrast with settings-style pages.

### 2. Efficiency page exposes a specialized data-visualization widget

`LT_Table_Efficiency` is a composite page with:

- `TextEnergyFlow` and `TextEnergyFlowSecondary` text-class children, using `LT_TextClass_Highlight_Mid` and `LT_TextClass_List_Info`.
- Three independent metric groups: `Forecast`, `Speed` and `Acceleration`. Each has visibility, icon, text, rating and win/lose animation inputs.
- A VEM state/icon group (`VEMIcon`, `VemActive_Icon`, `VemActive_Visible`) and a separately positioned graphic.
- A `RatingSlider` asset instance, with the referenced asset path `CRAdeliveries/slider/consumptioninfoslider/id8_consumptioninfoslider`.
- The slider interface exposes `Progress`, `ProgressGrip`, `GripVisible`, `Reflection`, `Coasting`, `Opacity`, `Highlight`, `sliderAnimation`, `BEVmode` and `Stripline`. Win/lose animations are independently triggered.
- Layout branches include `Vertical_Table`, `Vertical_EnergyFlow_Text`, `Vertical_EnergyFlow_LowerText`, `Vertical_Efficiency_Sliders`, `Vertical_TextAndSlider` and `Static_Slider`.
- The page uses dedicated top/bottom/left/right margins, text-to-slider spacing, header-to-subheader spacing, icon-to-slider spacing and content-width tokens.

This is strong evidence that the ID8 application design system includes purpose-built visualization assets with layered progress, grip, reflection, coasting and highlight states—not just standard list controls. The exact visual output still depends on the referenced asset package and its scene/effect resources.

### 3. Equalizer: the parent table points to a dedicated interactive graphic

The earlier Equalizer pass established nine independent slider values and nine label text children. This pass resolves additional detail in the same PBW:

- A separate asset child named `EqualizerAsset` is an `eWidgetType_Asset`.
- Its asset reference string is `$R"deliveries/Equalizer/id8_Equalizer`.
- The asset exposes `BassRange`, `Level01`…`Level07`, `TrebleRange`, `CursorMotion`, `IsPressed` and `Scale`.
- It also exposes touch input position X/Y, drag offset Y, touch device and touch event parameters, plus min/max values.
- Named script/function tokens include `calculateSliderCurrentValueByTouch`, `calculateZBETouchValueOffset`, `TouchInputToggleEditScript` and `BasicClickInputHandling`.
- Controller navigation has explicit left/right key handling and `scrollLeft` / `scrollRight` signals. Touch interaction has separate start-edit, end-edit and change-value signals.

The equalizer is therefore a compound widget: the nine textual channel labels and their numeric values are not the complete rendering. A dedicated asset supplies the graphic and interaction model, while the parent table provides channel labels, values, offsets and focus state. The asset package itself was not present in the current extracted package, so its mesh and shaders remain to be recovered.

### 4. SeatSettings remains a separate spatial interaction archetype

The SeatSettings table still establishes two seat asset children (`DriverSeat` and `CoDriverSeat`), independent LHD mirroring and co-driver visibility, focus-point state, and a separate empty touch-area child for seat switching. Unlike Equalizer, the PBW does not expose a literal asset path for the seat children. The parent seat applet PBAs are now targeted by the expanded extraction workflow; their actual bindings are pending artifact completion.

### 5. Row and list wrappers: imported composition is now visible

The 1Row/2Row wrappers are not self-contained drawings. Their import lists identify the implementation dependencies:

- `LT_Button_1Row` imports the primary list text classes, vertical-list scroll-content animation/bindings and `BasicClickInputHandling`. Dropdown variants also import the value-list/dropdown controller handlers. Other variants include centered icon/text layout, optional graphic/icon and dynamic min/max line inputs.
- `LT_Button_2Row` imports primary and secondary list text classes, optional icon/graphic, vertical-list scroll-content animation/bindings and `BasicClickInputHandling`.
- `LT_List_Regular` exposes the vertical scroll-area implementation, scrollbar offsets, content top/bottom margins, raster, spacing, minimum button height, stripline height, drag/drop and overdrag inputs.

The same PBW also contains an explicitly named `LT_List_Startmenu` / `StartmenuLayout` branch with MainMenuBar-specific spacing and cursor offsets. That branch is a launcher-specific variant and must not be used to infer application-page list styling. The common regular-list behavior is separable from that launcher-specific layout.

### 6. Page shell and popup composition: distinguish app overlays from launcher panels

The shared page-level PBWs expose structural contracts:

- `BasicFullscreen` is an `eWidgetType_FullScreenBasic` composition with separate static/dynamic background, cursor, tablet shadow, content-area and foreground-dynamic entrypoints.
- `BasicOverlay` is an `eWidgetType_OverlayBasic` composition. It exposes panel size policy/type, panel corner-size token, preferred content size, position and tablet-target state.
- `BasicPopup` exposes background-overlay visibility, content visibility, touch intersection, popup positioning (`Left`, `Center`, `Right`), panel type/size policy, arrow position/size, focus distance and explicit removal-from-scene-graph state. Its imports include popup panels and background-overlay composition.
- `PanelBackground` is a reusable panel asset composition with independent opacity, composition, active state, width/height adjustments, left/right corner visibility, shadow visibility/strength/width, selection shadows, navigation transparency, second-level width, edge-only mode and background opacity. Its asset variants include several launcher contexts as well as popup/overlay/functionbar/selectionbar contexts; those variants must be classified before reuse.
- `StageBackground` includes MainMenu/Home/Tablestack/List/Standard/Player and dimmed/wireframe modes. Because it explicitly spans stage and launcher states, it is not sufficient evidence for the internal app-page background treatment.

The important design conclusion is that an application page, a popup overlay and a generic panel are different layers. A reconstruction should not draw a single rounded rectangle behind every page and assume it is the OEM panel system.

## Cross-page design-system conclusions

Across MediaPlayer, Efficiency, Equalizer and SeatSettings, the same architectural pattern recurs:

1. The page is composed from semantic child regions rather than one flat canvas.
2. Text roles are represented by dedicated text-class children.
3. Focus, selected, pressed, visible, opened, enabled and opacity states are independent inputs.
4. Specialized visualizations are supplied by asset children with their own value, touch and animation interfaces.
5. Layout is token/branch driven. Token names are discoverable, but exact resolved values and final pixel dimensions still require parent PBA bindings and registry joins.
6. Popup/background overlays are structurally distinct from the page content and from generic panel assets.
7. Launcher-specific list variants exist beside common list widgets; they must be excluded when deriving the app-page style.

## Extraction follow-up

The extraction workflow was expanded in commit `566b01ec7186bc45075f32579571bf93b0c7c121` to pull selected parent PBAs for Equalizer, seat pages, Efficiency/MyModes, LiveCar and Media. The corresponding Actions run was queued when this report was written; no PBA decode or app-level asset-ID join is claimed until that artifact completes and is inspected.

## Limits and next steps

- No runtime screenshot was used; no pixel-exact colour, font size, absolute row height or screen coordinate is asserted.
- The exact Equalizer and Efficiency asset meshes/effects/shaders are not in the currently recovered asset subset.
- Parent PBA child-instance overrides, asset IDs and page entrypoint bindings remain pending the expanded extraction.
- Next: decode the selected parent PBAs; resolve seat and Equalizer AssetIds; recover the Equalizer and consumption-info slider asset packages; compare the resulting page-level contracts against the actual applet instance data.


## Follow-up correction — MediaPlayer parent instances resolved (2026-12-02)

The complete applet-PBA census subsequently identified 13 actual `LT_State_MediaPlayer` root instances across Connected Devices, PADI, Radio, SiriusXM and TV. The parent-instance join is no longer open. The richest ConnectedDevices instance contains Titlebar, List, MetaInfo and Video components; the MediaPlayer list uses dedicated MediaEntry_1Row/2Row children, MetaInfo uses `LT_Table_Media_MetaInfo`, and Video uses `LT_VideoView`. Full component maps and applet variants are documented in [the MediaPlayer parent-PBA report](oem-id8-mediaplayer-parent-pbas-mediaentry-widgets-2026-12-02.md).
