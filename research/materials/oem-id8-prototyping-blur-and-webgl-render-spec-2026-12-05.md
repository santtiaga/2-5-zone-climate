# MGU22 prototyping_blur recovery and WebGL render specification

**Research date:** 2026-12-05  
**Source build:** RAMSES 27.0.140 / GitHash 30966 where present.  
**Canonical branch:** `research/mgu22-research-consolidation`  
**All-refs export:** workflow run [47540476518](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47540476518), artifact `15942280190`.

This report records the successful all-refs LFS export, the recovered prototype blur package, the StageBackground graph values that can be resolved without guessing, and a source-grounded WebGL rendering specification. It keeps renderer allocation details and proprietary PBW graph operators explicitly unresolved where the recovered files do not serialize enough information.

## 1. All-refs LFS export: successful and verified

The shared-branch workflow completed successfully. The export report records:

- 10 remote refs inspected (including `main`, the shared research branch, the resource-join research branch and Native Shell working branch);
- 23,819 reachable LFS object references inventoried;
- 1,209 PBA files;
- 11,580 PBW files;
- 374 registry/config candidates;
- 60 Stage/blur package files.

The workflow artifact is a ZIP containing a TAR.GZ source bundle and metadata. The TAR contains 23,972 entries. Its `metadata/export-report.txt`, `metadata/source-refs.txt`, `metadata/git-lfs-files-all-refs.txt`, `metadata/git-lfs-status.txt` and `metadata/files.tsv` are retained alongside the source tree.

The three branch-provenance copies of the `prototyping_blur` package (from `research/prototyping-blur-runtime-export`, `research/mgu22-resource-id-joins` and `work/mgu22-native-climate-shell`) each contain the same 34 files and 56,533 bytes. Their package-relative SHA-256 manifests match. This means the files were recovered from more than one ref, not reconstructed from LFS pointer text.

## 2. Full prototyping_blur package recovered

Source root in the export:

`prototyping_blur/MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/prototyping_blur/`

The complete directory contains 34 files:

| Package | Files | Contents |
|---|---:|---|
| `widget/` | 2 | root scene PBW and ImportPopupBackgroundOverlay PBW |
| `widgetasset/blur_buffer_4pass/` | 6 | PBW, PBX, effects, mesh, IDs, mesh attributes |
| `widgetasset/blur_buffer_motion/` | 6 | PBW, PBX, effects, mesh, IDs, mesh attributes |
| `widgetasset/blur_window/` | 6 | PBW, PBX, effects, mesh, IDs, mesh attributes |
| `widgetasset/blit_default/` | 6 | PBW, PBX, effects, mesh, IDs, mesh attributes |
| `widgetasset/scene_base/` | 2 | PBW and PBX |
| `widgetasset/tablet_shadow/` | 6 | PBW, PBX, effects, mesh, IDs, mesh attributes |

No Stage package files are silently substituted for this prototype family. The package is distinct from the production SuperStack blur resources.

### 2.1 Root scene composition

The root `widget/scene.pbw` creates three relevant asset children:

- `default_blit` → AssetId `blit_default`;
- `blur_bitmap` → AssetId `blur_buffer_4pass`;
- `blur_window` → AssetId `blur_window`.

Both blur children are visible by serialized defaults. The blur bitmap is placed in the scene-root layout with the scene-size and main-screen-position bindings. The window overlay is attached to the overlay root with the scene-size binding. `ImportPopupBackgroundOverlay.pbw` separately imports the `blur_window` asset as the popup background overlay.

### 2.2 Four-pass blur graph

The `blur_buffer_4pass/scene.pbx` graph is an explicit ping-pong chain:

| Order | Shader | Input texture | Output texture |
|---:|---|---|---|
| 1 | `shd_blur_buffer_horiz_1` | `default_offscreen_bitmap` | `blur_buffer_pass1_bitmap` |
| 2 | `shd_blur_buffer_vert_1` | `blur_buffer_pass1_bitmap` | `blur_buffer_pass2_bitmap` |
| 3 | `shd_blur_buffer_horiz_2` | `blur_buffer_pass2_bitmap` | `blur_buffer_pass3_bitmap` |
| 4 | `shd_blur_buffer_vert_2` | `blur_buffer_pass3_bitmap` | `blur_buffer_output_bitmap` |

All passes use `scene_camera`. The output is sampled by the `blur_window` material. The PBW has four pass child nodes and a post node. Each pass binds shader uniform `u_strength` to `eParam_Opacity`; the serialized child default for that parameter is 0.0. The parent blur-buffer widget's own opacity default is 1.0. Therefore the source package does not prove that the four blur strengths are live at 1.0: the per-pass opacity inputs need a runtime override to enable blur.

### 2.3 Exact four-pass shader math

The blur shaders are GLSL ES 3.00. The shared vertex shader maps mesh XZ to normalized clip coordinates:

```glsl
uvCoord = a_Position.xz;
gl_Position = vec4(a_Position.xz * 2.0 - 1.0, 0.0, 1.0);
```

The blur package uses GLSL ES 3.00 (`#version 300 es`), so the direct shader path requires WebGL2. The horizontal kernels use `delta_x = 2.0 / textureSize(tex0, 0).x`; the vertical kernels use `delta_y = 1.0 / textureSize(tex0, 0).y`. Thus the actual sample offsets are ±2, ±4, ±6, ±8, ±10 texels for the six-coefficient horizontal passes, and ±1, ±2 texels for the three-coefficient vertical passes. Each pass samples the center plus symmetric positive/negative offsets. For a strength value `s`, the serialized shader equation is:

```glsl
color = vec3(0.0);
for (int i = 1; i < kernelSize; ++i) {
    color += sample(+i) * kernel[i];
    color += sample(-i) * kernel[i];
}
color *= u_strength;
color += center * (1.0 - (1.0 - kernel[0]) * u_strength);
fragmentColor = color;
```

This is not a generic Gaussian implementation with an assumed radius: the coefficients and sampling increments below are the exact embedded shader constants.

| Pass | Axis | KernelSize | Coefficients, center first | Nominal radius comment |
|---:|---|---:|---|---:|
| 1 | Horizontal | 6 | 0.1424, 0.1346, 0.1139, 0.0863, 0.0585, 0.0355 | 3.0 |
| 2 | Vertical | 3 | 0.2920, 0.2339, 0.1201 | 1.5 |
| 3 | Horizontal | 6 | 0.1424, 0.1346, 0.1139, 0.0863, 0.0585, 0.0355 | 3.0 |
| 4 | Vertical | 3 | 0.2920, 0.2339, 0.1201 | 1.5 |

The coefficient sets are normalized when the center term is counted once and each non-center term twice. The fragment output is `vec3`; alpha handling is therefore not specified by these blur fragment shaders and must not be invented in the WebGL port.

### 2.4 Motion blur graph

`blur_buffer_motion/scene.pbx` is a separate three-pass, horizontal-only chain:

1. `default_offscreen_bitmap` → `blur_buffer_pass1_bitmap`, shader `shd_blur_buffer_horiz_1`;
2. pass 1 bitmap → pass 2 bitmap, shader `shd_blur_buffer_horiz_2`;
3. pass 2 bitmap → `blur_buffer_output_bitmap`, shader `shd_blur_buffer_horiz_3`.

Its exact kernels are:

| Pass | KernelSize | Coefficients, center first | Nominal radius comment |
|---:|---:|---|---:|
| 1 | 5 | 0.1716, 0.1584, 0.1246, 0.0835, 0.0477 | 2.5 |
| 2 | 6 | 0.1424, 0.1346, 0.1139, 0.0863, 0.0585, 0.0355 | 3.0 |
| 3 | 3 | 0.2920, 0.2339, 0.1201 | 1.5 |

All three use `delta_x = 2.0 / textureSize(tex0, 0).x` and the same strength-weighted center equation. Their sample offsets are ±2/±4/±6/±8 texels for pass 1, ±2 through ±10 texels for pass 2, and ±2/±4 texels for pass 3. Each per-pass `u_strength` is again bound to an `eParam_Opacity` defaulting to 0.0.

### 2.5 Blur-window and blit behavior

- `blur_window/scene.pbx` samples `blur_buffer_output_bitmap`.
- Its PBW exposes `eParam_Rectangle` and `eParam_Opacity`; the serialized rectangle is four float32 values 0.1, 0.05, 0.95, 0.9 and opacity defaults to 1.0.
- The window material maps `u_opacity` to `eParam_Opacity`.
- `blit_default` samples `default_offscreen_bitmap`; it is a separate pass and should not be confused with the blur output.

## 3. Display profile and actual scene-size evidence

The recovered `/usr/share/hmi/data/ro/project.ini` explicitly declares the prototype profile:

`[config.bmw_id8_display12_3_2880x960_Rueko_BlurPrototype]`

It inherits the 2880×960 14.9-inch profile, enables coding flag `eva_PROTOTYPING_BLUR`, and sets:

- `resolution_width=2880`
- `resolution_height=960`
- `common/id8/prototyping_blur`

The corresponding 3:1 `constregistry.pbconst` has:
- `MainScene_Width = 2880.0`
- `MainScene_Height = 960.0`
- `MainScene_Depth = 540.0`

For comparison, the 2:1 1920×960 registry has MainScene 1920×960×540. The 1920×720 BMW Rueko profile is a separate workaround: project.ini comments out 720 and sets `resolution_height=640` while using 3:1 assets. It is not the prototype blur profile.

The root blur bitmap child is bound to the root scene size and main-screen position; the four-pass PBX uses the scene camera for every output. Thus **2880×960 is the source-confirmed prototype scene/display viewport**. It is the expected full-resolution allocation if the RAMSES render target follows the scene viewport without an internal scale override. However, the PBX/PBW/RES files do not serialize a direct per-target width/height field or an explicit scale value, so this evidence is not sufficient to label every offscreen bitmap allocation as independently proven 2880×960.

### 3.1 Pixel format and filtering: unresolved

The prototype blur package does not declare a target pixel format, component type, filtering mode, wrap mode, multisampling state or per-target scale. The shader's `vec3` output does not prove whether the underlying target is RGB8, RGBA8 or another format. The scene's 2880×960 viewport is known; the exact physical offscreen allocation and format remain a renderer/runtime question.

The all-refs export also contains generic external-scene offscreen width/height parameters, but those belong to other widget types and are not joined to the prototype blur asset. Likewise, `system_window_halfresolution` occurs in `ShadowArea.pbw`, not in the prototype blur graph. Neither may be used as evidence for this blur target.

## 4. StageBackground: numeric inputs and outputs that can be resolved

The all-refs export also recovered the actual runtime Stage package and the HMI display registries. The generated Stage delivery PBW and shared selector remain distinct layers.

### 4.1 Exact selector-to-delivery inputs

The shared `StageBackground.pbw` maps:
- Home → `MainMenu`;
- List/default → `Tablestack`;
- Player → `Standard`;
- Dimmed → `Dimmed`.

The delivery PBW maps:
- `u_home` ← `MainMenu`;
- `u_dim` ← `Dimmed`;
- `u_SizeX` ← `SizeX`;
- `u_SizeZ` ← `SizeZ`;
- `u_ListSpot` ← `list_opa`;
- `u_uv_mul` ← `anim_standard_mul`;
- `u_intensity` ← nested custom graph expression (serialized node IDs 8 and 19);
- color uniforms ← B1/B2/B3/B5/B6 V4 registry tokens.

Delivery PBW serialized defaults:
- `SizeX=1920.0`, `SizeZ=720.0`;
- `Standard=0.0`, `MainMenu=0.0`, `Tablestack=0.0`, `Dimmed=0.0`;
- `SpotBrightness=1.0`.

The generated PBX material separately defaults `u_SizeX=2880.0`, `u_SizeZ=960.0`, `u_uv_mul=1.0`, `u_Opacity=1.0`, `u_ListSpot=1.0`, `u_intensity=0.0`, `u_home=0.0`, `u_dim=0.0`. These are material defaults, not proof of final runtime values.

### 4.2 Seven custom curves: exact endpoint values

The PBW stores these endpoint samples:

| Curve | Input source | x=0 output | x=1 output |
|---|---|---:|---:|
| `player_mix` | `Standard` | 1.0 | 0.8 |
| `list_mix` | `Tablestack` | 1.0 | 0.7 |
| `list_opa` | `clamp3.outputR` | 1.0 | 0.5 |
| `anim_standard_add` | `Standard` | 0.0 | -0.085 |
| `anim_standard_mul` | `clamp3.outputR` | 1.0 | 0.8 |
| `anim_tablestack_add` | `Tablestack` | 0.0 | 0.08 |
| `anim_tablestack_mul` | `Tablestack` | 1.0 | 0.8 |

The PBW serializes separate tangent/control records. The endpoints are exact; intermediate values require the verified interpolation semantics and input progress. The earlier RAMSES curve note remains applicable.

### 4.3 Remaining Stage graph blocker

The serialized `u_intensity` graph has outer node ID 8, with inputs `SpotBrightness` and nested node ID 19. The nested node's serialized input references include `MainMenu`, `Standard`, `Tablestack`, `Dimmed` and scalar constants 0.0 and 1.0. These input edges are now recovered, but the proprietary node operator/type enum is not yet mapped to a verified arithmetic/selection operation. Therefore the final numeric `u_intensity` for Home/List/Player/Dimmed cannot yet be stated without guessing. The `clamp3.outputR` intermediate also needs its full operator/input semantics before the curve outputs can be evaluated for arbitrary runtime progress.

The next exact step is to identify the PBW graph-node schema/operator enum or find equivalent known-operation graphs in the same RAMSES toolchain. Until then, retain the exact raw graph bytes and endpoint values; do not substitute a guessed boolean formula.

## 5. WebGL implementation specification (source-grounded)

### 5.1 Prototype blur renderer

A faithful WebGL implementation should use a WebGL2 context for the prototype blur shaders as serialized; the Stage GLSL ES 1.00 source must be translated to GLSL ES 3.00 syntax if both pipelines share one WebGL2 context, without changing its equations. It should:

1. Render the source scene into a texture corresponding to `default_offscreen_bitmap`.
2. Run the four passes in the exact order and shader kernels in §2.2–2.3.
3. Allocate distinct ping-pong targets for pass 1, pass 2 and pass 3, then write pass 4 to `blur_buffer_output_bitmap`. Avoid reading and writing the same texture in one pass.
4. Set `u_strength` from the runtime-equivalent per-pass opacity inputs. The serialized PBW default is 0.0, so a default-strength=1 implementation would not reproduce the serialized defaults.
5. Composite the output through the `blur_window` rectangle [0.1, 0.05, 0.95, 0.9] and opacity 1.0, while preserving the original overlay ordering.
6. Keep target dimensions configurable. Use 2880×960 as the source profile's scene viewport; do not hardcode a reduced half-resolution target until the runtime allocation is found.
7. Do not invent alpha, texture filtering, wrap, color-space, or pixel-format behavior. Record these as implementation parameters pending runtime evidence.

For motion blur, use the separate three-horizontal-pass chain and its own exact kernels; do not reuse the four-pass H/V order.

### 5.2 StageBackground renderer

The Stage delivery uses GLSL ES 1.00, one mesh with four vertices and a two-triangle index array, and three spot-mask textures:
- `tex0` ← `tex_floorspot_bitmap`;
- `tex1` ← `tex_floorspot1_bitmap`;
- `tex2` ← `tex_floorspot2_bitmap`.

Vertex shader behavior:
- `uv = a_TextureCoordinate`;
- `uvBGSpot = a_TextureCoordinate1`, then Y × 2.0;
- `uvHome = a_TextureCoordinate1`, then Y × 2.66;
- `uvPlayerList = a_TextureCoordinate1`, then Y × 2.66 and X × `u_uv_mul`;
- position X offset = `a_Color.r × (u_SizeX - 1)`;
- position Z offset = `a_Color.g × 959`;
- `fade = (u_SizeZ / 960 - uv.y) × 1000`;
- final position = `u_MVPMatrix × p`.

Fragment shader composition order:
1. Sample the three masks with absolute X UV.
2. Build the vertical background gradient `mix(u_ColorB, u_ColorA, uv.y × 1.7)`.
3. Overlay the glow spot using `tex0.a`.
4. Build Home color from Spot_B → Spot_A using `tex1.g + tex1.b`, alpha `tex1.a × u_intensity`.
5. Build Player/List color from Spot_B → Spot_A using `tex2.g × u_ListSpot`, alpha `tex2.a × u_intensity`.
6. Mix Player/List to Home by `u_home`.
7. Overlay the content layer over the background.
8. Overlay Dimmed using `vec4(u_ColorA.rgb, 0.45) × u_dim`.
9. Multiply final alpha by `u_Opacity` and by `clamp(fade, 0, 1)`.

The custom `over` helper is the shader's own equation: destination RGB is attenuated by `(1.0 - source.a)`, source RGB is added weighted by source alpha, and destination alpha is incremented by source alpha. Do not silently replace it with a different premultiplied-alpha blend equation.

The exact final values for `u_intensity`, `u_ListSpot`, `u_uv_mul`, V4 colors and final transform matrix still depend on the resolved graph progress, registry provider and runtime parent inputs. The spec therefore distinguishes source shader math from final live material state.

## 6. Next steps

1. Resolve PBW graph node IDs 8 and 19 and `clamp3.outputR`; then calculate per-state Stage uniform values and transition samples.
2. Trace the RAMSES scene/render-target allocation path for the prototype scene to prove actual offscreen width/height, format, filtering and scale. The source viewport profile is 2880×960, but target allocation metadata is not serialized in the recovered PBX/PBW/RES.
3. Extract the exact texture sampling/wrap/filter and framebuffer alpha behavior from runtime renderer metadata or a validated reference capture.
4. Implement a WebGL harness with the exact source kernels and Stage shader equations, then compare against OEM captures.
5. Keep all work on `research/mgu22-research-consolidation`; do not change `main`, the Native Shell working branch or the preserved functional climate app during this research pass.

## Evidence boundary

**Confirmed:** all-refs workflow completion; 34-file prototype blur package and hashes; four-pass and motion-pass topology; embedded GLSL kernels and strength bindings; prototype display profile and scene viewport constants; Stage selector inputs, delivery PBW defaults, PBX defaults, shader source and curve endpoints.

**Unresolved:** PBW graph operator semantics and final Stage `u_intensity`; intermediate curve evaluation; actual offscreen allocation dimensions independently of the 2880×960 scene viewport; offscreen pixel format/filter/wrap/alpha semantics; final live registry colors and runtime matrix values. No source-unverified values are hardcoded as facts.


## 7. PBX render-target metadata: newly decoded dimensions and raw enums

The nested PBX resource table contains target metadata that was not included in the first pass. The reproducible decoder is [`decode_oem_pbx_render_targets.py`](../tools/decode_oem_pbx_render_targets.py). It deliberately preserves raw PBX field numbers instead of assigning unverified enum names.

### 7.1 Scene base framebuffer

`widgetasset/scene_base/scene.pbx` declares:

| Resource | PBX field 3 | Field 8 | Field 15 float | Field 16 | Field 18 |
|---|---:|---:|---:|---:|---:|
| `default_offscreen_bitmap` | 1 | 23 | 1.0 | 3 | 1 |
| `default_offscreen_depth` | 2 | 11 | 1.0 | 3 | 0 |

A serialized `default_offscreen` target record attaches `default_offscreen_bitmap` and `default_offscreen_depth`. The prototype scene profile resolves `MainScene` to 2880×960×540. The field-15 value 1.0 is consistent with the base offscreen color target using the full scene dimensions: **2880×960**.

### 7.2 Four-pass blur target sizes

The four-pass PBX target records carry field-15 values:

| Target | Field 15 | Derived size from 2880×960 scene | Pixels |
|---|---:|---:|---:|
| `blur_buffer_pass1_bitmap` | 0.5 | 1440×480 | 691,200 |
| `blur_buffer_pass2_bitmap` | 0.5 | 1440×480 | 691,200 |
| `blur_buffer_pass3_bitmap` | 0.25 | 720×240 | 172,800 |
| `blur_buffer_output_bitmap` | 0.25 | 720×240 | 172,800 |

Field 15 is a serialized float size/scale parameter. Interpreting it as a uniform resolution multiplier is supported by the 1.0 base target and the exact 0.5/0.25 progression. Under that interpretation, the derived target dimensions above are the prototype's intended sizes. The base viewport and the PBX values are direct evidence; the field-15 semantic name itself is not present in the protobuf payload, so the scale interpretation remains explicitly documented as a schema-level inference pending the private PBX descriptor.

### 7.3 Motion-blur target dimensions

Unlike the four-pass asset, `blur_buffer_motion/scene.pbx` serializes integer field-4/field-5 pairs on each target:

| Target | Field 4 | Field 5 | Interpretation | Pixels |
|---|---:|---:|---|---:|
| `blur_buffer_pass1_bitmap` | 960 | 720 | 960×720 | 691,200 |
| `blur_buffer_pass2_bitmap` | 480 | 720 | 480×720 | 345,600 |
| `blur_buffer_output_bitmap` | 240 | 720 | 240×720 | 172,800 |

The field-4 dimension halves at each successive pass while field 5 remains 720; all three shaders are horizontal-only. This is strong evidence that fields 4 and 5 are width and height respectively, and that this motion variant intentionally reduces horizontal resolution at each stage. The integer pairs are literal PBX values; the width/height field-name mapping is an interpretation until the private schema is available.

### 7.4 Format and sampler codes: exact raw values, enum mapping unresolved

The target records preserve these raw enum-like values:

- Field 8: `22` for the four-pass and motion blur color targets, `23` for the base offscreen color target, and `11` for the base depth target.
- Field 16: `4` for intermediate blur targets; `3` for the final blur outputs and base offscreen resources.
- Field 18: `1` for color targets and `0` for the depth target.

The PBX does not include symbolic names for these codes. They must not be relabeled as RGB8/RGBA8, depth24, or another GPU format without the matching enum definition.

The blur material sampler bindings also expose raw state values. Across the four-pass chain, sampler fields 7 and 8 are `2/2` and field 6 is float `1.0`; fields 3/4 are `2/2` for horizontal passes and `1/1` for vertical passes. The motion chain alternates fields 3/4 as `2/2`, `1/1`, `2/2`, while fields 7/8 remain `2/2`. `blur_window` uses `2/2`; `blit_default` uses `1/1`. These values are preserved as raw sampler state, not mapped to clamp/repeat or nearest/linear filtering.

The public RAMSES API confirms that render buffers have explicit width, height, type and format, and that render targets attach render buffers; this is useful renderer context but does not define the private BMW PBX field mapping:
- https://bmwcarit.github.io/ramses/ramses-example-basic-rendertarget_2src_2main_8cpp-example.html
- https://ramses-sdk.readthedocs.io/en/latest/classes/core.html

### 7.5 Updated WebGL target plan

For the four-pass path, allocate the base scene texture at 2880×960 and the four blur outputs at 1440×480, 1440×480, 720×240 and 720×240, subject to confirming field-15 scale semantics against the PBX schema/runtime. For the motion path, use the serialized 960×720, 480×720 and 240×720 targets, with the dimension-pair interpretation recorded as above. Keep the pixel format and sampler state as explicit configuration values until the raw enum codes are mapped; do not silently default them to RGBA8/linear/clamp and claim OEM parity.

The 4-pass chain therefore uses 1,728,000 intermediate/output texels across its four targets, in addition to the 2,764,800-texel base scene target. The motion chain uses 1,209,600 texels across its three targets. Byte budgets cannot yet be exact because the target storage formats remain unresolved.

## 8. StageBackground graph: named clamp node and conditional numeric reconstruction

The nested graph can now be described more precisely:

- The `u_intensity` binding is a two-input graph expression, serialized node ID 8. Its inputs are `SpotBrightness` and nested node ID 19.
- Node ID 19 is the same nested expression exposed by the named graph output `clamp3.outputR`. It has three inputs: node ID 6, scalar 0.0 and scalar 1.0. The output name and three-input structure identify it as the `clamp3` node.
- Node ID 6 has four scalar input references: `MainMenu`, `Standard`, `Tablestack` and `Dimmed`. The node's operation/type is not serialized symbolically in the recovered PBW.
- The common StageBackground selector maps Home/List/Player/Dimmed to the corresponding delivery-state inputs, so these four state controls are mutually exclusive selector outputs.

This establishes the graph topology:

`u_intensity = node8(SpotBrightness, clamp3(node6(MainMenu, Standard, Tablestack, Dimmed), 0, 1))`

The most plausible functional reconstruction is that node 6 aggregates the four state flags and node 8 multiplies that clamped active-state value by `SpotBrightness`. Under that hypothesis, an active one-hot Stage state produces `u_intensity = SpotBrightness`; with the serialized default `SpotBrightness=1.0`, that gives `u_intensity=1.0`. With all four state flags zero, it gives `u_intensity=0.0`.

**This is a conditional calculation, not yet a proven exact numeric decode:** the operation of node 6 and the operation of node 8 remain unnamed in the PBW payload. The report therefore records the named clamp join and exact input topology while keeping the final numeric values conditional until the private PBW graph-node enum/schema or a known-operation reference graph is found.

## 9. Remaining exactness gaps after this pass

- PBX target dimensions/scale are now substantially resolved for both prototype blur variants.
- Raw format and sampler-state codes are decoded, but their symbolic enum mappings remain unknown.
- The Stage `clamp3` node is joined by its named output; node 6 and node 8 operator semantics remain unresolved.
- The all-refs artifact contains PBW/PBA, package PBX/RES/IDS/attributes, registries and project configuration, but not the RAMSES renderer executable/shared libraries or private protobuf descriptors needed to map these remaining enums.
- Next: locate a firmware/rootfs artifact containing the exact RAMSES 27.0.140 renderer and PBW/PBX descriptors, or recover an OEM runtime capture that exposes the target formats and live Stage uniforms.


## 10. Exact firmware binaries needed for the final enum decode

The user's Library contains a text-only filesystem inventory (`mgu_file_inventory.txt`) that identifies the following actual firmware paths and BuildIDs:

| File | BuildID | Why it is relevant |
|---|---|---|
| `ROOT_rootfs/usr/lib/libramses-shared-lib-wayland-ivi-egl-es-3-0.so.27.0` | `4cc858997556dd9412d89f691cbcbc3c860b2420` | RAMSES 27.0 renderer/shared implementation candidate |
| `ivi_fs/rootfs/usr/lib/libramses-logic.so.1` | `4baeb046971d9a89450a4058f71ef23c0ba2f827` | RAMSES Logic/runtime graph implementation candidate |
| `ivi_fs/rootfs/usr/lib/shark/plugins/libshark.plugin.renderer.ramses.so` | `d9860c8bb99b28ed2b96cb86360601aa5c30d8d4` | BMW Shark integration for the RAMSES renderer |

The inventory establishes that these binaries exist in the source filesystem, but it contains only filenames and ELF metadata, not the executable bytes. The all-refs GitHub export also does not contain these rootfs binaries. The exact next source is the original `ivi_fs.zip` plus the matching `ROOT_rootfs` library payload, or at minimum the three files above. With those bytes, inspect dynamic symbols, strings, enum tables and disassembly around PBX loading, render-target allocation and graph evaluation. Until then, raw PBX format/sampler IDs and Stage graph operation types remain unresolved.
