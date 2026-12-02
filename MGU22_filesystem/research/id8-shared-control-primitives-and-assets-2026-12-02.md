# ID8 shared control primitives — decoded PBW and graphics findings (2026-12-02)

## Source used

- Library source: `mgu22-id8-all-applet-pbas.zip` (18,929,169 bytes).
- Outer ZIP contains `mgu22-global-id8.zip` (20,538,228 bytes; 6,406 entries).
- Extracted from the archive: original common PBW definitions and previously decoded graphics under `decoded-assets/`.
- Binary PBWs in this archive were parsed as protobuf-wire data. The decoded strings below are direct payload observations. Nested field semantics are not fully established unless explicitly described.

## Confirmed component structure

### DirectTouchButton — high-value

Source:
- `ivi/common/id8/widget/DirectTouchButton.pbw` (6,492 bytes)
- delivery: `deliveries/directtouch/id8_direct_touch_button`

Decoded identifiers include:
- root/type: `eWidgetType_DirectTouchButton_Basic`
- sub-elements: `Icon`, `Checkbox`, `OnOffSwitch`, `Icon_BG`, `Icon_BG_RR_NoTouch`, `Shadow`, `TouchFeedback`
- child types/classes: `LT_IconClass_Standard`, `LT_IconClass_Checkbox`, `LT_IconClass_OnOffSwitch`, `eWidgetType_Checkbox`, `eWidgetType_OnOffSwitch`, `eWidgetType_TouchFeedback`, `eWidgetType_ShadowArea`, `eWidgetType_Rectangle`
- state/parameters: `IsEnabled`, `eParam_Enabled`, `IsFocused`, `eParam_Focused`, `Opacity`, `eParam_Opacity`, `eParam_Visible`, `eParam_BGVisible`, `eParam_Pressed`, `Segments`, `SegmentsActive`, `Checked`, `isToggleButton`, `SelectionType`, `CheckboxAlignment`, `ShowRRNoTouchIconBG`
- size parameters: `SizeX`, `SizeZ`, `eParam_WidgetWidth`, `eParam_WidgetHeight`
- text color import: `ImportTextClass_Color_Dtb_Icon`
- color binding import: `ImportToggleButtonColorBindings`
- asset delivery: `deliveries/directtouch/id8_direct_touch_button`

Interpretation: this is a composite interaction primitive, not a single icon button. It can host icon, checkbox or switch subcomponents and has distinct enabled/focused/pressed/opacity/background/segment/toggle state channels. This makes it a high-value reference for building native-feeling app controls.

### DirectTouchButton graphics

Decoded bitmap manifest:
- `tex_twoSegments_bitmap`: 120×33 RGBA
- `tex_threeSegments_bitmap`: 120×33 RGBA
- `tex_oneSegment_ShadowHighlight_bitmap`: 120×33 RGBA
- `tex_shadow_bitmap`: 239×236 RGB

The segment textures and shadow are part of the OEM delivery. Their preview PNGs contain channel/packed appearance; do not recolor or treat them as final flat-color buttons without resolving their material/shader usage.

### Checkbox — high-value

Source:
- `ivi/common/id8/widget/Checkbox.pbw` (1,024 bytes)
- delivery: `deliveries/checkicon/id8_checkicon`

Decoded identifiers:
- type: `eWidgetType_Checkbox`
- asset: `deliveries/checkicon/id8_checkicon`
- states: `Checked`, `IsEnabled`, `Opacity`, `ContainerActive`
- parameters: `ExternalColor`, `eParam_Color`, `eParam_Enabled`, `eParam_Opacity`, `eParam_ContainerActive`, `eParam_ScrollAreaFadeParameters`, `eParam_ScrollAreaDirection`, `eParam_ScrollAreaInverseWorldTransformation`
- color token: `COLOR_WHITE`

Decoded bitmaps:
- `tex_frame2_bitmap`: 36×36 RGBA
- `tex_checkmark_bitmap`: 33×33 RGBA
- `pasted__tex_checkmark1_bitmap`: 36×36 RGB

The frame and checkmark are separate resources, which supports a layered/state-driven control rather than a single flattened checked/unchecked image. Exact composition and state colors still require PBX/material validation.

### Radiobutton — high-value

Source:
- `ivi/common/id8/widget/Radiobutton.pbw` (1,034 bytes)
- delivery: `deliveries/radiobutton/id8_radiobutton`

Decoded identifiers:
- type: `eWidgetType_Radiobutton`
- asset: `deliveries/radiobutton/id8_radiobutton`
- state: `Checked`, `IsEnabled`, `Opacity`, `ContainerActive`
- parameters: `ExternalColor`, `eParam_Color`, `eParam_Enabled`, `eParam_Opacity`, `eParam_ContainerActive`, scroll-area fade/direction/inverse-transform parameters
- color token: `COLOR_WHITE`

Decoded bitmaps:
- `tex_outer_bitmap`: 35×35 RGBA
- `tex_frame_bitmap`: 35×35 RGBA

The control is built from at least two separately named texture layers. Compare the LT_Button_Radiobutton wrappers and applet-specific uses before implementing the final selection indicator.

### OnOffSwitch — high-value

Source:
- `ivi/common/id8/widget/OnOffSwitch.pbw` (2,189 bytes)
- delivery: `deliveries/OnOffSwitch/id8_onoffswitch`

Decoded identifiers:
- type: `eWidgetType_OnOffSwitch`
- children/areas: `touch_area`, `onoffswitch`
- states: `Disabled`, `Checked`, `IsFocused`, `eParam_Focused`, `eParam_Enabled`, `eParam_Opacity`
- dimensions: `Button_OnOffSwitch_Icon_Width`, `Button_OnOffSwitch_Icon_Height`
- interactions: `SwipeLeft` → `eSignal_swipeLeft`; `SwipeRight` → `eSignal_swipeRight`
- layout alternatives: `Layout1`, `Layout2`
- asset: `deliveries/OnOffSwitch/id8_onoffswitch`

Decoded bitmaps:
- `tex_body1_bitmap`: 64×64 RGB
- `tex_body_bitmap`: 64×64 RGB

Important: the widget explicitly exposes swipe-left/right signals and two layouts. The exact visual state mapping and animation remain to be extracted from its scene/effects data.

### TouchFeedback — high-value

Source:
- `ivi/common/id8/widget/TouchFeedback.pbw` (223 bytes)
- delivery: `deliveries/cursor/id8_Touch_Feedback`

Decoded identifiers:
- type: `eWidgetType_TouchFeedback`
- state: `eParam_Pressed`, `eParam_Visible`
- size: `eParam_WidgetWidth`, `eParam_WidgetHeight`
- asset delivery: `deliveries/cursor/id8_Touch_Feedback`

Decoded bitmaps:
- `WI_Texture2d1_bitmap`: 512×512 RGBA
- `WI_Texture2d2_bitmap`: 512×512 RGBA

This is a dedicated reusable feedback primitive, with two large RGBA textures and pressed/visible state. Do not replace it with a generic CSS ripple until its original material/effect and timing are understood.

## Selectionbar panel — texture/material candidate

Delivery:
- `deliveries/panel/id8_panel_selectionbar`

Decoded bitmap manifest contains seven resources:
- `tex_tile_bitmap`: 32×4 RGBA
- `tex_shadow_outer_bitmap`: 64×4 RGB
- `tex_noise_tile_bitmap`: 64×64 RGBA
- `tex_edge_bitmap`: 4×32 RGB
- `tex_ManubarMask_bitmap`: 128×4 RGB
- `WI_Texture2d2_bitmap`: 4×128 RGB
- `WI_Texture2d1_bitmap`: 325×480 RGB

The delivery contains both bitmap textures and mesh arrays. This strongly suggests a composed panel/material surface with noise, mask, edge, shadow and a larger texture, not a simple solid rectangle. The decoded preview images show packed/channel-oriented colors; final appearance must be reconstructed from PBX/effects/material bindings.

## Textflat — needs role separation

Source:
- `ivi/common/id8/widget/Textflat.pbw` (1,446 bytes)

Decoded widget types:
- `eWidgetType_Textflat_ContentPreview`
- `eWidgetType_Textflat`
- `eWidgetType_TextflatNavi`

Observed resources and parameters:
- `deliveries/textflat/id8_textflat_contentpreview`
- `deliveries/tiles/id8_tiles`
- `SizeX`, `SizeZ`, `eParam_WidgetWidth`, `eParam_WidgetHeight`
- `FadeoutLength`, `FadeoutOffset`, `Opacity`
- `eParam_ScrollAreaFadeParameters`, `eParam_ScrollAreaDirection`, `eParam_ScrollAreaInverseWorldTransformation`
- `Content_LaneGuiding_Background`, `RoadClearance_TextflatNavi_Opacity`

Interpretation: the named Textflat family includes at least content-preview and navigation-specific variants; it is not safe to treat every Textflat as the generic text label used in settings screens. Fade-out and scroll-area parameters are explicit in the payload. Next, inspect TextClass imports and actual applet consumers to isolate the normal settings typography path.

### Font resources

The broader ivi filesystem contains BMW font files under `rootfs/usr/share/hmi/data/ro/common/font/`, including BMWTA/BMWTNA families and regional JP/KR/TC variants. This pass did not extract font binaries from the global PBW archive, so font metrics and class-to-font mapping remain unverified.

## Titlebar — shared base and specialization

Source:
- `ivi/common/id8/widget/LT_Titlebar.pbw` (799 bytes)
- `TitlebarSharedProxy.pbw` and `ImportTitlebarSlot.pbw` are separate common definitions in the corpus.

Decoded identifiers from `LT_Titlebar.pbw`:
- base widget: `LT_Titlebar_Regular`
- text child: `Text`
- text class: `LT_TextClass_Title`
- text parameter: `eParam_Text`
- layout parameters: `eParam_LayoutText_MarginLeft`, `eParam_LayoutText_MarginRight`, `eParam_LayoutText_MarginTop`, `eParam_LayoutText_MarginBottom`
- layout tokens: `Titlebar_HoriMargin_BorderToText`, `Titlebar_HoriMargin_TextToBorder`, `Titlebar_VertMargin_TopToText`, `Titlebar_VertMargin_TextToBottom`
- layout: `Layout_Text_Horizontal`
- interface: `ListEntryInterface`, `ListEntryBindings`

This confirms that the regular titlebar uses a semantic text class, parameterized four-sided margins and a horizontal text layout. It also exposes a list-entry interface/bindings surface. It does not yet reveal pixel values; those are resolved through parameter providers and screen geometry.

## Animation import: Selectionbar

Source:
- `ivi/common/id8/widget/ImportAnimationClass_Tablet_SelectionBar.pbw` (637 bytes)

Decoded identifiers:
- `TabletAnimation_Position_IsAnimated`
- `eParam_MenuWidth`
- `SelectionList_ClosedSelectionWidth`
- `TabletAnimation_Position_FadeInValue`
- `TabletAnimation_Position_FadeOutValue`
- `TabletAnimation_AnimationValue_Position`
- `TabletAnimation_AnimationValue`
- `TabletAnimation_AnimationCurve_Position_P1`
- `TabletAnimation_AnimationCurve_Position_P2`

This establishes an explicit animation parameter model for the selectionbar: animated position, menu width, closed width, fade-in/out values, animation value and curve control points P1/P2. The numeric values, curve type, duration and trigger conditions have not yet been decoded; do not invent them.

## Visual contact sheet

A local contact sheet was generated for the decoded DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, TouchFeedback and Selectionbar-panel bitmap previews. It is a diagnostic contact sheet, not a production-ready UI asset atlas. Several previews are packed/material textures and therefore appear channel-oriented; use the manifest and material/scene references before judging their final colors.

## Candidate inventory additions

| Candidate | Relevance | Confidence | State |
|---|---|---|---|
| DirectTouchButton composite with icon/checkbox/switch, focus/pressed/segments | high-value | high | decoded |
| DirectTouchButton 1/2/3-segment + shadow/highlight textures | high-value | high | decoded, material interpretation pending |
| Checkbox frame + checkmark layers | high-value | high | decoded |
| Radiobutton outer + frame layers | high-value | high | decoded |
| OnOffSwitch body textures, focus/checked/disabled and swipe signals | high-value | high | decoded |
| TouchFeedback pressed/visible texture delivery | high-value | high | decoded |
| Selectionbar panel mask/noise/edge/shadow/tile textures | high-value | high | decoded manifest, material interpretation pending |
| Textflat content-preview/navigation variants | candidate | high | decoded strings, role mapping pending |
| LT_Titlebar regular text class + four margins | high-value | high | decoded strings |
| Selectionbar animation parameter model (curve P1/P2, fade values, position) | high-value | high | decoded strings, numeric curve pending |

## Next pass

1. Decode `LT_Button_OnOffSwitch`, `LT_Button_Checkbox`, `LT_Button_Radiobutton` wrappers and compare their applet consumers.
2. Parse PBX/effects/mesh attributes for DirectTouchButton, OnOffSwitch, TouchFeedback and Selectionbar panel; join bitmap IDs to material inputs.
3. Extract numeric animation defaults and identify animation curve representation, including duration/delay and interruption behavior.
4. Decode `TitlebarSharedProxy`, `ImportTitlebarSlot`, `LT_State_Statusbar`, `LT_State_SelectionBar` and proxy bindings.
5. Extract applet-level PBA screen graphs for rear climate, vehicle settings, My Modes, and interior lighting, then compare their common widget use.
6. Extend the cumulative icon/asset inventory with every new resource ID, original path, dimensions, variant and contact-sheet index.
