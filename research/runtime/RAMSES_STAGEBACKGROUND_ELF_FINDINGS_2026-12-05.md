# RAMSES renderer → StageBackground: ELF findings (2026-12-05)

## Scope and provenance

This report is based on the successful GitHub Actions run **Temporary MGU22 RAMSES renderer ELF analysis**, run ID `47556601544`, branch `research/mgu22-research-consolidation`, head `36e66a656ccb924eda448bfd2ff71817184421aa`.

Artifact: `mgu22-ramses-renderer-elf-analysis`, artifact ID `15947514930`, 8,567,968 bytes, SHA-256 digest reported by GitHub:
`76c2686f7b06ab4578ac2fdeb80e6ea40b0dee0e5aa5445d5071fa148e981093`.

The three hydrated ARM64 ELF objects and their SHA-256 values:

| Object | Build ID | SHA-256 |
|---|---|---|
| `libramses-logic.so.1` | `4baeb046971d9a89450a4058f71ef23c0ba2f827` | `5f7449bde6dabc7d4d2cdcfe7b556de1541f7fb5f74c5813c13c1e77fc25863a` |
| `libramses-shared-lib-wayland-ivi-egl-es-3-0.so.27.0` | `4cc858997556dd9412d89f691cbcbc3c860b2420` | `0d8b6b236cbf195464253255f8482f66ea8659d78dabe7ebb457565117fe5f1d` |
| `libshark.plugin.renderer.ramses.so` | `d9860c8bb99b28ed2b96cb86360601aa5c30d8d4` | `c4b654dabca30f0c296374f71c915b73fa5d8cad3730506e1264d4ee2c6f4c75` |

All three are ELF64, little-endian, AArch64 shared objects. This is direct binary metadata, not an inference from filenames.

## Confirmed runtime topology

The DT_NEEDED chain gives a concrete split:

- `libshark.plugin.renderer.ramses.so` depends on the shared RAMSES Wayland/EGL/GLES renderer library and Shark runtime components (`libsharkgfx.so`, `libsharkcore.so`, `libsharkcoredata.so`), plus Assimp and Boost filesystem.
- `libramses-logic.so.1` depends on the same shared RAMSES renderer library.
- The shared RAMSES library links EGL/GLES, GBM, Wayland/IVI, LZ4, DLT, CommonAPI/vsomeip and BMW RAMSES/remote-content SOME/IP stub/proxy libraries.

This establishes that the Shark renderer plugin and Ramses Logic are separate consumers of the same lower-level RAMSES runtime. The ELF dependency list alone does **not** establish which process owns a given StageBackground object or the exact IPC call sequence.

## Strong renderer API evidence

The renderer plugin exports the following demangled symbols (addresses are ELF virtual symbol values):

| Address | Exported symbol | What the symbol proves |
|---|---|---|
| `0x00db490` | `RenderPipeline::setupBlurPass()` | An explicit blur-pass setup routine exists in the renderer plugin. |
| `0x00d7140` | `RenderPipeline::applyStageTexture(..., Stage, UniformInput&, bool)` | Stage textures are applied to a RAMSES uniform input. |
| — | `RenderPipeline::getStageForRenderTarget(...)` / `getStagesForRenderTarget(...)` | The pipeline associates one or more stages with a render target. |
| — | `RenderPipeline::bindShaderUniforms(..., RenderTarget)` | Shader uniforms are bound in a render-target-aware path. |
| `0x00cbd80` | `OffscreenCamera::init(unsigned long)` | Offscreen camera initialization is an explicit operation. |
| `0x00c8df0` | `OffscreenCamera::swapBuffers()` | The offscreen camera supports buffer swapping. |
| `0x00c8eac` | `OffscreenCamera::swapBuffer()` | A single-buffer swap operation is also exposed. |
| — | `Offscreen::init(width,height,Format,bool)` | Offscreen resources are initialized with dimensions and a format argument. |
| — | `Offscreen::createDmaOffscreenBuffer(width,height,...)` | A DMA-backed offscreen buffer creation path exists. |
| — | `Offscreen::mappedMemory()`, `bufferAccess()`, `startBufferAccess()`, `endBufferAccess()` | The plugin has explicit offscreen buffer access/mapping lifecycle operations. |
| — | `createTexturedQuadMeshNode(..., RenderTarget, ..., TexturedUniformInputs&, ...)` | Textured quad nodes can be created against an optional render target. |
| — | `Effect::setUniform(name, float/int/vec/mat/texture)` | Runtime effect uniforms support scalar, vector, matrix and texture values. |

Important: these exported names prove the existence of the APIs and code paths, but not their call order, actual dimensions, format chosen for StageBackground, or whether a given path is used by the ID8 blur prototype. Those require disassembly/call-site analysis and resource-to-runtime joins.

## Logic-engine evidence

`libramses-logic.so.1` exports the LogicEngine object model and operations:

- `createLuaScript`, `createLuaModule`, `createLuaInterface`
- `createAnimationNode`, `createTimerNode`
- `createDataArray`
- `createRamsesAppearanceBinding`, `createRamsesRenderPassBinding`, `createRamsesRenderGroupBinding`, `createRamsesMeshNodeBinding`, `createRamsesNodeBinding`, `createRamsesCameraBinding`
- `link`, `linkWeak`, `unlink`, `update`, `loadFromFile`, `loadFromBuffer`

This supports a two-layer model: LogicEngine provides graph/script/animation and bindings into Ramses scene objects; Shark's renderer plugin provides stage/render-target/offscreen and shader-uniform operations. It does not yet prove that the PBW graph's PBW/PBX values are passed through a particular LogicEngine node.

## StageBackground / prototyping_blur resource join

The consolidated filesystem contains the actual ID8 prototype resource family at:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/prototyping_blur/`

Resource variants found in the Git tree:

- `widgetasset/blit_default/`
- `widgetasset/blur_buffer_4pass/`
- `widgetasset/blur_buffer_motion/`
- `widgetasset/blur_window/`
- `widgetasset/scene_base/`
- `widgetasset/tablet_shadow/`
- `widget/ImportPopupBackgroundOverlay.pbw`
- `widget/scene.pbw`

The top-level ID8 widget resources also include:

- `.../id8/widget/StageBackground.pbw`
- `.../id8/widget/ImportStageBackground.pbw`

The Git tree entries for these PBW/PBX/RES files are Git LFS pointers (roughly 127–130 bytes in the Git tree), not the decoded payloads. Therefore, the presence and resource-family structure are confirmed, but no numeric PBW/PBX graph parameters are asserted in this report.

## Evidence-based StageBackground render model

The following is the narrowest model supported by both the ID8 resource family and exported runtime API:

1. StageBackground is represented by an ID8 widget resource and an import counterpart.
2. The prototype supplies multiple render-resource variants, including an explicit `blur_buffer_4pass` family and a `blur_buffer_motion` family, plus blit and window variants.
3. The renderer plugin has a `RenderPipeline::setupBlurPass` routine, render-target-to-stage lookup, stage-texture-to-uniform binding, textured quad creation and offscreen camera/buffer lifecycle APIs.
4. Thus, a multi-pass offscreen blur pipeline is a well-supported hypothesis for `blur_buffer_4pass`; however, exact pass count, source/destination dimensions, pixel formats, scale ratios, filter kernels and the StageBackground call path remain unproven until PBW/PBX/RES payloads and the renderer call sites are decoded.

Do not translate the directory name `blur_buffer_4pass` into a confirmed four-GPU-pass implementation without checking its scene graph and effect references.


## First ARM64 disassembly pass: setupBlurPass

The successful artifact was disassembled with LLVM's AArch64 decoder (not merely string-scanned). Function entry: `0x00db490`; observed direct control/data flow:

- The function obtains a camera object and its `CameraParams`, then calls `toAbsolute(Viewport)`. The returned viewport width and height are passed to the stage-0 `RenderPipelineStage::recreateBuffers(width,height)` path.
- It queries `RenderPipeline::stage(Stage::...)` with enum value `0` before recreating that stage's buffers.
- It reads a signed byte at `CameraParams + 0xf8`, multiplies it by 1000 and adds 400 (`signed_byte * 1000 + 400`). The resulting integer is passed into BlurPass construction. The semantic meaning of that CameraParams byte is not identified yet; do not label it as a scale factor or pixel dimension until the structure layout/callers are recovered.
- If the blur-pass object does not yet exist, the function constructs a `BlurPass` (allocation size 0x338) with renderer, Ramses scene and that computed integer. It then obtains two RenderBuffer shared pointers from the stage-0 object and calls `BlurPass::setup(bufferA, bufferB)`.
- Immediately after setup, it calls `BlurPass::setBlurStrength(1.0f)`.
- A separate fallback branch constructs a `RenderPipelineStage` for enum value `7` (allocation size 0xf0) and inserts/replaces it in the render-target stage collection. This is not enough to identify the stage's semantic name.

This is a significant runtime connection: the blur pass is not just a static PBW effect label. The renderer pipeline owns a BlurPass object, initializes it from two RenderBuffer objects associated with a render-target stage, and sets a runtime strength value of exactly 1.0. The function also derives a blur-construction integer from a camera parameter byte. Still unknown: what that byte represents, actual buffer width/height/format, number and order of GPU draw passes inside BlurPass::setup/render, and whether StageBackground selects this exact pipeline path.

The source-level call graph established from the disassembly is therefore:

```text
CameraParams + absolute Viewport
       |                         signed byte at +0xf8
       |                                  |
       v                                  v
Stage(0).recreateBuffers(w,h)     blurArg = signedByte*1000 + 400
       |                                  |
       +------ two RenderBuffers ----------+
                         |
                         v
                BlurPass::setup(A,B)
                         |
                         v
                setBlurStrength(1.0)
```

The `Stage(7)` fallback stage is a distinct branch and must not be conflated with the blur-pass's two input buffers.


## Second ARM64 disassembly pass: stage texture binding

Disassembled `RenderPipeline::applyStageTexture` at `0x00d7140`:

- The method resolves the requested pipeline stage from its enum argument, then checks an optional renderer feature flag. If a feature is present and disabled, it skips texture binding.
- For an active stage, it selects one of two texture-sampler members from the stage object: object offsets `+0x80` or `+0x90`, selected by the final boolean argument.
- It then calls Ramses `Appearance::setInputTexture(UniformInput, TextureSampler)` using the supplied uniform input.

This directly confirms the runtime bridge between a pipeline stage's texture sampler and a shader appearance uniform. Combined with `setupBlurPass`, the evidence now connects: render-target stage → offscreen render buffers / blur pass → selected stage sampler → named shader uniform input. The boolean is proven to select between two sampler slots, but their semantic labels (e.g. previous/current, horizontal/vertical, ping/pong) are not yet known.


## Full BlurPass topology recovered from initializePassResources

The disassembly of `BlurPass::initializePassResources()` at `0x92d68` resolves the actual topology. It contains **four** calls to `BlurPass::SubPass::init()`, not two. The function creates exactly two intermediate Ramses RenderBuffers, then wires the four subpasses as follows:

| Subpass | Source | Target | Direction uniform |
|---|---|---|---|
| 0 | incoming RenderBuffer A (`BlurPass + 0x48`) | `blurIntermediate1` (`+0x68`) | not assigned by the common setup block |
| 1 | `blurIntermediate1` (`+0x68`) | `blurIntermediate2` (`+0x78`) | `horizontalBlur = 1` |
| 2 | `blurIntermediate2` (`+0x78`) | `blurIntermediate1` (`+0x68`) | `horizontalBlur = 0` |
| 3 | `blurIntermediate1` (`+0x68`) | incoming RenderBuffer B (`+0x58`) | not assigned by the common setup block |

The source/target joins are direct calls to `SubPass::setSource()` and `SubPass::setTarget()` in the four initialization blocks. The middle passes are explicitly distinguished by the integer uniform named `horizontalBlur`: the first receives 1, the second 0. This confirms a separable horizontal/vertical Gaussian blur sequence with two ping-pong intermediate buffers, bounded by two outer subpasses. The fragment shader asset string is `shaders/gaussianBlur.frag`; the other effect/shader resource string is `shaders/textured.frag`.

The two intermediate buffers are created at:

- width = `incomingRenderBuffer.getWidth() >> 1`
- height = `incomingRenderBuffer.getHeight() >> 1`

Both `createRenderBuffer()` calls pass the same enum tuple: `ERenderBufferType=0`, `ERenderBufferFormat=4`, `ERenderBufferAccessMode=1`, sample count `0`. Their exact names are `blurIntermediate1` and `blurIntermediate2`. The numeric enum values are recorded verbatim; the format enum's symbolic name is not yet mapped, so this report does not guess whether it is RGBA8/RGBA16F or another format.

The blur pass also binds a vec4 uniform named `color` to (1,1,1,1) on the first subpass appearance, and another vec4 on the fourth subpass appearance to (0.75,0.75,0.75,1.0). These are distinct from `blurStrength`, which is set to 1.0 by the outer setup path. The significance of the fourth-pass tint/alpha vector requires shader inspection before interpreting it as opacity or color correction.

### Updated graph

```text
Incoming A (full-size stage buffer)
  → SubPass 0
  → blurIntermediate1 (half width × half height)
  → SubPass 1 [horizontalBlur = 1]
  → blurIntermediate2 (half width × half height)
  → SubPass 2 [horizontalBlur = 0]
  → blurIntermediate1 (half width × half height)
  → SubPass 3
  → Incoming B (full-size stage buffer)

BlurPass strength = 1.0
```

This is a four-subpass separable Gaussian blur pipeline with two half-resolution ping-pong buffers. It is stronger evidence than the directory label `blur_buffer_4pass`: the four subpasses and their source/target wiring are explicit in executable code. What remains unproven is whether the StageBackground PBW/PBX graph selects this renderer BlurPass instance, and which incoming stage buffers correspond to its visible background.

## Offscreen initialization API: limits of current recovery

The exported `Offscreen::init(width,height,Format,bool)` wrapper selects a DMA-backed path based on the boolean and passes a fourcc value to `initDmaOffscreenBuffer`: `0x42473432` for the false branch and `0x34324241` for the true branch (the constants are preserved as integer values here; the FourCC interpretation and format mapping require endianness-aware confirmation). This is a separate DMA offscreen API and must not be confused with the two Ramses `RenderBuffer` objects owned by BlurPass. The BlurPass intermediate-buffer format remains the numeric Ramses enum value 4.

## Next reverse-engineering steps

1. Hydrate only the StageBackground and prototype resources (not the full filesystem): StageBackground/ImportStageBackground PBWs, prototype `scene.pbw`, and each variant's `widget.pbw`, `scene.pbx`, `effects.res`, `meshes.res`, and `.ids`.
2. Decode resource IDs and join them to the PBW object graph; identify which prototype variants are actually referenced by StageBackground.
3. Disassemble `RenderPipeline::setupBlurPass`, `applyStageTexture`, `Offscreen::init` and `OffscreenCamera::init`; recover dimensions, format enum mapping, buffer count and scale calculation from instructions and call sites.
4. Search the renderer binary for call sites / references to the blur stage and compare with the PBW/PBX effect names and uniform IDs.
5. Only after steps 1–4, update the numeric `PBW → global parameters → uniforms` mapping and write a renderer specification.

## Evidence boundary

No exact StageBackground numeric values, offscreen sizes, texture formats, downscale coefficients, blur kernel weights or runtime call order are claimed yet. The findings above are reproducible from the successful ELF artifact and the consolidated Git tree.

## Cross-check against hydrated ID8 PBW/PBX resources

A subsequent LFS resource join has identified three separate blur-related implementations. See [ID8_STAGEBACKGROUND_PBW_RESOURCE_JOIN_2026-12-05.md](ID8_STAGEBACKGROUND_PBW_RESOURCE_JOIN_2026-12-05.md) for the full PBW/PBX trace.

- The ID8 `StageBackground.pbw` resolves its background asset to `deliveries/background/Stage/id8_Background_Stage`. The Superstack state separately adds a `StageBlur` asset whose ID is `blur_superstack_background` and imports `ImportStageBackground`.
- Production `blur_superstack_background` is a seven-pass graph (copy + three horizontal/vertical pairs) with a five-sample separable Gaussian shader. It is not the four-pass prototype.
- Prototype `prototyping_blur/widgetasset/blur_buffer_4pass` is a four-pass PBX graph with bitmap scale coefficients 0.5, 0.5, 0.25, 0.25 and four dedicated shader variants. Its kernel profiles are 3 taps per side-axis pass (kernel array length 3) for the first pair and 6 (kernel array length 6) for the second pair.
- The generic ELF `BlurPass` remains a third layer: its four SubPass objects and two half-size internal RenderBuffers are proven from code, but there is not yet a direct object/resource-ID join proving that it drives either PBW graph.

This distinction corrects a potential overgeneralization: the ELF's four-SubPass implementation must not be treated as proof that the production Superstack blur asset is a four-pass effect. The production PBW/PBX explicitly describes seven passes.
