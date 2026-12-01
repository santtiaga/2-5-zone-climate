# ID8 native control and navigation asset scenes — 2026-12-02

## Scope and evidence

Inspected the successful global ID8 extraction artifact from workflow run [46760308107](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46760308107), artifact ID `15547102113` (13,992,319 bytes; SHA-256 `c71d7bf48e2c521a6bcff32509bbd5797f5b198907d3cf64be1a77bc61fde834`). The run used research branch `research/mgu22-resource-id-joins`, head `1f7b181abb7c0485cf60aa34693adb9400bc0165`.

The artifact contains the complete binary payload folders for all eight newly requested package paths. Verified the presence of `scene.pbx`, `widget.pbw`, `meshes.res`, `meshes.res.attributes`, `effects.res` and applicable `bitmaps.res` / `.ids` sidecars. This is direct package evidence, not merely a source-path inventory.

| Package | Scene | Mesh/effect | Bitmap resources |
|---|---:|---:|---:|
| `directtouch/id8_direct_touch_button` | yes | yes | yes |
| `checkicon/id8_checkicon` | yes | yes | yes |
| `radiobutton/id8_radiobutton` | yes | yes | yes |
| `OnOffSwitch/id8_onoffswitch` | yes | yes | yes |
| `cursor/id8_Touch_Feedback` | yes | yes | yes |
| `cursor/id8_cursor_menudock_cursorline` | yes | yes | no bitmap file in package |
| `panel/id8_panel_selectionbar` | yes | yes | yes |
| `speller/id8_speller_inputfield` | yes | yes | no bitmap file in package |

## Findings from scene graphs and resource sidecars

### DirectTouchButton

The scene graph contains distinct shadow and background geometry/materials, plus a translated segment-bar branch. The bitmap sidecar identifies four named resources:

- `tex_threeSegments_bitmap`
- `tex_twoSegments_bitmap`
- `tex_shadow_bitmap`
- `tex_oneSegment_ShadowHighlight_bitmap`

Effect uniforms include separate opacity/disabled-opacity, segment count and segment activation controls (`u_Segments`, `u_SegmentOne`, `u_SegmentTwo`, `u_Segmentsglow`), segment cut/large controls, multiple colour inputs, glow and shadow controls, and the standard scroll-area fade transform inputs. This corroborates the PBW contract: the button is a composited control, not a single icon bitmap. Exact visual meaning of every uniform still needs shader source/effect graph decoding.

### Checkbox

The scene contains separate `checkmarkbg` and `checkmark` shapes under a frame group. Their material interfaces include `u_progress`, `u_check`, `u_ExternalColor`, two colour inputs, opacity, growth and container-active controls. Bitmap IDs name:

- `pasted__tex_checkmark1_bitmap`
- `tex_checkmark_bitmap`
- `tex_frame2_bitmap`

The presence of separate background/checkmark geometry and progress/check uniforms is consistent with a stateful animated checkmark. The precise transition curve and which bitmap is used in each state are not yet established.

### Radiobutton

The scene graph has separate `outer` and `frame` geometry nodes, each with a material interface for colour, external colour, opacity and container-active state. Bitmap IDs are `tex_outer_bitmap` and `tex_frame_bitmap`. This is a separate native visual package from Checkbox; no inference is made here about radio-group exclusivity or selection policy.

### OnOffSwitch

The visible body uses one high-density mesh: the attributes sidecar reports 1,398 entries for each of the position, colour and texture-coordinate arrays, and 648 indices. Its material exposes `u_uncheck`, `u_SizeX`, opacity and four colour inputs; two bitmap resources are named `tex_body_bitmap` and `tex_body1_bitmap`. The PBW's separate touch-area child therefore sits over a rendered control whose shape/material are more involved than a simple two-state image swap. The exact mapping of `u_uncheck` and the two textures requires shader/effect decoding.

### TouchFeedback

The scene contains one quad-like shape with four vertices and two indices. Its material uses a custom shader pair:

- `shaders/mat_TouchFeedback.vert`
- `shaders/mat_TouchFeedback.frag`

Uniforms include `u_resolution`, `u_ScaleX`, `u_ScaleZ`, `u_ColorA`, `u_ColorB`, `u_Opacity`, and the shared scroll-area fade inputs. The bitmap sidecar maps `WI_Texture2d1_bitmap` and `WI_Texture2d2_bitmap`; scene strings identify the second texture as `texNoise2`. This establishes a shader-driven, texture-assisted feedback effect rather than a static pressed-state icon. The fragment shader's exact visual equation is not yet recovered.

### MenuDock cursor line

The scene has two separate branches: `Menudock_Glow` and `Menudock_Cursor`. Their material interfaces expose size, opacity, five colour inputs plus two transition colours, hardness, left/right placement and touch-feedback controls. The package has mesh/effect resources but no `bitmaps.res`; this is evidence for a predominantly geometry/shader-driven cursor-line treatment. It should not be approximated as a bitmap strip without further inspection.

### Selectionbar panel

The scene graph includes a separate top shadow and panel branch with both selectionbar and menubar geometry. The selectionbar material exposes size, corner-size, opacity, colour and `u_NavigationTransparency`. The effect set includes noise texture inputs and separate menubar/mask controls. Bitmap sidecar names include:

- `tex_edge_bitmap`
- `tex_noise_tile_bitmap`
- `tex_ManubarMask_bitmap`
- `WI_Texture2d1_bitmap`, `WI_Texture2d2_bitmap`
- `tex_tile_bitmap`
- `tex_shadow_outer_bitmap`

This supports the earlier PBW finding that the Selectionbar is a reusable panel with contextual navigation transparency, separate shadow and menubar treatment. Exact layer compositing and corner equations remain to be decoded.

### Speller input field

The scene contains a single input-field shape/material. The effect interface exposes `u_SizeX`, `u_SizeZ`, `u_Opacity` and `u_ColorA`; no bitmap resource file is included. This points to a simple parameterized geometry/material component rather than a texture-backed input-field skin.

## Cross-component conclusions

1. ID8 controls are assembled from reusable scene nodes, meshes, material/effect instances and texture resources. PBW describes the state/composition contract; the RAMSES package supplies the rendered implementation.
2. Controls share a common scroll-area transform/fade interface where applicable, while their control-specific uniforms remain distinct.
3. Checkbox/Radiobutton use small quad-like meshes and bitmap-assisted materials; OnOffSwitch has substantially denser geometry; TouchFeedback and MenuDock cursor-line have explicit custom shader interfaces.
4. Selectionbar panel and DirectTouchButton are layered compositions with separate shadow/background/segment or menubar branches.
5. The absence of `bitmaps.res` in the cursor-line and speller packages is a useful negative finding; it does not prove that no external textures are referenced from another package.

## Limits and next steps

- This pass inspected scene strings, mesh attribute sidecars, resource IDs and effect uniform names. It did not recover GLSL source or fully decode the binary mesh payloads.
- Although six packages include `bitmaps.res`, their texture payloads have not yet been successfully exported in this pass. Do not treat the names above as proof of the pixel appearance or exact RGBA values.
- Next: trace effect IDs to shader resources and material wiring; decode the package-specific texture payloads using the RAMSES 27.0.140-compatible path; inspect mesh vertex/index buffers; then produce a visual atlas and machine-readable component catalogue.
- Continue broad ID8 research across Start Menu/Tiles, navigation shell, controls, typography, animation and shared visual language. Climate remains only one source of reusable visual evidence.
