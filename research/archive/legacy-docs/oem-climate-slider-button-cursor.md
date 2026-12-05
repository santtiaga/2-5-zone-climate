# MGU22 ID8 — ClimateSliderButtonCursor: mesh, shader and parent wiring

## Scope and evidence

Source asset: deliveries/climatesliderbuttoncursor from the extracted MGU22 filesystem payload (SWFK 0000a6b1_007_023_004, RAMSES 27.0.140, GitHash 30966). Inspected files: widget.pbw, scene.pbx, meshes.res and attributes sidecar, bitmaps.res and .ids, and effects.res and .ids.

The parent widget LT_Slider_ClimateRound.pbw references deliveries/climatesliderbuttoncursor. The production climate PBA st_car_climate_2023_main_player_haxn.pba does not reference LT_Slider_ClimateRound; this cursor is therefore **not confirmed as part of the production main climate page**. It belongs to the separate round-slider widget family. Do not copy its appearance into LT_Slider_ClimateMenu_8_2 without evidence from that widget's own resource graph.

## Widget inputs

widget.pbw exposes:
- Opacity, Cursored, IsPressed, IsSelected, Width
- Content_CursorA1, Content_CursorA2, Content_CursorA3
- Content_Climate_Slider_Bright, Content_Climate_Slider_Automatic_N1
- Climate_Cursor_Pressed_P1, Climate_Cursor_Pressed_P2
- eParam_ScrollAreaDirection, eParam_ScrollAreaFadeParameters, eParam_ScrollAreaInverseWorldTransformation

## Scene object → material → effect → texture joins

| Scene object | Material instance | Effect resource | Texture bindings | Color inputs |
|---|---|---|---|---|
| cursoredShape | WI_HwShader2SG1 | WI_HwShader3 | tex0 = WI_Texture2d5_bitmap; tex1 = WI_Texture2d10_bitmap | u_Color3 ← CursorA1; u_Color2 ← CursorA2; u_Color1 ← CursorA3 |
| pressedShape | WI_HwShader2SG | WI_HwShader2 | tex0 = WI_Texture2d2_bitmap | u_Color1 ← Pressed_P1; u_Color2 ← Pressed_P2 |
| frameShape | WI_HwShader1SG | WI_HwShader1 | tex0 = WI_Texture2d1_bitmap | u_Color1 ← Climate_Slider_Bright |
| activeShape | WI_HwShader4SG | WI_HwShader1 (same effect reused) | tex0 = WI_Texture2d7_bitmap | u_Color1 ← Climate_Slider_Bright |

Every layer also receives u_Opacity. Four material instances use only three shader-effect resources. WI_HwShader4SG is a material-instance name, not a fourth effect in effects.res.ids.

### Recovered GLSL behavior

**Cursored (WI_HwShader3).** tex0.a is the overall shape mask. tex1.r/g/b are three independent color masks:
- red → Content_CursorA1 (u_Color3)
- green → Content_CursorA2 (u_Color2)
- blue → Content_CursorA3 (u_Color1)

The three color contributions are added. Alpha is the sum of those mask channels, multiplied by Opacity, tex0.a and scroll-area fade. This is a three-zone colorized overlay, not a single flat tint.

**Pressed (WI_HwShader2).** tex0.g interpolates between Climate_Cursor_Pressed_P1 and _P2; tex0.b is the alpha mask. Opacity and scroll-area fading are then applied.

**Frame and active (WI_HwShader1).** Both use the same shader. tex0.r is the alpha mask and u_Color1 supplies the flat color. Frame and active remain separate objects with different texture inputs.

All three vertex shaders compute a two-axis fade from eParam_ScrollAreaDirection and eParam_ScrollAreaFadeParameters, using u_MMatrix and u_ScrollAreaInverseWorldTransformation. The fade multiplies fragment alpha; it is scroll-area integration, not climate-value animation.

## Exact bitmap map

All five bitmaps decode to **260 × 104 px**. The map below is the main .res TOC order, not compressed payload order:

| Main TOC | Bitmap | Format | SHA-256 of decoded bytes |
|---:|---|---|---|
| 0 | WI_Texture2d7_bitmap | RGB | 4b1fc51f33d49ad1f8ee1de7134fbd1b5b2630440d65d9f294bf5f7ef4ae2b20 |
| 1 | WI_Texture2d5_bitmap | RGBA | a53489fcff7e4c9f896c2e1dbe9ea0c8913c3c9c44f4919d90b84ae9b19836b3 |
| 2 | WI_Texture2d2_bitmap | RGB | 2a714eaf1d609da8963ed3146bba7d4a7817e4808ac5277fae6ed1fc498138a0 |
| 3 | WI_Texture2d10_bitmap | RGBA | 5ede8732f4cc36de75d135ad57b54d24375cd589bb45649242822044e1eeeb7c |
| 4 | WI_Texture2d1_bitmap | RGB | 36247ae34f527cd5fe314cb5184f1ee35104119cb32aff24aa9a9070dcf1fd83 |

The scene sampler joins and shader channel access establish semantic roles: TOC 3 is the R/G/B color mask, TOC 1 is its RGBA overall mask, TOC 2 drives the pressed-state blend, and TOC 4 / TOC 0 provide the frame / active red-channel masks.

## Compact mesh format decoded

This widget does not use the aggregate mesh-container layout expected by the large ClimatePlayer decoder. meshes.res points to a compact descriptor index at index_offset = 1660:
- 6 descriptors, each 36 bytes;
- descriptor kind 1 = float arrays, kind 2 = index array, kind 6 = combined GLSL resources;
- attribute TOC records refer to descriptors by embedded 16-byte data hashes.

The sidecar contains 12 attribute declarations (3 per shape), but all four shapes reuse the **same three descriptor arrays**. Each scene shape is the same 4-vertex / 2-triangle quad:

| Vertex | X | Y | Z | U | V |
|---:|---:|---:|---:|---:|---:|
| 0 | -130 | approximately 0 | 52 | 0 | 1 |
| 1 | 130 | approximately 0 | 52 | 1 | 1 |
| 2 | 130 | approximately 0 | -52 | 1 | 0 |
| 3 | -130 | approximately 0 | -52 | 0 | 0 |

Indices: (0, 1, 3) and (1, 2, 3). The unrounded Y values are approximately ±1.09912e-14. The local quad is 260 × 104 scene units. State differences are made by material/texture/color and visibility/opacity, not by four different mesh topologies.

The PBW has a Width input and a nested arithmetic graph: a type-6 node combines Width and -6; type 9 divides by 260; type 8 multiplies IsPressed by -0.1; and the named addDoubleLinear1.output (type 6) combines those branches. Based on the established type-8 multiplication, type-9 division, and the node name, the best-supported inferred expression is:

~~~text
(Width - 6) / 260 - 0.1 * IsPressed
~~~

This is a structural inference, not an official node-enum definition. The source scene's parent transform scale 0.876923 is numerically consistent with Width = 234 and IsPressed = 0, because (234 - 6) / 260 = 0.876923; **234 is not established as the runtime Width value**. The parent LT_Slider_ClimateRound.pbw refers to ClimatePlayer_Slider_Button_AssetWidth for the cursor's Width parameter.

## Parent interaction context

In LT_Slider_ClimateRound.pbw, SliderCursored references eParam_Focused, eParam_TabletFocused, eParam_CustomCursorScrollingOverride, InputModality and IsZbeHardkey. The IsPressed logic references eParam_Enabled, eParam_TouchInputDown and eParam_TouchInputDevice (including touchDeviceController). This is evidence that the visuals are driven by input/focus state rather than temperature or airflow.

The cursor's external parameters are HMI visual controls; this widget does not expose a vehicle SOME/IP signal or climate actuator semantic.

## Reproduction

~~~bash
python3 tools/decode_ramses_27_compact_meshes.py \
  /path/to/climatesliderbuttoncursor/meshes.res \
  --attributes /path/to/climatesliderbuttoncursor/meshes.res.attributes \
  --effects-res /path/to/climatesliderbuttoncursor/effects.res \
  --effects-ids /path/to/climatesliderbuttoncursor/effects.res.ids \
  --out decoded_cursor
~~~

The decoder checks TOC → descriptor joins, decoded array sizes, effect TOC identity and shader descriptor links. Compressed payload decoding requires Python lz4; structural tests do not require that optional package.

## Boundaries

- The cursor is confirmed in the round-slider parent widget, not in the production main climate PBA.
- The buttonbarslider background and foreground resources are still missing from the archives available in this analysis; this cursor is not a substitute.
- External theme colors and exact state transition timing depend on the caller/runtime; no live climate signal mapping is inferred here.
