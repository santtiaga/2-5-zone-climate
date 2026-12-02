# ID8 tile, ambient-light and spatial-light widget definitions — pass 07 (2026-12-02)

## Source

Common PBW definitions in `mgu22-global-id8.zip`, under `ivi/common/id8/widget/`. These definitions were inspected after locating their actual PBA consumers in vehicle settings, My Modes, interior lighting and exterior lighting. The strings below are direct PBW payload observations; numeric geometry and final material appearance still require PBX/RES/IDS joins.

## LT_Tile_3DTB — general three-action tile

Source: `LT_Tile_3DTB.pbw` (3,559 bytes).

Confirmed:
- root type: `eWidgetType_BasicTile`
- up to three nested `eWidgetType_TileDirectTouchButton` controls: `DTB1`, `DTB2`, `DTB3`
- per-control properties: `TextPrimary`, `TextSecondary`, `IsValueList`, `Icon`, `IconTextflat`, `Checked`, `SelectionType`, `eParam_Enabled`, `eParam_Visible`, `eParam_InputSubWidgetFocusId`, `ToggleButtonColor`
- tile-level: `IsMasked`, `ProvideFullscreenGraphic`, `GraphicVisible`, `TileDTBType`
- focus/visual layering: `eParam_IgnoreFocusedBefore`, `shadow_content`, per-DTB shadow pass.

This PBW directly explains the repeated DTB1/2/3 field vocabulary found in both interior- and exterior-light PBA screens. The tile is a composite with configurable action count and independent sub-control state. It is not simply a decorative 3D tile.

## LT_Tile_MyModes — mode tile with active/title hierarchy

Source: `LT_Tile_MyModes.pbw` (2,899 bytes).

Confirmed:
- root: `eWidgetType_BasicTile`
- title: `TextTitle` using `LT_TextClass_Widget_Header`
- active line: `TextActive` using `LT_TextClass_Widget_Subhead`
- title color: `UseExternalColor`, `ExternalColor`, `ColorTitle`
- selected/visible states: `eParam_Visible`, `eParam_Selected`
- icon and artwork: `Icon`, `IconVisible`, `Graphic`, `IsFullscreenGraphic`
- `Masterline` shared element
- nested `eWidgetType_TileDirectTouchButton` with TextPrimary/Secondary, Icon, IconTextflat, Checked, SelectionType, Enabled, focus ID and visibility
- layout tokens: `Tile_MyModes_TextToBorder`, `Tile_MyModes_TopToText`, `Tile_MyModes_TextToMasterline`, `Tile_MyModes_MasterlineGap`, `Tile_MyModes_MasterlineHeight`, `Tile_MyModes_IconToBorder`, `Tiles_DTB_Textflat_Width`, `Button_DirectTouch_Size`.

This confirms that My Modes tiles have a distinct semantic typography/layout system and masterline separator, despite reusing the generic BasicTile and DirectTouchButton substrate.

## LT_Button_Labeled_ColorCard — OEM color selection control

Source: `LT_Button_Labeled_ColorCard.pbw` (8,384 bytes).

Confirmed:
- root: `eWidgetType_ColorCard` nested in a text/button composition
- label uses `LT_TextClass_List_Primary_Activated`
- selection state: `eParam_Selected`, `Checked`, `Opacity`
- color inputs: `Color1`, `Color2`, `Color3`, `ColorSet`, `ColorSet01`
- ambient-light width/height tokens: `AmbientLight_ColorCard_Width`, `AmbientLight_ColorCard_Height`
- asset delivery: `deliveries/ColorCard/id8_ColorCard`
- many named color-set bindings, including numbered ambient-light sets, M Sport, M Track, RUEKO sets and MyMode.

This is a reusable color-choice component with label, selected state and up to three color channels. The PBW exposes named ambient-light palette joins, making it a priority for resource-ID and color-registry extraction.

## LT_PreviewTable_AmbientLight — ambient-light preview renderer

Source: `LT_PreviewTable_AmbientLight.pbw` (10,086 bytes).

Confirmed:
- preview asset delivery: `deliveries/ambientColorPreview/id8_AmbientColorPreview`
- color channels: `Color1`–`Color4`
- palette selectors: `ColorSet`, `ColorSetMyMode`, numbered ColorSet bindings and RUEKO variants
- visual controls: `BrightnessBackground`, `BrightnessAccent`, final brightness values, minimum brightness values, `Scale`, `Opacity`, `Composition`
- runtime modifiers: `ReducedWhileDriving`, `TextflatVisible`, `TextVisible`.

This preview is a data-driven rendering widget. It consumes palette/color channels and applies separate background/accent brightness and opacity rules; it is not just a static preview image.

## LT_PreviewTable_Flexlight — flexlight preview widget

Source: `LT_PreviewTable_Flexlight.pbw` (1,049 bytes).

Confirmed fields:
- `Flexlight` / `eWidgetType_Flexlight`
- `Icon`, `eParam_Enabled`, `Size`, `Temperature`, `Brightness`, `BottomReflection`
- geometry: `Flexlight_Width`, `Flexlight_Height`, top margin and `ContentPreviewDefaultLayout`.

This is a specialized preview for a light element with temperature, brightness, size and reflection properties.

## LT_Table_InteriorLight — spatial vehicle preview surface

Source: `LT_Table_InteriorLight.pbw` (680 bytes).

Confirmed:
- asset-backed graphic: `GraphicAsset`, `eWidgetType_Asset`, `eParam_AssetId`
- geometry tokens: `InteriorLight_Graphic_PosX`, `InteriorLight_Graphic_Width`
- dependency on `Global_ClimateAreaHeight`
- render pass: `GraphicAsset_Renderpass`
- content preview layout and list-entry interface/bindings.

This provides the spatial canvas for the spotlight editor. The use of a global climate-area height token indicates that this preview participates in shared screen geometry rather than being positioned entirely in local coordinates.

## LT_Button_Spotlight — position-aware spatial control

Source: `LT_Button_Spotlight.pbw` (3,075 bytes).

Confirmed:
- root: `BasicButtonRound`
- semantic state: `Off`, `LightOn`, `ReadingLight`, `InteriorLightOn`
- position binding: `Position`, `ButtonPositionX`, `ButtonPositionY`
- configuration entries for E2/E3 row, left/right, front/rear and center positions
- position tokens: `SpotLight_Left_PosX`, `SpotLight_Right_PosX`, `SpotLight_Front_PosY`, `SpotLight_Rear_PosY`, three-row variants and center positions
- color/state: `UseExternalColor`, `IconColor`, `Text_White`, `Text_Black`, `Text_Disabled`
- configuration and per-vehicle-layout mapping.

This is a parameter-positioned round control. The PBA provides semantic positions, while the PBW maps them to geometry tokens. This is a useful reusable pattern for a spatial vehicle-layout interface.

## LT_Tile_Slider — vertical slider embedded in a tile

Source: `LT_Tile_Slider.pbw` (4,901 bytes).

Confirmed:
- root: `eWidgetType_BasicTile`
- text slots: `TextValue`, `TextTop`, `TextMiddle`, `TextBottom`
- optional icon touch buttons: `IconTop`, `IconMiddle`, `IconBottom`
- increase/decrease controls: `eWidgetType_SliderButton_Tile_Increase`, `..._Decrease`
- bar: `eWidgetType_SliderBar_Vertical`
- value model: `SliderBarType`, `MinValue`, `MaxValue`, `Value`, `Filling`, `eParam_Focused`, `eParam_Enabled`, `eParam_TabletFocused`
- layout tokens for tile content, slider touch area, bar width/height, icon/text placement and DirectTouchButton spacing
- separate shadow passes for increase/decrease buttons.

This is not the same component as the climate list sliders. It is a tile-contained vertical slider with optional top/middle/bottom icon actions and explicit filling/value state.

## Reusable OEM asset and component inventory additions

| Component | Importance | OEM evidence | Key dependencies |
|---|---|---|---|
| LT_Tile_3DTB | high-value | PBW decoded; interior + exterior light PBA consumers | three DTB subwidgets, mask, fullscreen graphic, shadow passes |
| LT_Tile_MyModes | high-value | PBW decoded; My Modes PBA consumer | Widget Header/Subhead text classes, Masterline, icon/artwork, DTB |
| LT_Button_Labeled_ColorCard | high-value | PBW decoded; interior-light consumer | ColorCard asset delivery, ColorSet/Color1-3, selected state |
| LT_PreviewTable_AmbientLight | high-value | PBW decoded; interior-light consumer | AmbientColorPreview asset, palette and brightness channels |
| LT_PreviewTable_Flexlight | high-value | PBW decoded; spotlight consumer | Flexlight geometry, temperature, brightness, reflection |
| LT_Table_InteriorLight | high-value | PBW decoded; spotlight consumer | vehicle graphic asset, render pass, global climate-area geometry |
| LT_Button_Spotlight | high-value | PBW decoded; spotlight consumer | position/configuration tokens, icon/state/color |
| LT_Tile_Slider | high-value | PBW decoded; interior/exterior light consumers | vertical slider bar, increase/decrease buttons, value/filling states |

## Next pass

1. Inspect RES/IDS under the eight deliveries above; enumerate resource IDs, bitmap dimensions, mesh names and material references.
2. Resolve `ColorSet01`… numbered sets, RUEKO, M Sport, M Track and MyMode bindings against the color registry and ambient preview assets.
3. Decode the actual tile and spotlight PBAs as protobuf trees to recover repeated widget instances and their values.
4. Inspect PBX/material/effect data for color cards, ambient preview, flexlight and spatial vehicle graphic.
5. Extract exact TextClass and ColorClass imports for tile title, active text and activated list labels.
