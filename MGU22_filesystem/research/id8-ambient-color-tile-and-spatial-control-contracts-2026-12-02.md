# ID8 tile, ambient-colour and spatial-light widget reconstruction — 2026-12-02

## Scope and method

This pass follows the earlier string-level PBW survey. It re-opened the nested `mgu22-global-id8.zip` corpus inside `mgu22-id8-all-applet-pbas.zip` and the separate seat-assets archive, then inspected the exact PBW payloads for `LT_Tile_3DTB`, `LT_Tile_MyModes`, `LT_Button_Labeled_ColorCard`, `LT_PreviewTable_AmbientLight`, `LT_PreviewTable_Flexlight`, `LT_Table_InteriorLight`, `LT_Button_Spotlight`, and `LT_Tile_Slider`.

The method is protobuf-wire printable-string reconnaissance, not a complete schema-aware protobuf/PBW/PBX decode. Names and relationships below are direct string-level observations; visual geometry, resolved token values, runtime behavior, and color values remain unverified unless explicitly stated.

## Ambient-light color model: a stronger component-level map

### `LT_Button_Labeled_ColorCard.pbw`

The PBW describes a composite list-entry/color-card widget, not a flat swatch. Its visible structure includes a text child and an `eWidgetType_ColorCard` child, with an Asset child using the asset ID path:

- `deliveries/ColorCard/id8_ColorCard`

The card exposes three color channels: `Color1`, `Color2`, and `Color3`. Each channel is separately bound to palette entries. The string table exposes these families:

- Standard ambient palette: `ColorSet01`–`ColorSet16`
- M Sport: `ColorSet16` maps to `Content_AmbientLight_SetMSport_C1/C2/C3`
- M Track: `ColorSetMTrack` maps to `Content_AmbientLight_SetMTrack_C1/C2/C3`
- RUEKO: `ColorSetRueko01`–`ColorSetRueko11`, each with three channel bindings
- MyMode: `ColorSetMyMode` maps to `Content_AmbientLight_ColorTag_SetMyMode_C1/C2/C3`

The card has a separate `Checked` state and `Opacity` parameter. It also references the shared vertical-list scroll animation import, list-entry bindings, and layout tokens for text/card margins and alignment. The card asset dimensions are not hard-coded in this PBW: they are referenced through `AmbientLight_ColorCard_Width` and `AmbientLight_ColorCard_Height`.

### `LT_PreviewTable_AmbientLight.pbw`

The preview is a separate composite with an asset path:

- `deliveries/ambientColorPreview/id8_AmbientColorPreview`

It exposes four channels (`Color1`–`Color4`), not three. Its bindings cover:
- Standard preview sets `ColorSet01`–`ColorSet15`
- RUEKO preview sets `ColorSetRueko01`–`ColorSetRueko11`
- MyMode preview set
- Background and accent brightness, including minimum/final values
- `ReducedWhileDriving`, opacity/final opacity, `Scale`, and separate `TextflatVisible` / `TextVisible` flags

This is evidence that the palette card and the large ambient-light preview are not interchangeable assets: the card is a three-channel selectable palette element, while the preview supports a four-channel visual composition plus brightness/reduction behavior. The exact visual semantics of the fourth channel and the runtime mapping of the brightness values still require asset/provider or schema-level confirmation.

### Delivery coverage result

The exact delivery strings above are present in the PBWs, but neither the global ID8 archive nor the separately checked seat-assets archive contains matching paths or folders named `ColorCard` or `AmbientColorPreview`. Therefore the current corpus proves the widget references and their parameter contracts, but does **not** contain the referenced delivery payloads in the checked archives. Do not fabricate preview screenshots or infer the card artwork from icon assets.

## Tile composition and interaction contracts

### `LT_Tile_3DTB.pbw`

This is a three-slot tile composed of three embedded `eWidgetType_TileDirectTouchButton` children (`DTB1`, `DTB2`, `DTB3`). Each slot carries its own text-primary/text-secondary, icon and icon-textflat references, checked/selection state, enabled/visible flags, focus ID, toggle-button color, and value-list flag. This confirms that the 3DTB is a reusable three-action tile container with independently bindable child buttons, not a single icon tile.

### `LT_Tile_MyModes.pbw`

This tile combines a widget-header and widget-subhead text-class pair, a `Masterline`, a `Graphic`, an `IsFullscreenGraphic` flag, and an embedded DirectTouchButton. The PBW includes layout/spacing tokens, but the resolved numerical values and actual artwork delivery are not contained in this string-level inspection.

### `LT_Tile_Slider.pbw`

The slider tile is a richer compound control:
- Value/top/middle/bottom text slots, with separate text classes and alignment parameters
- Three optional icon-touch-button slots with independent visibility and focus IDs
- Increase/decrease button children
- A vertical slider-bar child with `SliderBarType`, `MinValue`, `MaxValue`, `Value`, and `Filling`
- Focus, enabled, tablet-focused, feedback-visibility and graphics-visibility parameters
- Explicit layout tokens for text-to-control spacing, icon spacing, slider-bar margins, touch-area dimensions, and direct-touch-button sizing

The names `Tiles_Slider_BarWidth`, `Tiles_Slider_BarHeight`, `Tiles_Slider_TouchAreaBar_Width`, `Tiles_Slider_TouchAreaBar_Height`, and `Button_DirectTouch_Size` identify the dimension tokens to resolve in a future PBX/global-parameter pass. This PBW alone does not provide their numeric values.

## Spatial interior-light controls

### `LT_Button_Spotlight.pbw`

The spotlight control maps its position through named cabin coordinates rather than arbitrary list order. It has distinct X/Y token families for:
- E2 (second-row) left/right first and second tiers
- E3 (third-row) left/right first, second, and third tiers
- E2 and E3 center positions

The button state contract includes `LightOn`, `ReadingLight`, `InteriorLightOn`, `UseExternalColor`, and `IconColor`, plus text color variants for normal/reading-light/disabled conditions. A separate interior-light button configuration is also embedded. This strengthens the interpretation that the screen is a spatial cabin map with controls placed against seat/row coordinate tokens.

### `LT_Table_InteriorLight.pbw`

The preview table hosts a graphic asset with an asset ID, graphic position and size, render pass, and layout. Its geometry is tokenized through `InteriorLight_Graphic_PosX`, `InteriorLight_Graphic_Width`, and `Global_ClimateAreaHeight`; the preview-content height is also referenced. No actual cabin illustration asset or resolved coordinate values were found in this PBW.

### `LT_PreviewTable_Flexlight.pbw`

The Flexlight preview uses a dedicated `eWidgetType_Flexlight` child. It exposes `Icon`, `Enabled`, `Size`, `Temperature`, `Brightness`, and `BottomReflection`, plus width/height and top-margin tokens. This is a distinct semantic preview widget, not a generic image with a caption.

## OEM icon joins retained

The icon resource IDs previously identified remain useful companion resources for the lighting UI:

| Icon resource | RES/IDS resource ID |
|---|---|
| `icon_AmbientLight_V01.png` | `0xba82283c01950481c02c244aa5d3217f` |
| `icon_InteriorLighting_V01.png` | `0xaf4246431faa9417502f3a6730f0b520` |
| `icon_FlexLight_V01.png` | `0xb9d541d162a455b5affe4738af3f9e72` |
| `icon_FlexLight_Small_V01.png` | `0xc8d4980ebddc320b8febbfebced348ca` |
| `icon_FlexLight_Medium_V01.png` | `0xa7ed0990414cd98a1045bd55ca7ac96e` |

These are icon resource joins, not substitutes for the missing ColorCard/AmbientColorPreview deliveries or the cabin graphic asset.

## Practical reconstruction guidance

1. Implement ColorCard and AmbientColorPreview as separate components with separate channel counts (3 vs 4) and independent selected/opacity/brightness state.
2. Keep the palette identifiers as data-driven bindings; do not bake guessed RGB values into the UI.
3. Model 3DTB as three independent DirectTouchButton slots.
4. Model MyModes tile with header/subhead, masterline, artwork/fullscreen flag, and action control.
5. Model Tile_Slider as a compound tile; preserve the separate text, icon, increase/decrease and slider-bar subcomponents.
6. Model Spotlight controls in a cabin-coordinate system keyed by row/seat/tier/center, not a generic flex/grid list.
7. Resolve dimension and color tokens from the relevant PBX/global parameter tables before claiming pixel-accurate geometry or color.

## Evidence confidence

- **Directly observed:** PBW filenames, widget/type names, child names, parameter names, palette key names, asset delivery strings, and icon RES/IDS identifiers.
- **Strong structural interpretation:** ColorCard vs preview roles; three-slot 3DTB; compound slider tile; spatial spotlight coordinate families.
- **Not yet established:** Actual color values, resolved font/color classes, numeric layout dimensions, animation timings/easing, binary delivery payload contents, exact cabin illustration, and runtime/provider semantics.


## Applet-level binding cross-check

A second pass searched every file in the checked global archive for the widget's distinctive palette and layout tokens, then inspected the actual `car_interiorlight/interiorlighthaxn.pba` screen payload.

The applet PBA directly instantiates `LT_Button_Labeled_ColorCard` and `LT_PreviewTable_AmbientLight`. Its visible binding names include `ColorSetZF` and `ColorSetMyMode2` in addition to the generic widget contract. This is a useful warning against assuming that every production binding name is identical to the reusable PBW's default palette aliases.

The PBA also contains an extended sequence of `ColorSet` entries in the popup/color-selection portion, including standard and RUEKO-named variants. The PBA string table does not, by itself, reveal the actual RGB/HSV values or prove the intended meaning of the suffixes. The My Modes/ambient-color integration is therefore confirmed at the widget-instantiation and binding-name level, while exact semantic mapping remains unresolved.

A corpus-wide token search found:
- `AmbientLight_ColorCard_Width` also referenced by generic car-paint/color-selection widgets, suggesting the dimension token is shared or reused beyond the ambient-light card.
- `Tiles_Slider_BarWidth` also referenced by `LT_Tile_ChargingTarget.pbw`, supporting a common tile-slider sizing token.
- `PreviewTable_GraphicBox_Scale` appears in multiple preview-table widgets, supporting a shared preview scaling token.
- `SpotLight_Left_PosX` appears only in the spotlight widget among the checked global archive entries.

These cross-widget joins help prioritize which layout tokens belong to the shared ID8 design system versus a feature-specific spatial control. They do not provide numeric token values.
