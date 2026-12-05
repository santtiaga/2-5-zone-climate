# MGU22 main climate app — ClimateMenu, wide-state background and slider controls

## Sources examined

Parent/child PBWs extracted from the main climate PBA:
- `LT_State_Wide_Climate_Player`
- `LT_Slider_ClimateMenu_8_2`
- `LT_Slider_Climate_8_2_Manual`

Referenced OEM widget asset:
- `id8_climatemenubackground`

Firmware asset build: RAMSES 27.0.140 / GitHash 30966.

## Wide climate player background

`LT_State_Wide_Climate_Player` creates two distinct instances:
- `ClimateBackgroundLeft`
- `ClimateBackgroundRight`

Both reference `deliveries/climatemenubackground/id8_climatemenubackground`. Their parent-side parameters include:
- `ClimatePlayer_Background_SizeZ`
- `ClimatePlayer_Background_MovementFactor`
- `ClimatePlayer_Background_Spacing`
- `ClimatePlayer_Background_OffsetZ`
- `ClimateAsset_SizeX`
- the parent `Left` orientation value and opacity/state controls passed through the widget.

The parent state also references:
- `LT_Bar_ClimatePlayer`
- `LT_Table_ClimatePlayerHeaders`
- the shared ClimateBackground component.

The left/right instances are separate, allowing the applet to compose the wide climate-player state from two mirrored/positioned background regions rather than a single fixed raster.

## Climate menu background asset

Asset: `WIDGET_CLIMATEMENU_BACKGROUND`

### Parameters in widget.pbw

The generated background widget exposes:
- `Opacity`
- `SizeZ`
- `Left`
- `State`
- `Neutral`
- external theme color inputs:
  - `Content_Climate_Background_H1`
  - `Content_Climate_Background_C1`
  - `Content_Climate_Background_N1`
- scroll-area inputs:
  - `eParam_ScrollAreaDirection`
  - `eParam_ScrollAreaFadeParameters`
  - `eParam_ScrollAreaInverseWorldTransformation`

### Scene/effect

Scene object:
- `BackgroundShape`

Effect:
- `fx_Background` (material instance `WI_HwShader1SG`)

Texture bindings:
- `tex_Background_bitmap` → `tex0`
- `tex_Background1_bitmap` → `tex1`

The protobuf field-length boundaries are used for sampler names; apparent trailing digits in printable-string dumps are the next protobuf tag byte, not part of the GLSL uniform name.

The effect uniforms include:
- `u_SizeX`, `u_SizeZ`, `u_Offset`, `u_Opacity`
- `u_Color`, `u_Color1`
- `u_ScrollAreaDirection`
- `u_ScrollAreaFadeParameters`
- `u_ScrollAreaInverseWorldTransformation`

The PBW logic includes a scalar node combining `SizeZ` with a literal size factor and a string comparison of `State` against `Neutral`; the result is connected into the scene's shader colors. The exact visual state/color interpretation depends on the theme-token values and the widget's caller.

### Exact bitmap TOC mapping

The two bitmap IDs were joined to the main TOC and decoded:
| TOC | Bitmap | Dimensions | Format |
|---:|---|---:|---|
| 0 | `tex_Background1_bitmap` | 512×512 | RGBA8 |
| 1 | `tex_Background_bitmap` | 1440×960 | RGBA8 |

The 1440×960 bitmap is the main directional/linear red-black background field. The 512×512 bitmap is the background color/gradient field. Both decoded from RAMSES LZ4 payloads and passed size/hash validation.

The widget's mesh resource is a one-quad generated-asset package. The generic multi-mesh decoder currently expects the larger aggregate mesh-container layout and therefore does not decode this small package's position/UV arrays. The scene and attributes file confirm one `BackgroundShape` with position, color, two texture-coordinate channels and an index array; raw vertex coordinates are left unresolved rather than inferred.

## ClimateMenu slider template

`LT_Slider_ClimateMenu_8_2` contains two embedded asset instances:
- `deliveries/buttonbarslider/id8_button_bar_slider_background`
- `deliveries/buttonbarslider/id8_button_bar_slider`

It also instantiates:
- `LT_Slider_ClimateMenu_8_2_Touch`
- decrease/increase climate slider buttons;
- text classes for the primary climate text style;
- icon classes and touch-feedback controls.

The non-touch slider exposes parent style/layout inputs including:
- `ClimatePlayer_8_2_SliderElementSizeX`
- `ClimatePlayer_8_2_SliderElementSizeZ`
- `ClimatePlayer_8_2_SliderElementPosX`
- `ClimatePlayer_8_2_SliderElementPosZ`
- `ClimatePlayer_8_2_Slider_SideButtonWidth`
- `ClimatePlayer_8_2_ButtonSizeZ`
- `ClimatePlayer_8_2_Slider_RightSideButtonPosX`
- `ClimatePlayer_8_2_Slider_SmallTextWidth`
- `ClimatePlayer_8_2_Slider_SmallTextPosX` / `PosZ`
- `ClimatePlayer_8_2_Slider_BigTextWidth`
- `ClimatePlayer_8_2_Slider_BigTextPosX` / `PosZ`

The touch-specific child uses a separate position/size family, including:
- `ClimatePlayer_8_2_SliderTouchElementPosX` / `PosZ`
- `ClimatePlayer_8_2_SliderTouch_SideButtonWidth`
- `ClimatePlayer_8_2_CenterTouchSliderSizeZ`
- `ClimatePlayer_8_2_SliderTouch_RightSideButtonPosX`
- `ClimatePlayer_8_2_SliderTouch_Text_Width`
- touch text X/Z positioning parameters.

### Missing source resources

The climate-focused payload archive includes `id8_climatemenubackground`, but does not include the two `buttonbarslider` asset folders referenced by this PBW. Therefore the exact button-bar slider mesh, texture, effect and GLSL resources remain unverified in this work segment. The parent PBW proves the references and layout parameter names, not the artwork.

## Numeric manual climate slider template

`LT_Slider_Climate_8_2_Manual` is separate from the wide-menu slider. It supports:
- top/bottom increase/decrease controls;
- a central button/control;
- `ButtonAlignment`-based layout selection;
- numeric/display inputs including `TextValue`, `TextSeparator`, `TextMaxValue`, `Value`;
- `IconTop` / `IconBottom`;
- `TopButtonFID` / `BottomButtonFID`;
- separate touch-feedback geometry.

The PBW has layout-select logic nodes which choose left/center/right margins and text spacing from the `ButtonAlignment` string. This is layout behavior, not evidence that the underlying `Value` is a temperature or fan-speed signal.

## Follow-on work

1. Recover `buttonbarslider/id8_button_bar_slider` and `id8_button_bar_slider_background` from the full HMI resource filesystem.
2. Decode their mesh, bitmap, effect TOC and exact sampler joins.
3. Link the main climate applet's `LT_Slider_ClimateMenu_8_2` instances to the actual child values and their live provider/signal sources.
4. Decode the generated background mesh format if exact quad coordinates are required.


## Main PBA instance wiring and initial values

A separate pass through `st_car_climate_2023_main_player_haxn.pba` decoded child-to-instance parameter maps and the values actually authored on the page instances. The key distinction is that a child parameter can be mapped even when the PBA does not assign a local default to it.

- The three manual numeric slider instances map `Value`, `TopButtonFID` and `BottomButtonFID`, but do not locally override those fields. They do author the display strings `0`, `/`, `5` and icon IDs `0x50000A01` / `0x50000A00`.
- The left, right and center-touch ClimateMenu sliders have the same decoded static defaults: `Text=0x20033340`, `IconLeft=0x5000090E`, `IconRight=0x50000137`, and an authored `Value` candidate of zero. The two side instances are not parameter-distinguished in these PBA records.
- Resource ID `0x50000137` is also assigned to the manual table's `IconVentilation` input. This is an exact resource-ID join, not a fully resolved global icon-name mapping.
- None of these PBA records supplies the live SOME/IP provider, unit or ECU behind `Value`.

See [main climate PBA parameter-flow analysis](oem-main-climate-pba-parameter-flow.md) and the reproducible [PBA parser](../tools/inspect_mgu_pba_instances.py).

## Related ClimateSlider cursor package

The payload contains `deliveries/climatesliderbuttoncursor`, a separate cursor-state asset with `cursoredShape`, `pressedShape`, `frameShape` and `activeShape` layers. This asset is referenced by `LT_Slider_ClimateRound.pbw`; the production PBA `st_car_climate_2023_main_player_haxn.pba` does not reference that round-slider parent. The cursor is therefore not confirmed as part of the production main climate page. It is also not the `buttonbarslider` package referenced by `LT_Slider_ClimateMenu_8_2`. The latter's background and foreground asset directories remain absent from the resource archives currently available for this analysis. The cursor's compact geometry and shader resources are documented separately in [ClimateSliderButtonCursor](oem-climate-slider-button-cursor.md).


## Correction: the two buttonbarslider deliveries exist in the full source inventory

The earlier statement that these resources were absent applied to the focused 413-file climate payload, not to the full source filesystem. A separate inventory for SWFK 0000a6b1_007_023_004 lists both deliveries and the SHA-256 values of their files. The focused archive omitted them because its ID8 path filter did not contain the generic token buttonbarslider.

The raw resource files are not currently present in the workspace, so their geometry, textures and GLSL remain undecoded. The inventory and extraction correction are documented in [buttonbarslider resource availability](oem-buttonbarslider-resource-availability.md). The revised extractor now explicitly includes this delivery family.

The main slider contract is traced separately in [ClimateMenu slider contract](oem-climatemenu-slider-contract.md).


## Decoded OEM button-bar slider resources

The previously missing source directories have now been supplied and decoded.
The production ClimateMenu template embeds both:
- id8_button_bar_slider_background — procedural four-corner background quad;
- id8_button_bar_slider — progress quad plus a separate segmented glow mesh.

The progress fragment shader creates five visible regions with four shader
gaps. Its Value input has two separate five-key model curves: one for the main
fill and one for the leading glow. Value zero suppresses progress and glow;
values 1–5 map to the five authored visual levels. The background package has
no bitmap resource; its gradient, edge highlights and edit overlay are shader
generated.

See the complete resource graph, exact key values, uniform joins, source GLSL
and remaining unknowns in docs/oem-buttonbarslider-decoded.md. The exact
resource hashes are in research/oem_buttonbarslider_inventory.json.

