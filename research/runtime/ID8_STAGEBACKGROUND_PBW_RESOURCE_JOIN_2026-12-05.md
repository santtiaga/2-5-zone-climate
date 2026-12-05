# ID8 StageBackground and blur resource join (2026-12-05)

## Evidence set and provenance

This join uses the consolidated Git LFS export and the targeted LFS run:

- Targeted workflow run: [47558403392](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47558403392), successful.
- Targeted artifact: `stagebackground-prototyping-blur-resources`, artifact ID `15949315154`, SHA-256 `839b52490f91133b8e18ed61191df9b102ea2c09f64333e49c0cbc5542edecef`.
- Earlier all-refs resource export: [47540476518](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47540476518), containing the hydrated production stage packages from `swfk_0000a6b1_007_023_004`.
- Files were inspected from the actual hydrated PBW/PBX/RES payloads, not Git LFS pointer stubs.

## 1. StageBackground applet → production background package

The ID8 `StageBackground.pbw` is a protobuf widget definition. Its first asset binding resolves to:

`deliveries/background/Stage/id8_Background_Stage`

It also declares `SizeX` and `SizeZ` widget dimensions, `MainMenu`, `Tablestack`, `Standard`, `Dimmed`, `SpotBrightness`, and the shared widget name `stageBackgroundControl`. The proxy widget uses the same shared-widget name and exposes `eParam_StageType=default`, `eParam_StageVisible=1`, and `eParam_StageSpotBrightness=1.0`.

The referenced production package exists in the hydrated `swfk_0000a6b1_007_023_004` filesystem at:

`rootfs/id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/`

Its `widget.pbw` declares:

- generated model widget `WIDGET_BACKGROUND`;
- model resource `scene.ptx`;
- `SizeX=1920.0`, `SizeZ=720.0`;
- model/material parameter names `Content_Background_B1` through `Content_Background_B6`, `SpotBrightness`, `Dimmed`, and `MainMenu`;
- shader uniform bindings `u_ColorA`, `u_ColorB`, `u_ColorGlow`, `u_Color_Spot_A`, `u_Color_Spot_B`, `u_dim`, `u_home`, `u_SizeX`, `u_SizeZ`, `u_intensity`, `u_ListSpot`, and `u_uv_mul`.

The package's `scene.pbx` stores defaults including `u_SizeX=2880.0`, `u_SizeZ=960.0`, and `u_intensity=0.0`. These are PBX material defaults; they must not be confused with the PBW widget's 1920×720 model dimensions. The PBW binds `u_intensity` through a typed parameter/connection record, but the source endpoint has not yet been fully decoded. No claim is made that `u_intensity` is the blur strength.

## 2. Production Superstack state → production blur overlay

A separate, direct reference establishes how the production Superstack state uses blur:

- `LT_State_Superstack.pbw` creates an asset child named `StageBlur`.
- Its `eParam_AssetId` is exactly `blur_superstack_background`.
- Its `eParam_RenderPassRank` is connected to `eParam_RenderPassRankBlur`.
- The same state imports `ImportStageBackground`.

Thus the Superstack state combines the normal StageBackground import with a separately rendered blur asset. This is a stronger and more precise join than assuming the generic StageBackground widget itself is the blur implementation.

The production `blur_superstack_background/widget.pbw` declares seven render passes:

1. `copy_pass`
2. `blur_pass_1_horizontal`
3. `blur_pass_1_vertical`
4. `blur_pass_2_horizontal`
5. `blur_pass_2_vertical`
6. `blur_pass_3_horizontal`
7. `blur_pass_3_vertical`

It also declares `eParam_Pass2=1` and `eParam_Pass3=1`; the pass-2 and pass-3 horizontal/vertical pass bindings are conditional on those parameters. The render-pass base rank is `2102`.

The production PBX confirms that the horizontal and vertical passes use separate materials/shaders and that their texture inputs alternate between named offscreen bitmaps:

- horizontal pass materials sample `superstack_offscreen_bitmap_vertical`;
- vertical pass materials sample `superstack_offscreen_bitmap_horizontal`.

The production fragment shaders were decoded from the package's RAMSES 27 resource descriptors:

- `shd_blur_horizontal.frag`
- `shd_blur_vertical.frag`
- `shd_copy.frag`

Both Gaussian shaders use `kernelSize=3`, offsets `[0.0, 1.3846153846, 3.2307692308]`, and weights `[0.2270270270, 0.3162162162, 0.0702702703]`. This is a five-sample separable filter per output pixel: center plus two positive/negative offset pairs. The horizontal shader computes texel delta from texture width; the vertical shader uses texture height.

The copy shader averages four diagonal samples at ±1 texel in X/Y (each weight 0.25). Its source includes a `TODO downsample` comment. It writes premultiplied RGB (`color.rgb * color.a`) and alpha 1.0.

## 3. Prototyping blur_buffer_4pass is a distinct resource graph

The prototype scene is not the same asset as the production Superstack blur overlay:

- prototype root: `prototyping_blur/widgetasset/blur_buffer_4pass`;
- widget model: `scene.ptx`;
- four pass nodes: `blur_buffer_pass1` through `blur_buffer_pass4`;
- separate post node: `blur_buffer_post`.

The PBX explicitly wires the texture chain:

```text
default_offscreen_bitmap
  → pass1 (horizontal, shader shd_blur_buffer_horiz_1)
  → blur_buffer_pass1_bitmap
  → pass2 (vertical, shader shd_blur_buffer_vert_1)
  → blur_buffer_pass2_bitmap
  → pass3 (horizontal, shader shd_blur_buffer_horiz_2)
  → blur_buffer_pass3_bitmap
  → pass4 (vertical, shader shd_blur_buffer_vert_2)
  → blur_buffer_output_bitmap
  → post
```

The PBX declares bitmap scale values:

| Bitmap | Scale |
|---|---:|
| `blur_buffer_pass1_bitmap` | 0.5 |
| `blur_buffer_pass2_bitmap` | 0.5 |
| `blur_buffer_pass3_bitmap` | 0.25 |
| `blur_buffer_output_bitmap` | 0.25 |

These are explicit PBX scale coefficients relative to the source dimensions used by that graph. The actual source dimensions still need to be joined to the runtime camera/viewport before converting them into fixed pixel sizes.

The four prototype shaders are not the same as the production Superstack shader pair:

- Passes 1/2 use kernel length 3 with weights `[0.2920, 0.2339, 0.1201]`.
- Passes 3/4 use kernel length 6 with weights `[0.1424, 0.1346, 0.1139, 0.0863, 0.0585, 0.0355]`.
- Both variants expose `u_strength`; PBW binds it to `eParam_Opacity`.
- Horizontal shaders step by `2.0 / textureSize(tex0,0).x`; vertical shaders step by `1.0 / textureSize(tex0,0).y`.

The PBX texture links show the prototype's four-pass chain and the two scale transitions (0.5 then 0.25). This gives concrete numeric resource-graph information that was missing from the ELF-only analysis.

## 4. Do not conflate the two blur implementations

There are now three distinct evidence layers:

1. **Generic renderer plugin `BlurPass`:** ELF code constructs four `SubPass` objects and two intermediate RenderBuffers at half the incoming buffer dimensions. It uses its own embedded `shaders/gaussianBlur.frag` and a `blurStrength` value. The exact connection to either PBW graph is not proven.
2. **Prototype `blur_buffer_4pass`:** PBW/PBX declares four explicit passes, four named bitmap resources, two scale levels (0.5 and 0.25), and four dedicated shader variants with two different kernel profiles.
3. **Production `blur_superstack_background`:** the Superstack state references a separate asset with one copy pass and three horizontal/vertical blur pairs (seven passes total), using a different five-sample Gaussian shader.

These are not interchangeable descriptions. In particular, the generic renderer's two half-resolution RenderBuffers must not be used to overwrite the prototype's explicit 0.5/0.25 PBX scale coefficients or the production Superstack's seven-pass graph.

## 5. Remaining work

1. Decode the exact typed PBW connection record for `u_intensity` in `id8_Background_Stage` and trace its source through the model graph.
2. Decode production `blur_superstack_background` PBX bitmap declarations to recover all scale coefficients and render-target sizing.
3. Resolve the `eParam_RenderPassRankBlur` connection and actual render order against the scene's render-pass list.
4. Recover the renderer enum mapping for `ERenderBufferFormat=4`; keep it numeric until the exact symbolic format is proven.
5. Compare the prototype and production shader/resource IDs with renderer call sites. Do not assert that the generic `BlurPass` implementation drives either asset until this join is explicit.


## 6. StageBackground material shader and u_intensity semantics

The production package's `effects.res` / `effects.res.ids` decode to one named effect, `fx_background`, with shader pair `shaders/fx_background.vert` / `shaders/fx_background.frag`. The decoded fragment shader is preserved at [decoded_shaders/stage_background/fx_background.frag](decoded_shaders/stage_background/fx_background.frag).

The shader proves that `u_intensity` is **not a blur-strength uniform** in this StageBackground material. It multiplies the alpha of two spotlight overlays:

- home overlay alpha = `smplHome.a * u_intensity`;
- player-list overlay alpha = `smplPlayerList.a * u_intensity`.

The PBW's typed `u_intensity` parameter-expression record contains references to `SpotBrightness`, `MainMenu`, `Standard`, `Tablestack`, and `Dimmed`. The expression's exact operator semantics are not yet decoded, so no numeric formula is asserted. The shader also shows `u_home` blending the player-list and home spotlight overlays, while `u_ListSpot` scales the player-list mask contribution. This separates background spotlight intensity from the independent Superstack blur overlay.


Shader source provenance and original decoded-payload SHA-256 values are recorded in [decoded_shaders/manifest.json](decoded_shaders/manifest.json). The checked-in GLSL files are normalized readable copies; the manifest hashes refer to the decoded original shader payloads before formatting normalization.


## 7. StageBackground bitmap resources decoded

The canonical-branch targeted export was expanded to include the production StageBackground package and Superstack widgets. The expanded run succeeded: [workflow run 47559250622](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47559250622), artifact ID `15948961892`, artifact SHA-256 `862936c96e375c149833d4a27a16150b782dd33d9004ab46a4219069e667f951`. The export contains the hydrated production package files from the consolidated branch, including `bitmaps.res` and its .ids sidecar.

The production StageBackground `bitmaps.res` contains three named RGBA textures, each with one mip level and identity channel swizzle [0,1,2,3]:

| Resource | Dimensions | RAMSES format code | Decoded bytes |
|---|---:|---:|---:|
| `tex_floorspot1_bitmap` | 1439 × 360 | 5 | 2,072,160 |
| `tex_floorspot2_bitmap` | 1440 × 480 | 5 | 2,764,800 |
| `tex_floorspot_bitmap` | 1438 × 360 | 5 | 2,070,720 |

The payloads decode to four bytes per pixel (RGBA). The symbolic meaning of RAMSES bitmap format code 5 is not inferred here; it remains recorded numerically until matched to the exact enum definition. The dimensions are intentionally retained as-is—these are not rounded to common 1440-wide sizes. The decoded SHA-256 values and TOC/data indices are in [stage_background_bitmap_manifest.json](stage_background_bitmap_manifest.json).


## 8. Production Superstack PBX: exact render-pass ranks and ping-pong targets

A second structural read of the hydrated production `blur_superstack_background/scene.pbx` resolves the render-pass target alternation. The scene has seven explicit pass records with consecutive OEM render-pass ranks:

| Rank | Pass | Render target | Material sampler input |
|---:|---|---|---|
| 30001 | `copy_pass` | `superstack_offscreen_vertical` | `default_offscreen_bitmap` |
| 30002 | `blur_pass_1_horizontal` | `superstack_offscreen_horizontal` | `superstack_offscreen_bitmap_vertical` |
| 30003 | `blur_pass_1_vertical` | `superstack_offscreen_vertical` | `superstack_offscreen_bitmap_horizontal` |
| 30004 | `blur_pass_2_horizontal` | `superstack_offscreen_horizontal` | `superstack_offscreen_bitmap_vertical` |
| 30005 | `blur_pass_2_vertical` | `superstack_offscreen_vertical` | `superstack_offscreen_bitmap_horizontal` |
| 30006 | `blur_pass_3_horizontal` | `superstack_offscreen_horizontal` | `superstack_offscreen_bitmap_vertical` |
| 30007 | `blur_pass_3_vertical` | `superstack_offscreen_vertical` | `superstack_offscreen_bitmap_horizontal` |

This is direct PBX evidence for a two-target ping-pong arrangement. The horizontal shader samples the bitmap named `superstack_offscreen_bitmap_vertical` and writes to the horizontal target; the vertical shader samples `superstack_offscreen_bitmap_horizontal` and writes to the vertical target. The initial copy writes to the vertical target from the default offscreen source. Pass ranks are not guessed from list order: the PBX pass records contain the literal integer values 30001–30007.

The production blur widget also declares three named scene layers/anchors `default`, `background`, and `content_preview`; the render-pass records explicitly bind `scene_camera` and their target names. The PBX's material texture bindings set sampler uniform `tex0` for each pass.

### Important distinction: target names versus actual pixel dimensions

The PBX exposes the two logical render-target names and the alternation, but this `scene.pbx` does not encode a width/height or scale coefficient for either target. The associated `widget.pbw` and the upstream Superstack widget/state are therefore still required to resolve the target allocation dimensions. Do not infer that the production Superstack targets use the prototype's 0.5/0.25 scale coefficients.

A related but separate observation comes from `blur_superstack_panel/scene.pbx`: its panel background material has `u_invScreenSize=(0.0003472219977993518, 0.0010416669538244605)`, numerically equal to `(1/2880, 1/960)`. This is a panel shader uniform, not a proven allocation size for the blur Superstack offscreen targets. It is retained as an exact numeric observation only.


## 9. Superstack has a second, independent panel-blur asset

The production `BasicSuperStackWidget.pbw` declares a `BasicSuperStackWidget_PanelBlur` child with asset ID `blur_superstack_panel`. This is separate from the StageBlur child in `LT_State_Superstack.pbw`, whose asset ID is `blur_superstack_background`.

The panel asset's PBX is not another copy of the seven-pass background graph. Its scene has one `panel_background` draw node and one material `mat_panel_background`; that material samples `superstack_offscreen_bitmap_vertical` through sampler `tex0`, using effect `shd_panel_background`. The panel shader receives `u_invScreenSize=(1/2880,1/960)` in its PBX defaults. Thus the Superstack UI contains at least two semantically separate blur consumers: the StageBlur overlay for the stage background, and a panel-background shader that samples the shared Superstack vertical offscreen bitmap.

The background blur widget PBW names each pass's rank parameter separately (`RenderOrderRank_Copy`, `RenderOrderRank_1_Horizontal`, etc.) and declares `eParam_Pass2` / `eParam_Pass3` as conditions for the second and third blur pairs. The Superstack state connects StageBlur's `eParam_RenderPassRank` to `eParam_RenderPassRankBlur`. Therefore the PBX values 30001–30007 are the concrete scene defaults, while the widget/state layer exposes a parameterized rank connection; runtime overrides must be checked before treating those values as invariant across all states.


## 10. Cross-check: PBW rank parameters versus PBX pass ranks

The production blur widget's `widget.pbw` is a compact 1,469-byte `eWidgetType_Generate / eWidgetType_Model` declaration. It names model resource `scene.ptx`, declares `eParam_RenderPassRank` with literal default 2102, and exposes `eParam_Pass2=1` and `eParam_Pass3=1`. Its seven named `RenderOrderRank_*` outputs are used by the seven PBW render-pass records. The first output `RenderOrderRank_Copy` explicitly references `eParam_RenderPassRank`; the other six are typed expression records whose internal operator semantics are not yet decoded.

The PBX scene's seven render-pass records independently carry integer rank values 30001 through 30007 (copy, H1, V1, H2, V2, H3, V3). The PBW's 2102 default and PBX's 30001–30007 values are therefore two different observed values in two different resource layers. They must not be equated or arithmetically combined without decoding the PBW expression records and the runtime parameter binding semantics. The prior shorthand that described the PBX ranks as invariant runtime ordering is too strong: PBW provides parameterized rank outputs, and Pass2/Pass3 are conditional.

The PBX top-level resource container for this asset contains three materials, three effects, and three mesh definitions, plus the seven pass records; it does not contain a named bitmap-resource table defining dimensions for `superstack_offscreen_bitmap_vertical` or `superstack_offscreen_bitmap_horizontal`. The two sampler names occur only in material texture bindings. The seven pass records name their camera (`scene_camera`) and output targets, but contain no width, height, or scale coefficient. The exported production asset set likewise has no separate bitmap allocation descriptor for these two logical offscreen names.

### Consequence for target-size recovery

The exact production offscreen dimensions cannot be calculated from the currently exported StageBackground/blur asset files. A valid next source must be outside this local asset bundle: the runtime allocator or its global parameter/viewport inputs, a broader package containing the offscreen bitmap declarations, or an ELF call site that resolves these names into RenderBuffer allocation dimensions. Until one of those joins is established, no production scale factor should be reported.


## 11. Cross-check against the display_3to1 base scene: prototype blur is a separate composition

A wider filesystem lookup located the ID8 display_3to1 widget-asset tree at:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/display_3to1/widgetasset/`

Its ordinary `scene_base` composition (PBW extracted in the earlier consolidated runtime export) explicitly declares two independent asset children:

- `blur_bitmap` → asset ID `blur_buffer_4pass`;
- `blur_window` → asset ID `blur_window`.

That is a direct parent-scene join for the four-pass prototype graph documented in Section 5. It is not the production Superstack StageBlur asset `blur_superstack_background`. The latter is a separate asset referenced by `LT_State_Superstack.pbw` and has its own seven-pass PBX graph described in Sections 8–10.

The same display_3to1 asset directory also contains `scene_base_superstack`, but its `widget.pbw` and `scene.pbx` entries in the checked-in filesystem are Git LFS pointers, not hydrated protobuf payloads in the current GitHub contents response. The PBW pointer identifies object SHA-256 `79dd3c0cc6e55d68a405d83f28ae7b7621fcda03733565b1195d17e4986a6408` (pointer file size 85 bytes). I therefore do not infer render-target sizes or additional pass settings from those pointer files.

### What this cross-check resolves

- The four-pass `blur_buffer_4pass` graph is demonstrably wired into the regular `display_3to1/scene_base` composition.
- The seven-pass `blur_superstack_background` graph remains the separate Superstack StageBlur implementation.
- Prototype 0.5/0.25 bitmap scale coefficients cannot be transferred to the production Superstack graph based on shared terminology or proximity in the filesystem.

### What remains unresolved

This filesystem join still does not expose the production Superstack offscreen allocation dimensions. The next valid evidence must come from hydrated `scene_base_superstack` LFS objects (if available from the source export), the Superstack runtime/global parameter chain, or the renderer allocation path. The current report keeps those routes separate rather than treating the prototype scene as a substitute.

## 12. PBW rank expressions decoded: the blur pass ranks are additive offsets

The previously opaque rank-expression nodes in `blur_superstack_background/widget.pbw` are all logic-node type ID 6, with two inputs: an integer literal and a reference to `eParam_RenderPassRank`. Their exact serialized inputs are:

| Output | Literal input | Referenced input |
|---|---:|---|
| `RenderOrderRank_1_Horizontal` | 1 | `eParam_RenderPassRank` |
| `RenderOrderRank_1_Vertical` | 2 | `eParam_RenderPassRank` |
| `RenderOrderRank_2_Horizontal` | 3 | `eParam_RenderPassRank` |
| `RenderOrderRank_2_Vertical` | 4 | `eParam_RenderPassRank` |
| `RenderOrderRank_3_Horizontal` | 5 | `eParam_RenderPassRank` |
| `RenderOrderRank_3_Vertical` | 6 | `eParam_RenderPassRank` |

Type ID 6 is used elsewhere in the same `LT_State_Superstack.pbw` graph for multi-input geometric expressions combining widths/heights and margins; those expressions have the arithmetic-add shape (for example, height plus top and bottom margins). This cross-check supports interpreting type 6 as addition, rather than merely guessing from the rank offsets. Under that interpretation, the six pass outputs are exactly `eParam_RenderPassRank + 1` through `eParam_RenderPassRank + 6`. The copy rank output is a direct reference to `eParam_RenderPassRank`.

The parent state graph also resolves the previously opaque `eParam_RenderPassRankBlur`: it is a type-6 node with literal input 3 and reference input `RenderPassRank`. Thus its graph is `RenderPassRank + 3`. The StageBlur child connects its `eParam_RenderPassRank` input to this state output. This proves the parameter path:

`Superstack state RenderPassRank` → `eParam_RenderPassRankBlur = RenderPassRank + 3` → `StageBlur.eParam_RenderPassRank` → copy/H/V rank outputs.

### Consequence for runtime rank values

The blur widget's own PBW parameter default `eParam_RenderPassRank=2102` is a local default, while the parent state explicitly connects that input to `RenderPassRank + 3`. Therefore 2102 must not be blindly treated as the effective StageBlur base rank when the parent connection is active. The PBX literals 30001–30007 remain separately observed scene defaults; the PBW connection graph establishes how rank overrides are formed, but it does not by itself establish the runtime value of the parent `RenderPassRank` input or whether the PBX literals are replaced in every execution mode.

### Rank expressions now resolved

- Copy: base rank (direct parameter reference).
- H1/V1/H2/V2/H3/V3: base rank + 1/+2/+3/+4/+5/+6.
- Parent StageBlur base: parent `RenderPassRank` + 3.

Operator identification is based on the type-6 node's use in arithmetic-shaped geometry expressions in the same serialized state graph. The raw serialized node records remain available in the source PBW and can be rechecked independently.

## 13. RAMSES allocator call-path inspection: dimensions are caller-supplied, not inferred from PBX names

Disassembly of `RendererLocal::createOffscreenBuffer(OffscreenBufferType, size_t, size_t)` at ELF virtual address `0xE8B90` confirms that the two size arguments are retained as width/height and passed to `Offscreen::init(width, height, format, ...)`. The method does not derive a scale from a Superstack resource name in the inspected body. Therefore any exact production dimensions must be recovered at the call site that supplies those two arguments, or from the PBX/runtime descriptor that creates the corresponding buffers.

`RenderPipelineStage::recreateBuffers(size_t, size_t)` at `0xDA548` also receives width and height as arguments and uses them when creating RAMSES render buffers. The disassembly shows the render-buffer creation call receives those dimensions, along with fixed enum/flag arguments at the call site. This is evidence for a viewport/dimension-driven renderer path, but it is not yet a join to the `superstack_offscreen_horizontal` / `superstack_offscreen_vertical` names. No production Superstack dimensions or scaling factors are claimed from this generic method.

### Current allocation evidence boundary

- Proven: RAMSES renderer allocation functions accept explicit width/height inputs; dimensions are supplied by their callers.
- Proven: the generic `BlurPass::initializePassResources()` path separately creates two half-size intermediate buffers, as documented in Section 3.
- Not proven: that generic `BlurPass` or `RenderPipelineStage::recreateBuffers()` is the allocator used for the PBX-named Superstack targets.
- Not recovered: the call site or serialized runtime descriptor that maps the two Superstack target names to concrete width/height values and a symbolic pixel format.

The next useful reverse-engineering target is therefore the caller chain into `RendererLocal::createOffscreenBuffer()` (and the scene/resource loader that registers named offscreen buffers), not another attempt to infer dimensions from StageBackground model size or the unrelated panel inverse-screen uniform.

## 14. OffscreenBuffer parameters in ExternalSceneWrapper: a separate allocation interface, not yet joined to Superstack

A broader scan of the existing runtime PBW export found the generated widget definition at:

`runtime/pbw/.../widgetasset/external_scene_wrapper/widget.pbw`

Its `eWidgetType_ExternalSceneTouchable` declares `eParam_OffscreenBufferId`, `eParam_OffscreenBufferWidth`, and `eParam_OffscreenBufferHeight`. The same widget exposes `contentParams` for `hmi_externalContentParams`, forwarding `eParam_OffscreenBufferWidth` and `eParam_OffscreenBufferHeight` alongside widget width/height and texture offsets. This is direct evidence that the MGU22 widget framework has a parameterized external-scene offscreen-buffer interface, with an explicit ID and dimensions.

This does **not** establish that the production Superstack blur targets use this interface. The Superstack PBX names are `superstack_offscreen_horizontal` and `superstack_offscreen_vertical`; no parent-widget binding from those names to this ExternalSceneWrapper interface has been found in the hydrated exports. The ExternalSceneWrapper definition is therefore a framework lead, not a source of Superstack dimensions.

### Updated evidence boundary

- Proven: the generic ExternalSceneWrapper widget supports an offscreen-buffer ID plus width and height parameters, and forwards width/height through external-content parameters.
- Not proven: any binding from StageBlur or its two named ping-pong targets to ExternalSceneWrapper.
- Still unresolved: the concrete caller/registration that allocates the two production Superstack targets and the values supplied for their dimensions.

A repository-wide search for the exact Superstack target names found only the already-decoded production blur PBX files in the hydrated local exports. The `display_3to1/scene_base_superstack` directory in the checked-in filesystem still contains only Git LFS pointer blobs (PBW blob SHA `3ad32d5ce03d0f3675cc7d0e026c16ef082b0d8a`, PBX blob SHA `aece9ce4a0392b021536e0940a8a48733b366004`), not usable scene payloads. Those pointers do not reveal dimensions or allocation metadata.


## 15. Livecar external-scene example: offscreen dimensions can be supplied by runtime metadata

A concrete consumer of the ExternalSceneWrapper/external-content mechanism is the `assetDB/EEW/myvehicle/livecar_parking/widget.pbw` asset in the existing runtime PBW export. Its generated `eWidgetType_Generate` graph contains an `ExtractExternalContentData` function backed by `hmi_getExternalContentData`. The function outputs `ExternalContentId`, `ExternalSceneId`, `OffsceenBufferId`, `OffsceenBufferWidth`, and `OffsceenBufferHeight` (spelling as serialized in this PBW).

The same widget keeps two separate width paths:

- `OffscreenBufferWidth_External` is a type-35 logic node with two serialized inputs (literal values 2 and 1); it is passed to the `convertFOV` function together with `custom_FovH`.
- `OffscreenBufferWidth_Vehicle` references `VehicleScene_Resolution_Width`, itself derived from the vehicle-scene/display-cluster content path.

This confirms a real MGU22 use of external-content metadata carrying offscreen buffer dimensions, distinct from the vehicle scene resolution. It does **not** by itself resolve the exact width formula (type-35 operator semantics have not been independently proven here), and it does not connect these values to `blur_superstack_background` or the two Superstack ping-pong targets.

### Why this matters to the remaining Superstack investigation

The renderer dimensions may originate upstream in a content/scene registration interface rather than in the PBX pass records. The next search should therefore include external-content registration and metadata producers, while preserving the distinction between that vehicle-rendering example and the Superstack blur graph. No numerical Superstack dimensions are inferred from the livecar example.

## 16. External-content metadata is a shared vehicle-scene contract

The follow-up scan across the hydrated runtime PBW set found the same serialized external-content outputs in several independent consumers, not only livecar_parking:

- widget/eWidgetType_ExternalSceneWrapper.pbw
- widget/vehicle.pbw
- widget/TirePressure.pbw
- widget/LT_PreviewTable_Vehicle_HotSpot.pbw
- widgetasset/scene_vehicle_render/widget.pbw
- assetDB/EEW/myvehicle/livecar_parking/widget.pbw

Each contains the hmi_getExternalContentData / ExtractExternalContentData contract and the serialized fields ExternalSceneId, OffsceenBufferId, OffsceenBufferWidth, and OffsceenBufferHeight (including the OEM misspelling Offsceen). The same result is present in multiple independent runtime-export snapshots, so it is not an isolated node introduced by one targeted asset extraction.

Two additional PBW logic records provide a useful structural cross-check:

- TirePressure.pbw and LT_PreviewTable_Vehicle_HotSpot.pbw each expose a node named VehicleOffscreenBufferSize, logic type ID 20, with two inputs referencing OffsceenBufferWidth and OffsceenBufferHeight.
- livecar_parking.pbw exposes OffscreenBufferWidth_External as logic type ID 35, with a reference to OffsceenBufferWidth and two serialized scalar inputs (2 and 1); the result feeds convertFOV together with custom_FovH.

The repeated contract is strong evidence that the external-content API is a general vehicle-scene integration interface. The type-20 node is structurally a width/height pair consumer, but its exact output representation is not named here without decoding the operator implementation. Likewise, type 35 remains unresolved; its serialized inputs alone are insufficient to assert division, multiplication, or any particular formula.

### Impact on Superstack target-size recovery

This strengthens the external-content route as a candidate place to look for runtime buffer dimensions, but it does not close the Superstack join. The discovered consumers belong to vehicle-rendering / external-content widgets; no evidence currently binds their OffsceenBufferId values to superstack_offscreen_horizontal or superstack_offscreen_vertical. The next decisive artifact is the implementation or registration side of hmi_getExternalContentData (or its metadata producer), not further extrapolation from the vehicle-scene consumers.

## 17. Producer-side search boundary for hmi_getExternalContentData

A targeted binary/text scan was run across the available extracted runtime trees (`work_mgu22-native-climate-shell`, `research_prototyping-blur-runtime-export`, and `research_mgu22-resource-id-joins`) for `hmi_getExternalContentData`, `ExternalContentData`, `OffsceenBufferWidth`, and `OffsceenBufferHeight`. The exact function string and output-field strings resolve only in the six PBW consumers listed in Section 16. No matching JavaScript, QML, Lua, XML, shared-library, or other producer-side implementation was present in the extracted corpus.

The available runtime export is therefore consumer/resource-side evidence, not a complete HMI executable image. The separate RAMSES ELF sample bundle contains renderer libraries and is not the HMI content-metadata service implementation; searching those samples does not establish a producer for this API. The PBW function name is an imported HMI function contract, not evidence that the implementation is embedded in the widget asset.

### What is needed to close the producer join

1. The HMI framework/plugin binary that registers or implements `hmi_getExternalContentData` (or its symbol/string table and call sites).
2. The external-content registration database/configuration consumed by that function, including records keyed by `ExternalContentId` / `ExternalSceneId` and their offscreen buffer descriptors.
3. A runtime trace or a concrete registration record whose `OffsceenBufferId` can be matched to the Superstack target IDs. No such ID mapping is present in the currently hydrated PBW/PBX assets.

### Conclusion

The external-content API is now established as a repeated MGU22 vehicle-scene contract, but its producer and backing metadata store are outside the current export. It is not technically justified to derive StageBlur allocation dimensions from the vehicle-scene API until the missing producer/registration evidence is obtained. The production Superstack's two ping-pong target dimensions and scale coefficients remain unresolved; the prototype 0.5/0.25 values remain specific to `blur_buffer_4pass`.


## 18. Full-filesystem HMI executable and external-content registration search

A renewed inspection of the canonical branch's full filesystem tree found the HMI executable and its loader/configuration companions, which were not present in the previously hydrated renderer/PBW analysis subset:

- `ivi_fs/rootfs/usr/bin/Hmi8` — Git LFS object, SHA-256 `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`, size 276,330,896 bytes.
- `ivi_fs/rootfs/usr/lib/hmi/applet/plugins.txt` — Git LFS object, SHA-256 `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`, size 1,909 bytes.
- `ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml` — Git LFS object, SHA-256 `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171`, size 1,404 bytes.
- `ivi_fs/rootfs/usr/share/hmi/data/ro/project.ini` — Git LFS object, SHA-256 `41fc16a6b01735bfcc0db56c56d6e6db31aa406b6873886126f9bdb59bebb531`, size 5,938 bytes.

The repository README independently identifies Hmi8, applet XML, and plugins.txt as LFS objects; GitHub's file API currently returns only their pointer text. Thus the existence and exact object identities are verified, but their payload contents have not yet been inspected in this pass.

The Hmi8 ELF analysis workflow was extended on this research branch to emit two additional focused artifacts from the exact verified Hmi8 object:
- `Hmi8.external-content-strings.txt`: strings matching HMI external/scene API, Offsceen/Offscreen buffer, scene registration/registry and external-content naming patterns.
- `Hmi8.external-content-symbols.txt`: dynamic ELF symbols matching external-content/scene registration and offscreen-buffer patterns.

The next extraction should hydrate these four exact LFS objects (Hmi8, plugins.txt, car_climate.xml, project.ini) and analyze them together. Hmi8 is the primary candidate for the implementation/registration of `hmi_getExternalContentData`; plugins.txt and applet XML can identify which HMI plugin owns the API, while project.ini is a candidate for the HMI data-root or scene/configuration mapping. These are candidate roles, not yet proven ownership or a confirmed external-scene table.

### Evidence boundary

- Confirmed: the four exact paths, LFS object hashes, and byte sizes above; the Hmi8 analysis workflow now searches the binary for the external-content API family.
- Not yet confirmed: whether the function is implemented in Hmi8 itself or a loaded plugin; the name/location/schema of the external-scene registration table; any mapping from an external-content record to `superstack_offscreen_horizontal` / `superstack_offscreen_vertical`.
- No production Superstack dimensions or scale coefficients are inferred from the livecar vehicle-scene contract.


## 19. Hmi8 directly contains the external-content API and offscreen-buffer manager

The focused artifact from the verified 276,330,896-byte Hmi8 LFS object was downloaded and inspected. This closes the producer-side search boundary stated in Section 17: the HMI executable itself contains both the generated HMI function implementation and a dedicated external-scene/offscreen-buffer manager. This is stronger than merely finding a plugin candidate or a matching string.

### Direct implementation evidence in the ELF symbol table

readelf -Ws Hmi8 reports the following defined global functions (addresses are ELF virtual addresses; sizes are bytes):

| Symbol / demangled role | Address | Size |
|---|---:|---:|
| cppscript_common_id8::hmi_getExternalContentData::execute(...) | 0x4fc2d80 | 860 |
| CHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer(...) | 0x58d8c60 | 188 |
| CHmiExternalSceneOffscreenBufferManager::getEntry(widget-id) | 0x58d92e0 | 332 |
| CHmiExternalSceneOffscreenBufferManager::initializeOffscreenBuffer(...) | 0x58d942c | 1120 |
| CHmiExternalSceneOffscreenBufferManager::validateOffscreenBufferData(...) | 0x58d988c | 408 |
| CHmiExternalSceneOffscreenBufferManager::getOffscreenBufferData(content-id,...) | 0x58d9a24 | 516 |
| CHmiExternalSceneOffscreenBufferManager::getOffscreenBufferData(widget-id,...) | 0x58d9e2c | 536 |
| RamsesResourceFactory::createOffscreenBuffer(...) | 0x522efc8 | 196 |
| RamsesClientService::createOffscreenBuffer(...) | 0x5169000 | 1564 |
| RamsesExternalSceneLink::updateBufferLink(...) | 0x5203820 | 1004 |

The ELF also contains the class/interface and plugin-registration symbols:
- CHmiExternalSceneOffscreenBufferManager
- IHmiExternalSceneOffscreenBufferManager
- THmiPluginProxy<CHmiExternalSceneOffscreenBufferManager,...>
- THmiPluginUsage<IHmiExternalSceneOffscreenBufferManager>
- CHmiPluginRegistrationAuto<CHmiExternalSceneOffscreenBufferManager,...>
- registerExternalSceneOffscreenBufferManager()
- CGfxWidgetExternalScene and RamsesExternalSceneLink

The strings and symbol records therefore establish that Hmi8 contains the executable implementation of hmi_getExternalContentData, an external-scene offscreen-buffer manager, plugin registration machinery, and the RAMSES buffer/linking path. The earlier conclusion that the producer was outside the available executable corpus is superseded.

### Loader/configuration cross-check

The exact LFS payloads for plugins.txt, car_climate.xml, and project.ini were also hydrated and read:
- plugins.txt lists the applet bundles, including car_climate.xml, car_vehicle.xml, car_parking.xml, and car_tirepress.xml.
- car_climate.xml registers the climate applet bundle and its services under applet ID 0x00000205. It does not itself declare the external-scene manager.
- project.ini defines ID8 display profiles and data-root inheritance. In particular, the 1920×720 Rueko profile comments out the 720-pixel height and sets resolution_height=640 as a 3:1 asset workaround. This is a separate HMI profile setting; it is not evidence for the StageBlur offscreen-target dimensions.

These loader files identify the applet bundle catalogue and display-profile configuration, but they do not contain the external-content registration records or a scene-to-buffer mapping.

### What remains to decode

A second targeted ELF-analysis pass has been added to the same research-branch workflow. It will disassemble the exact functions listed above, especially:
1. hmi_getExternalContentData::execute — to recover its input arguments, manager lookup key, output fields, and failure/default behavior.
2. initializeOffscreenBuffer and validateOffscreenBufferData — to recover the stored descriptor fields, validation constraints, and any dimension normalization.
3. getOffscreenBufferData overloads — to identify the lookup keys (widget, content, scene) and whether records are indexed by more than one ID.
4. RamsesClientService::createOffscreenBuffer and RamsesExternalSceneLink::updateBufferLink — to trace the dimensions into the actual renderer allocation and content-link operation.

The remaining Superstack question is narrower now: identify where the manager's records are populated and whether any record's offscreen-buffer ID is the same ID consumed by superstack_offscreen_horizontal / superstack_offscreen_vertical. No such ID match or production scale coefficient has been established yet.


### Additional source-level clues embedded in Hmi8 strings

The ELF retains source-path strings identifying the implementation files from the ID8 build:
- sdk/framework/lib/hmiwidget/CHmiExternalSceneOffscreenBufferManager.cpp
- sdk/framework/lib/hmigraphiccore/gal/internal/ramses/RamsesExternalSceneLink.cpp
- sdk/framework/lib/hmiwidget/CGfxWidgetExternalScene.cpp

It also retains the manager's registration log format:

registered offscreen buffer. name=%s contentId=%lu sceneId=%lu bufferId=%u width=%u height=%u depthBuffer=%s stencilBuffer=%s lazyInit=%s

This is direct evidence that the manager's registered record includes at least a name, content ID, scene ID, buffer ID, width, height, depth-buffer flag, stencil-buffer flag, and lazy-initialization flag. It gives the exact field set to test against the OffscreenBufferData structure during disassembly. It does not disclose any particular runtime record values.

Other retained log strings describe the external-scene lifecycle: subscribing by external scene ID, consumer ID and buffer ID; setting the offscreen buffer on the scene link; and linking/unlinking a buffer to a consumer content ID and consumer ID. This confirms the manager-to-RamsesExternalSceneLink join is mediated by IDs, not inferred from matching resource names.

The source paths are build/debug strings only; the source files themselves have not been recovered from this filesystem dump.


### Symbol-table refinement: manager lookup keys and setup overloads

A second pass over the Hmi8 dynamic symbol table distinguishes the manager's overloads by typed identifier. The executable exposes lookup entry points keyed by Widget ID, Content ID, and Scene ID; these are separate overloads and must not be treated as interchangeable identifiers. It also exposes two `setupOffscreenBuffer` overloads: a short overload taking `displaycluster::ContentID` and a full overload taking typed ContentId and SceneId values.

| Method | ELF address | Size | What the symbol proves |
|---|---:|---:|---|
| `getEntry(widget-id)` | `0x58d92e0` | 332 | Widget-keyed lookup exists |
| `getEntry(content-id), const` | `0x58d8d20` | 260 | Content-keyed lookup exists |
| `getEntry(content-id)` | `0x58d8e24` | 324 | Mutable content-keyed lookup exists |
| `getEntry(scene-id), const` | `0x58d8f68` | 268 | Const scene-keyed lookup exists |
| `getEntry(scene-id)` | `0x58d9080` | 324 | Mutable scene-keyed lookup exists |
| `getEntry(widget-id), const` | `0x58d91c4` | 272 | Const widget-keyed lookup exists |
| `setupOffscreenBuffer(widget, displaycluster::ContentID, SceneID, width, height, ...)` | `0x58d8c60` | 188 | Short setup entry point exists |
| `setupOffscreenBuffer(widget, ContentIdType, SceneIdType, width, height, ...)` | `0x58da230` | 1408 | Full typed setup implementation exists |

These are symbol-table facts only. The exact mapping between the overloads, the `OffscreenBufferData` field offsets, and the IDs stored for any specific Superstack resource still requires instruction-level analysis. The targeted disassembly workflow now includes the manager's lookup and setup paths; its output has not yet been obtained, so no field offsets or dimension transformations are claimed here.


## 20. OffscreenBufferData layout and exact dimension handoff recovered from Hmi8

The successful focused disassembly artifact from workflow run #11 (head `8124c8910b497bea93e7294bbbab504c79d6cd4e`) permits a first instruction-level reconstruction of the external-scene buffer descriptor. This supersedes the earlier statement that only the field names were known.

### Confirmed descriptor offsets

The full `setupOffscreenBuffer(widgetId, contentId, sceneId, width, height, clearMode, depthBuffer, stencilBuffer, lazyInit)` implementation at `0x58da230` constructs an `OffscreenBufferData` record. Its copy into the manager's vector at `0x58da588`–`0x58da5cc` and subsequent reads in `initializeOffscreenBuffer` establish:

| Offset | Width | Meaning | Evidence |
|---|---:|---|---|
| `+0x00` | 8 bytes | widget identifier | compared by widget-keyed lookup |
| `+0x08` | 8 bytes | content identifier | copied from the typed ContentId argument and compared by content-keyed lookup |
| `+0x10` | 8 bytes | scene identifier | copied from the typed SceneId argument and compared by scene-keyed lookup |
| `+0x18` | 4 bytes | offscreen width | setup stores width here; initializer loads it as first dimension |
| `+0x1C` | 4 bytes | offscreen height | setup stores height here; initializer loads it as second dimension |
| `+0x20` | 4 bytes | created offscreen buffer ID/result | initializer tests this slot and stores create result here |
| `+0x50` | 1 byte | depth-buffer flag | copied from setup argument; used as allocator input |
| `+0x51` | 1 byte | stencil-buffer flag | copied from setup argument |
| `+0x52` | 1 byte | initialized-state flag | set after successful initialization; distinct from the `lazyInit` argument |

The scene ID is passed as a typed setup argument and used in scene-keyed lookup/registration. The record's remaining fields at `+0x28`–`+0x4F` include internal callback/clear-mode/clear-colour data; their full semantic names are not yet established and are intentionally not guessed.

### Dimensions are passed through unchanged

The `setupOffscreenBuffer` body saves the incoming `uint32 width` and `uint32 height` arguments and stores them directly at record offsets `+0x18` and `+0x1C` (instructions `0x58da4fc` and `0x58da500` prepare the pair; `0x58da594` writes it to the record).

`initializeOffscreenBuffer` then executes `ldp w1, w2, [x19, #0x18]` at `0x58d9550`, forwarding those two values to the buffer-creation callback. It stores the returned ID at `+0x20` (`0x58d9584`). There is no arithmetic scale operation on width or height in this path.

The next layer, `RamsesResourceFactory::createOffscreenBuffer` at `0x522efc8`, passes the dimensions into `RamsesClientService::createOffscreenBuffer` at `0x5169000`. The client service loads the two uint32 dimensions from its GLM vector argument (`0x5169074`) and passes them as the width/height arguments to `ramses::RamsesRenderer::createOffscreenBuffer` (`0x5169078`–`0x5169080`). This is direct evidence of a width/height pass-through from the HMI descriptor to the RAMSES renderer API, not a 0.5/0.25 scale calculation.

### Lazy initialization semantics

The third boolean in the full setup signature controls whether `initializeOffscreenBuffer` is called immediately (`0x58da524`–`0x58da538`). The byte at record offset `+0x52` is instead set to 1 after successful creation (`0x58d95cc`–`0x58d95d0`) and is checked by later initialization attempts. It is therefore an initialized-state marker, not a stored copy of the `lazyInit` argument.

### HMI function output shape

`hmi_getExternalContentData::execute` (`0x4fc2d80`) obtains the manager interface and emits five result slots: three identifier-like values through the generic variant conversion helper (indices 0, 1, 2), followed by two uint32 values (indices 3, 4). This matches the five-field PBW consumer contract already observed in `livecar_parking`: external content ID, external scene ID, offscreen buffer ID, offscreen width, and offscreen height. The manager implementation now explains where the dimensions and created buffer ID originate.

### Remaining join to production Superstack

This establishes how any registered external-scene buffer obtains its actual pixel dimensions, but it does not yet prove that `superstack_offscreen_horizontal` or `superstack_offscreen_vertical` is registered through this manager. No matching Superstack content ID, scene ID, or buffer ID has yet been recovered. The production Superstack target sizes therefore remain unresolved until the call sites/registration records are joined to those PBX sampler/output names.

## 21. Hmi8 setup-call scan and plugin-interface boundary

The successful workflow #12 artifact (47570526933, head 0806bb5fcb4413ecd74226dbcc922d0727b441a5) adds the full CGfxWidgetExternalScene update/resource/lifecycle paths and the manager registration routine.

### What the static call scan establishes

A whole-Hmi8 disassembly scan for direct AArch64 bl instructions targeting either full typed setupOffscreenBuffer (0x58da230) or the short ContentID overload (0x58d8c60) returned an empty output file. This is a narrow negative result: there are no direct branch-with-link call sites matching those exact addresses in the emitted scan. It does not exclude indirect calls, function-pointer dispatch, calls from other loaded ELF objects, or runtime-generated registration.

The function registerExternalSceneOffscreenBufferManager() at 0x58da044 is a plugin registration/lifetime path. It obtains a plugin registration handle and performs indirect virtual dispatch through the registered interface. Its body does not itself populate a named Superstack record or provide dimensions for the StageBlur targets.

### Newly recovered API boundary

The same artifact contains:
- CGfxWidgetExternalScene::updateInternal() at 0x5a50e40, calling updateResources(), updateAppearance(), and updateBlendMode().
- CGfxWidgetExternalScene::freeResource() at 0x5a4f050 and onRemovedFromScene() at 0x5a4fef0, showing the external-scene widget lifecycle.
- RamsesExternalSceneLink::requestExternalScene() and assignToBuffer(), plus updateBufferLink(), which connect the widget's external scene to a buffer/consumer.
- hmi_getExternalContentData output conversion helper at 0x4fc3120: the generated function calls it for result indices 0, 1, and 2, then separately converts indices 3 and 4 as 32-bit values. This supports the five-output contract (content ID, scene ID, buffer ID, width, height).

The source-path strings embedded in Hmi8 name CHmiExternalSceneOffscreenBufferManager.cpp, CGfxWidgetExternalScene.cpp, and RamsesExternalSceneLink.cpp. They do not identify the external component that supplies setup descriptors.

### Next binary target

The next pass targets CGfxUtility::createOffscreenBuffer (0x535d260) and CGfxWidgetExternalScene::initExternalInterface (0x5a5426c) in Hmi8, and hydrates the small companion libsharkgfx.so object (239,736 bytes; LFS SHA-256 493ca0ae3c2ca855f322d87915ca629dea5f07c5d6c6840921a51af605370b5b). The purpose is to determine whether the graphics utility or companion library provides the indirect registration/descriptor producer and whether its symbols expose a bridge to the manager.

### Superstack evidence boundary unchanged

Nothing in workflow #12 ties a manager record's content/scene/buffer IDs to superstack_offscreen_horizontal or superstack_offscreen_vertical. The two production StageBlur targets remain two logical ping-pong resources, but their allocated pixel dimensions and scale coefficients remain unknown. The newly added companion-library analysis is pending; no dimensions are inferred from the external-scene vehicle widgets or from the separate prototype blur graph.