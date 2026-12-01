# OEM MGU22 ID8 ClimateMenu button-bar slider — decoded resource graph

## Scope and source identity

Source: user-supplied id8_button_bar_slider.zip, containing both deliveries referenced by
LT_Slider_ClimateMenu_8_2.pbw:

- id8_button_bar_slider
- id8_button_bar_slider_background

Firmware identity from the resource headers: RAMSES 27.0.140, GitHash 30966,
SWFK 0000a6b1_007_023_004.

The source ZIP passed its CRC check. The 14 resource files in the two deliveries
were each checked against the previously discovered full-filesystem inventory:
**14/14 SHA-256 hashes matched**. This confirms these are the exact resource
bytes represented by the source inventory, not merely similarly named assets.

See the per-file byte counts and hashes in
research/oem_buttonbarslider_inventory.json. The complete decoded summary is
in research/buttonbarslider_asset_manifest.json; the eight source-derived
model curves are in research/buttonbarslider_model_curves.json.

## Resource inventory

| Delivery | Resources | Decoded result |
|---|---|---|
| id8_button_bar_slider | widget.pbw, scene.pbx, meshes.res, meshes.res.attributes, bitmaps.res, bitmaps.res.ids, effects.res, effects.res.ids | 2 scene objects, 2 named effects, 8 mesh attribute declarations / 8 unique arrays, 1 bitmap |
| id8_button_bar_slider_background | widget.pbw, scene.pbx, meshes.res, meshes.res.attributes, effects.res, effects.res.ids | 1 scene object, 1 named effect, 5 mesh attribute declarations / 5 unique arrays, no bitmap resource |

The background delivery has no bitmaps.res in the supplied archive or its
inventory. Its background appearance is produced procedurally by the fragment
shader; it is not a missing extraction of a bitmap file.

## Widget and scene graph

### Main progress slider

Widget hint: WIDGET_BUTTON_BAR_SLIDER.

Its exposed inputs include:

- Value
- Opacity
- SizeX
- SizeZ
- isEnabled
- ID8_2_Content_Climate_Automatic_Toggle_C1
- ID8_2_Content_Climate_Automatic_Toggle_C2
- ID8_2_Content_Climate_Automatic_Toggle_C3

Scene objects:

| Object | Material | Effect | Geometry |
|---|---|---|---|
| buttonBarSliderShape | WI_HwShader2SG | fx_buttonBarSlider | 4 vertices, 2 triangles |
| glowShape | WI_HwShader4SG | fx_glow | 88 vertices, 44 triangles, 22 quads |

The main bar is one unit quad in local X/Z coordinates:
(0,0,0), (1,0,0), (1,0,1), (0,0,1), with indices
(0,1,3) and (1,2,3). Its second texture-coordinate channel is:

| Vertex | U1 | V1 |
|---:|---:|---:|
| 0 | 0 | 0 |
| 1 | 0.999942 | 0 |
| 2 | 0.370037 | 1 |
| 3 | -0.629905 | 1 |

The second UV channel is the progress coordinate consumed by
step(v_uv1.x, u_Progress) in the fragment shader.

### Five-segment geometry

The progress bar is not five independent scene objects. It is one quad whose
fragment shader cuts four narrow gaps out of the color fill, leaving five
visible progress regions.

The four gap masks are placed at these source-UV intervals before the
SizeX-dependent edge offsets are applied:

| Gap | First smoothstep interval | Second smoothstep interval |
|---:|---:|---:|
| 1 | 0.1505–0.1545 | 0.1705–0.1745 |
| 2 | 0.32285–0.32685 | 0.34285–0.34685 |
| 3 | 0.4952–0.4992 | 0.5152–0.5192 |
| 4 | 0.66755–0.67155 | 0.68755–0.69155 |

The shader computes segmentsTotal by multiplying the four gap masks. The
curves Offset_left_segmentScale and Offset_right_segmentScale shift the
gap boundaries as the widget width changes. Hardness_cornersDisabled changes
the rounded/truncated corner mask as SizeX changes.

### Glow mesh

The separate glow object has 88 vertices, 132 indices and 44 triangles:
22 quad cells arranged in two rows of 11. The two Z rows are [-13, 1] and
[1, 14]. Each row has the same X intervals:

| Cell | X interval | Role from topology |
|---:|---:|---|
| 0 | -9 to 0 | outer margin |
| 1 | 0 to 55 | segment region |
| 2 | 55 to 61 | gap region |
| 3 | 61 to 116 | segment region |
| 4 | 116 to 122 | gap region |
| 5 | 122 to 176 | segment region |
| 6 | 176 to 182 | gap region |
| 7 | 182 to 236 | segment region |
| 8 | 236 to 243 | gap region |
| 9 | 243 to 301 | segment region |
| 10 | 301 to 310 | outer margin |

The glow vertex shader changes X using the three vertex-color channels:
- blue (a_Color.b) multiplied by u_Angle;
- red (a_Color.r) multiplied by u_SectionLeft;
- green (a_Color.g) multiplied by -u_SectionRight.

This is a geometry-driven segmented glow: it moves separate boundaries
according to three size-dependent curves rather than translating one static
quad. The vertex-color channels are control flags/weights, not visible RGB
colors.

## Bitmap and glow mask

bitmaps.res contains one bitmap TOC resource:

| Field | Value |
|---|---|
| Semantic name | WI_Texture2d1_bitmap |
| Dimensions | 321 × 28 |
| Decoded format | RGB, 26,964 bytes |
| Shader channel sampled | red (texture2D(texture, v_uv).r) |
| Decoded raw SHA-256 | f4174d91b2f5eea65db85aa9bffbc3069a98ce276ba9a6e616cf53a690d4abaa |

The red channel is the glow mask. The source bitmap is bound to the texture
sampler of fx_glow; the green and blue channels are not sampled by that
shader. The original decoded PNG and raw buffer are included in the companion
research ZIP.

## Main progress shader behavior

fx_buttonBarSlider receives these scene bindings:

| Uniform | PBW / scene source |
|---|---|
| u_Color_01 | ID8_2_Content_Climate_Automatic_Toggle_C2_V4 |
| u_Color_02 | ID8_2_Content_Climate_Automatic_Toggle_C1_V4 |
| u_Progress | ProgressValue_Colorfill curve, input Value |
| u_Hardness | Hardness_cornersDisabled curve, input SizeX |
| u_Offset_left | Offset_left_segmentScale curve, input SizeX |
| u_Offset_right | Offset_right_segmentScale curve, input SizeX |
| u_Opacity | Opacity |
| u_SizeX | SizeX |
| u_SizeZ | SizeZ |
| u_ToggleDisabled | isEnabled |
| u_ToggleProgress | inline PBW conditional based on Value > 0 |
| u_noSegments | inline PBW node type 7; operation still unidentified |

u_Color_01 is used for the base/disabled and unfilled enabled state.
u_Color_02 supplies the progress color. u_ToggleDisabled selects the
disabled or enabled composite; u_ToggleProgress gates the progress layer.

The nested PBW logic for u_ToggleProgress is an outer type-18 conditional
whose condition is a type-15 comparison using Value and zero; its branches
are one and zero. Given the cross-widget type-15 evidence, the source strongly
supports the interpretation Value > 0 ? 1 : 0. This is a progress-visibility
gate, not the value-to-progress curve itself.

For each of the four gaps, the fragment shader uses two smoothstep ramps to
create a zero-alpha band. The progress layer then uses
step(v_uv1.x, u_Progress) to fill up to the curve output. The four gap masks
are multiplied together so the unfilled and filled colors keep the same
segmented geometry.

## Value mapping: five authored positions

The model widget contains two independent curves driven by Value:

| Value input | Progress fill | Glow fill |
|---:|---:|---:|
| 0 | disabled by Value > 0 gate | disabled by Value > 0 gate |
| 1 | 0.1900 | 0.2000 |
| 2 | 0.3915 | 0.3955 |
| 3 | 0.5955 | 0.5830 |
| 4 | 0.7958 | 0.7730 |
| 5 | 1.0000 | 1.0000 |

This confirms a five-position visual mapping in the source widget. The two
curves are deliberately not identical: the glow's leading edge is slightly
ahead of or behind the progress fill depending on the selected level.

The production PBA initializes each of its three ClimateMenu slider instances
with a Value scalar candidate of zero. That is an authored initial value,
not proof that the value stays zero after the page initializes.

**The vehicle function represented by Value is not identified by these
resources.** The curve only establishes the visual mapping from a numeric
input to the progress and glow masks. It does not say whether the live value is
temperature, fan level, airflow distribution or another climate property.

## SizeX-dependent model curves

The other five model curves are all driven by SizeX, not elapsed time:

| Curve | Input domain | Output range in source keys | Use |
|---|---:|---:|---|
| Hardness_cornersDisabled | 16–2880 | 0.9000–0.9992 | Corner-mask hardness |
| Offset_left_segmentScale | 64–2880 | -0.0450–0.0107 | Left edge adjustment for the four gaps |
| Offset_right_segmentScale | 64–2880 | -0.0300–0.0072 | Right edge adjustment for the four gaps |
| GlowProgress_angle | 64–2880 | 21 to -3.9 (then -3) | Blue-channel glow-geometry movement |
| GlowProgress_sectionLeft | 64–2880 | -11.05–1.70 | Red-channel glow-geometry movement |
| GlowProgress_sectionRight | 64–2880 | -11.50–1.65 | Green-channel glow-geometry movement |

The exact key coordinates and both stored control vectors are preserved in
research/buttonbarslider_model_curves.json. The extractor records the key
coordinate order as [output, input].

The model curves are node type 3 in the observed PBW records. The tangent /
control vectors are preserved, but the interpolation rule has not been
independently decoded. Do not generate intermediate curve points by assuming
a Bézier, Hermite or linear interpolation mode.

## Glow shader behavior and source-level caveat

fx_glow binds WI_Texture2d1_bitmap to sampler texture. Its fragment shader:

1. Samples the red channel as a glow mask.
2. Multiplies the mask by the theme color alpha.
3. Clips the trailing part of the glow with
   1 - sstep(u_Progress, u_Progress + 0.025, v_uv.x).
4. Gates the glow with u_ToggleProgress.
5. Blends using u_ToggleDisabled and applies opacity.

The supplied fragment shader declares vec4 shd_disabled and then uses it in
mix(shd_disabled, shd, u_ToggleDisabled) without assigning a value to it.
This is a source-level undefined input to the disabled branch. Whether the
actual HMI shader compiler or runtime happens to mask the issue is not
established here; it should be checked on the target GLES runtime rather than
silently "fixed" in a reconstruction.

## Procedural background shader

The background delivery has one object, buttonbarsliderShape, with a
4-vertex / 2-triangle quad and effect fx_buttonbarslider. Its vertex color
channels control geometric extension:

- red (a_Color.r) extends the right X edge by SizeX - 1;
- blue (a_Color.b) extends the top Z edge by SizeZ - 1.

The fragment shader builds the visual field without a bitmap:

- a vertical idle gradient from u_Color to u_Color2;
- a top highlight from u_Color3 through u_Color4 and back to u_Color3;
- a bottom highlight from u_Color5 through u_Color6 and back to u_Color5;
- an edit-mode overlay from u_Color9 to u_Color8 to u_Color7, mirrored
  around the center and gated by u_iseditmode;
- a small deterministic noise term, rand(uv) * 0.006.

The scene bindings are:

| Uniform | Theme / widget source |
|---|---|
| u_Color | ID8_2_Content_Climate_Button_Automatic_B1_V4 |
| u_Color2 | ID8_2_Content_Climate_Button_Automatic_B2_V4 |
| u_Color3 | ID8_2_Content_Climate_Button_Automatic_A1_V4 |
| u_Color4 | ID8_2_Content_Climate_Button_Automatic_A2_V4 |
| u_Color5 | ID8_2_Content_Climate_Button_Automatic_C1_V4 |
| u_Color6 | ID8_2_Content_Climate_Button_Automatic_C2_V4 |
| u_Color7 | Content_CursorA1_V4 |
| u_Color8 | Content_CursorA2_V4 |
| u_Color9 | Content_CursorC3_V4 |
| u_iseditmode | IsEditMode |
| u_opacity | Opacity |
| u_SizeX / u_SizeZ | SizeX / SizeZ |
| u_Color11 | Declared in GLSL but not bound by the scene and not read in the fragment body |

The background widget parameters include Opacity, SizeX, SizeZ,
IsEditMode, the six ID8_2_Content_Climate_Button_Automatic_* theme inputs
and the three cursor theme inputs. There is no texture sampler in this scene.

## Parent ClimateMenu wiring

The production LT_Slider_ClimateMenu_8_2.pbw embeds both deliveries:

- SliderBackground -> id8_button_bar_slider_background
  - SizeX <- eParam_WidgetWidth
  - SizeZ <- eParam_WidgetHeight
  - IsEditMode <- eParam_Selected
  - Opacity <- eParam_Opacity
- Slider -> id8_button_bar_slider
  - SizeX <- ClimatePlayer_8_2_SliderElementSizeX
  - SizeZ <- ClimatePlayer_8_2_SliderElementSizeZ
  - Value <- parent Value
  - isEnabled <- eParam_Enabled
  - Opacity <- eParam_Opacity

The parent also feeds its Text/TextBig inputs to the two text widgets and
IconLeft/IconRight to the decrease/increase buttons. LeftButtonFID and
RightButtonFID feed eParam_InputSubWidgetFocusId on those HMI subwidgets;
they are focus/navigation identifiers, not vehicle command IDs.

The touch variant uses the same progress slider asset and same Value,
SizeX, SizeZ, enabled and opacity inputs, with touch-specific buttons and
feedback.

## What is and is not established

Established from the supplied source files:

1. Both referenced ClimateMenu asset deliveries are present and their 14
   resource hashes match the SWFK inventory.
2. The main progress shader produces five visible segments separated by four
   shader-defined gaps.
3. The progress and glow layers have separate five-key Value curves.
4. The glow mesh uses vertex-color channels to move gap/segment geometry.
5. The background is procedural and has no bitmap resource.
6. Value > 0 gates the progress/glow layer; isEnabled selects enabled vs
   disabled progress rendering.
7. *ButtonFID values are routed to HMI subwidget focus IDs.

Not established:

- Whether Value represents temperature, blower level, airflow mode or any
  other specific climate function.
- The upstream runtime object/provider that supplies Value.
- The live SOME/IP service, event, unit or ECU behind that provider.
- The exact interpolation mode for the type-3 model curves.
- The operation behind the inline type-7 node feeding u_noSegments.
- The behavior of the uninitialized shd_disabled branch on the target GLES
  runtime.

## Reproduction

Decode the meshes and original GLSL:

~~~bash
python3 tools/decode_ramses_27_compact_meshes.py \
  /path/to/id8_button_bar_slider/meshes.res \
  --attributes /path/to/id8_button_bar_slider/meshes.res.attributes \
  --effects-res /path/to/id8_button_bar_slider/effects.res \
  --effects-ids /path/to/id8_button_bar_slider/effects.res.ids \
  --out decoded_button_bar_slider

python3 tools/decode_ramses_27_compact_meshes.py \
  /path/to/id8_button_bar_slider_background/meshes.res \
  --attributes /path/to/id8_button_bar_slider_background/meshes.res.attributes \
  --effects-res /path/to/id8_button_bar_slider_background/effects.res \
  --effects-ids /path/to/id8_button_bar_slider_background/effects.res.ids \
  --out decoded_button_bar_background
~~~

Decode the one bitmap and extract the model curves:

~~~bash
python3 tools/decode_ramses_27_bitmaps.py \
  /path/to/id8_button_bar_slider/bitmaps.res \
  --ids /path/to/id8_button_bar_slider/bitmaps.res.ids \
  --out decoded_bitmaps

python3 tools/extract_mgu_pbw_model_curves.py \
  /path/to/id8_button_bar_slider/widget.pbw \
  --json buttonbarslider_model_curves.json
~~~

The extracted GLSL text is committed under research/buttonbarslider/shaders/
and research/buttonbarslider_background/shaders/.
