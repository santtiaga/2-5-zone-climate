# ID8 control/navigation material and mesh inventory — 2026-12-02

## Scope and evidence

Inspected the recovered RAMSES package directories from workflow run [46760308107](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46760308107), artifact `15547102113`. The archive contains the full binary package folders for all eight selected assets. This pass reads scene.pbx printable serialization strings, effects.res.ids, bitmaps.res.ids and meshes.res.attributes. It does not yet decode RAMSES mesh buffers or compile/render GLSL.

Source root: `id8/widgetasset/deliveries/` (plus the cursor and panel subdirectories). The inspected package files and their sizes are recorded in the table below.

| Package | scene.pbx | meshes.res | effects.res | bitmaps.res |
|---|---:|---:|---:|---:|
| directtouch/id8_direct_touch_button | 5,953 B | 14,385 B | 13,487 B | 17,570 B |
| checkicon/id8_checkicon | 5,388 B | 7,949 B | 10,790 B | 2,235 B |
| radiobutton/id8_radiobutton | 3,431 B | 5,367 B | 6,775 B | 2,678 B |
| OnOffSwitch/id8_onoffswitch | 1,789 B | 19,974 B | 3,410 B | 4,317 B |
| cursor/id8_Touch_Feedback | 1,665 B | 3,140 B | 3,875 B | 303,058 B |
| cursor/id8_cursor_menudock_cursorline | 3,005 B | 5,386 B | 8,513 B | not present |
| panel/id8_panel_selectionbar | 10,782 B | 14,150 B | 14,112 B | 34,497 B |
| speller/id8_speller_inputfield | 1,140 B | 1,760 B | 1,158 B | not present |

## Scene graph and material contracts

### DirectTouchButton

Scene graph branches are independent:
- `shadow/shadowShape` → `mat_shadow` / `fx_shadow`; uniforms include `u_OffsetX`, `u_OffsetZ`, `u_Opacity`, `u_Color`.
- `background/backgroundShape` → `mat_backgroung` / `fx_background`; uniforms include offsets, opacity, large/small state and light/dark/two-colour inputs.
- `translate_segmentbar/segmentbar/segmentbarShape` → `fx_segmentbarOLD1`; this is the dedicated segmented-control shader branch.

The segment shader exposes `u_SegmentOne`, `u_SegmentTwo`, `u_Segments`, `u_Segmentsglow`, `u_Glow`, `u_Glow2`, `u_Shadow`, `u_Angle`, `u_Abstand2`, `u_Abstand3`, opacity/disabled opacity and several colour inputs. It binds `tex_twoSegments_bitmap`, `tex_threeSegments_bitmap` and `tex_oneSegment_ShadowHighlight_bitmap`. This is direct evidence that segment count/selection/glow are shader-driven rather than a stack of unrelated static button images.

### Checkbox

Three scene shapes are present under `checkicon/frame_GRP`:
- `checkmarkbgShape` → `pasted__mat_checkmark1`;
- `checkmarkShape` → `mat_checkmark` / `fx_checkmark`;
- `frameShape` → `mat_frame2` / `fx_frame2`.

The checkmark and background branches expose `u_progress` and `u_check`, together with growth, opacity, two colour inputs, external colour and container-active inputs. The frame branch exposes the corresponding state/colour controls. The scene therefore separates outline/frame, mark and mark-background, and carries explicit progress/check inputs. Their precise interpolation curves and runtime values remain to be joined to the parent PBW.

### Radiobutton

Two shapes are present: `outerShape` with `mat_outer1` / `fx_outer`, and `frameShape` with `mat_frame` / `fx_frame`. Both expose growth, container-active and external-colour inputs; the frame/outer branches have separate texture resources. No independent selected-dot geometry was found in the printable scene strings, so do not infer the exact selected-state construction from names alone.

### OnOffSwitch

The visible scene contains one `bodyShape` with `mat_body` / `fx_body`. Its material binds two bitmap inputs and exposes `u_uncheck`, `u_SizeX`, opacity and four colour inputs. The scene's single body branch plus the `u_uncheck` parameter is consistent with a shader-controlled switch body/state, rather than separate on/off scene variants. The exact visual equation and thumb geometry need buffer/shader decoding.

### TouchFeedback

The `TouchFeedbackShape` uses `WI_HwShader1SG` and material `mat_TouchFeedback`. Inputs include `u_ScaleX`, `u_ScaleZ`, `u_ColorA`, `u_ColorB`, `u_Opacity`, and two texture samplers `WI_Texture2d1_bitmap` / `WI_Texture2d2_bitmap`. The bitmap payload is 303,058 bytes, much larger than the other control bitmaps; this package is not merely a small static cursor icon. The scene names the original vertex and fragment shader pair `mat_TouchFeedback.vert/.frag`. Texture semantics (including whether one is noise/mask) still require export and inspection.

### MenuDock cursor-line

Two geometry branches are present:
- `Menudock_GlowShape` with `WI_HwShader1SG`;
- `Menudock_CursorShape` with `fx_MenudockGlowSG`.

The cursor branch exposes five colour inputs, two additional colour endpoints, hardness, left/right mode, opacity, size and touch-feedback controls. Separate named effects include `fx_MenudockGlow` and `fx_MenudockLine`. This is a layered focus/cursor treatment, not a single flat bitmap.

### Selectionbar panel

The scene has independently rendered shadow, panel, menubar, triangle, edge and shadow-edge branches:
- shadow: `WI_HwShader2SG`;
- panel: `mat_tile` / `fx_tile`;
- menubar overlay: `fx_tileMenubarSG` / `fx_tileMenubar`;
- triangle: `mat_triangle` / `fx_triangle`;
- menubar triangle: `fx_triangleMenubarSG` / `fx_triangleMenubar`;
- right edge: `mat_edge_right1` / `fx_edge`;
- shadow edge: `mat_shadow_outer` / `fx_shadow_outer`.

The panel and menubar effects expose `u_SizeX`, `u_SizeZ`, `u_ColorA/B/C`, `u_Opacity`, `u_NavigationTransparency`, plus `noiseSize` and `correctionSteps`. The triangle branches add `u_cutright` and `u_CornerSizeZ`. The texture joins include tile, noise-tile, menubar-mask, edge and outer-shadow resources. The global panel appearance is therefore a composition of shader surfaces and geometry, with navigation transparency explicitly parameterized.

### Speller input field

A single `InputfieldShape` uses `mat_inputfield` / `fx_inputfield`, with `u_SizeX`, `u_SizeZ`, `u_Opacity` and `u_ColorA`. This provides a compact example of a parameterized field surface without a bitmap sidecar in this package.

## Mesh metadata observations

The JSON mesh-attribute sidecars identify vertex attributes and per-mesh element counts. Examples:
- DirectTouchButton background: 4 positions / 2 index elements; shadow: 36 positions / 18 index elements; segmentbar: 40 positions / 20 index elements.
- Checkbox frame/background/checkmark meshes are four-vertex / two-index-element quads in the sidecar.
- Selectionbar panel and menubar use four-vertex quads; triangle meshes use seven vertices / three index elements; right-edge mesh is separately represented.
- MenuDock glow and cursor meshes are each four-vertex / two-index-element quads.
- Speller input field is a four-vertex / two-index-element quad.

Caution: these sidecar counts describe serialized mesh attribute arrays/index elements as represented by the package metadata; they are not enough to reconstruct exact outlines or prove triangle topology without decoding the corresponding `.ctm` buffers.

## Design-system implications

1. ID8 control surfaces are layered scene graphs. Rebuilding only from screenshots or PNG icons would miss shadows, edge layers, panel masks, glow and procedural surface shaders.
2. Colour and state are often runtime material inputs (external colour, container-active, opacity, checked/progress, navigation transparency), so reusable app components should model these as explicit properties.
3. Focus/press feedback is a dedicated reusable visual layer with its own shader/texture inputs.
4. Selectionbar's panel is not interchangeable with a generic rounded rectangle: its menubar overlay, triangle, edge and shadow are separate authored resources.
5. The DirectTouchButton segment bar is a specialized shader/material system and should be modelled independently from ordinary direct-touch buttons.

## Remaining unknowns and next steps

- Decode the actual RAMSES compact mesh buffers and map positions/UVs/indices to the named scene shapes.
- Decode bitmap payloads and create a contact sheet with source IDs/names and dimensions.
- Recover exact GLSL source or the shader bytecode representation from effects resources; current printable strings reveal shader names and uniforms, not equations.
- Join parent PBW animation/state tracks to the scene material uniforms (e.g. Checkbox progress/check, switch uncheck, MenuDock focus/pressed).
- Resolve shared palette tokens and typography/geometry constants from global registries.
- Verify each reconstructed component against native screenshots or runtime capture before calling it pixel-accurate.

## Reproducibility

Artifact: workflow run [46760308107](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46760308107), artifact ID `15547102113`. The local inspection covered all eight recovered package directories and their scene/resource metadata. No source app code or `main` branch files were modified.
