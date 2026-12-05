# RAMSES viewport-to-buffer sizing path (2026-12-06)

## Scope

This is a focused function-level continuation using the already extracted renderer ELF artifacts. It does not re-run the ELF inventory or repeat the Hmi8 external-content manager scan.

Primary artifacts:
- `libshark.plugin.renderer.ramses.so` from workflow `47576294921`.
- `libsharkcore.so` from workflow `47576294921`.
- Superstack target scale evidence: `SCENE_BASE_SUPERSTACK_OFFSCREEN_SCALE_2026-12-06.md`.

## 1. Viewport structure and exact pixel conversion

In `libsharkcore.so`, `shark::plugins::viewport::toAbsolute(Viewport const&, Viewport&)` begins at ELF VA `0x8a9b0`.

The function reads:
- float at `Viewport + 0x00`;
- float at `Viewport + 0x04`;
- float at `Viewport + 0x08`;
- float at `Viewport + 0x0c`;
- unsigned display width at `Viewport + 0x10`;
- unsigned display height at `Viewport + 0x14`.

It converts the two unsigned display dimensions to float, multiplies the first normalized pair by display width/height and the second normalized pair by display width/height, then converts the results to unsigned integers with `fcvtzs`.

The input layout is therefore consistent with:
```text
Viewport.x              float @ +0x00
Viewport.y              float @ +0x04
Viewport.width          float @ +0x08
Viewport.height         float @ +0x0c
Viewport.displayWidth   uint  @ +0x10
Viewport.displayHeight  uint  @ +0x14
```

The output layout places absolute width/height in the first two 32-bit fields and absolute x/y in the next two fields. Thus the proven conversion is:

```text
absoluteWidth  = trunc(normalizedWidth  × displayWidth)
absoluteHeight = trunc(normalizedHeight × displayHeight)
absoluteX      = trunc(normalizedX      × displayWidth)
absoluteY      = trunc(normalizedY      × displayHeight)
```

This is the exact runtime conversion used by the renderer. It does not itself contain a fixed screen resolution.

## 2. RenderPipelineStage allocates buffers at the absolute viewport size

In `libshark.plugin.renderer.ramses.so`:

- `RenderPipeline::initializeRenderStages()` begins at `0xDC410`.
- It obtains the camera's `CameraParams`, calls `toAbsolute` on its leading `Viewport` data, and loads the resulting absolute width/height from the first two output words at stack offsets `+0x88/+0x8c`.
- It passes those dimensions as the two size arguments to `RenderPipelineStage::RenderPipelineStage(..., size_t, size_t, ...)` at `0xDC524`.
- The constructor begins at `0xDADEC`; it preserves those two arguments in `x23/x24` and forwards them unchanged to `RenderPipelineStage::recreateBuffers(size_t,size_t)` at `0xDAFB4`.
- `RenderPipelineStage::recreateBuffers` begins at `0xDA548`; it uses the supplied dimensions directly in calls to `ramses::Scene::createRenderBuffer` (including call sites at `0xDA830` and `0xDA8E4`).

No extra 0.25 multiplication occurs inside `recreateBuffers`. Any downscale must already be represented in the normalized viewport or be applied by another caller before this stage receives its dimensions.

## 3. Blur pass also sizes its buffers from CameraParams::Viewport

`RenderPipeline::setupBlurPass()` begins at `0xDB490`.

It:
1. obtains the camera's `CameraParams`;
2. calls `toAbsolute` on its leading `Viewport`;
3. reads absolute width/height from the first two 32-bit output words;
4. calls `RenderPipelineStage::recreateBuffers(width,height)` on stage 0;
5. obtains the two stage render buffers and passes them to `BlurPass::setup`.

`RenderPipeline::cleanViewport(CameraParams&)` begins at `0xDB7E0`; it recalculates the absolute viewport and refreshes the render buffers when the viewport changes.

This is structurally compatible with a two-buffer blur path, but it is not yet a name-resolved join to `superstack_offscreen_horizontal` and `superstack_offscreen_vertical`. Do not assume the generic BlurPass stage is the allocator for those PBX targets until the scene/pipeline linkage is proven.

## 4. Relation to the Superstack PBX coefficient

The common `scene_base_superstack/scene.pbx` independently defines both named Superstack offscreen targets at scale 0.25, with the default offscreen target at scale 1.0.

A plausible allocation formula, **conditional on the PBX scale being applied to the camera viewport**, is:

```text
SuperstackTargetWidth  = trunc(displayWidth  × 0.25)
SuperstackTargetHeight = trunc(displayHeight × 0.25)
```

The renderer code proves the `Viewport → absolute pixels → RenderBuffer` conversion. The PBX proves the two targets' 0.25 scale. The remaining missing join is proof that this PBX scale populates the `CameraParams::Viewport.width/height` used by the Superstack blur pipeline.

## 5. Remaining unknowns

Not yet established:
- the code that constructs/populates `CameraParams::Viewport` for the Superstack SceneBase;
- the runtime values of `Viewport.displayWidth` and `Viewport.displayHeight` for this scene;
- whether the `RenderPipeline::setupBlurPass` two buffers are exactly the two named PBX Superstack targets.

The common ID8 `system_constants.pbconst` was checked separately and contains no SuperStack width/height or system graphic screen width/height definitions. It is not the missing numeric source.

## 6. Next targeted step

Resolve the `shark::plugins::viewport::IViewport` provider and the creator/updater of `CameraParams`. The renderer's `RendererLocal::init` accepts both `CameraParams` and `IViewport`; `World::init` stores both, and the renderer pipeline later reads the viewport from `CameraParams`. The next focused analysis is the `libsharkcommonapi.so` interface library, followed only if necessary by the Hmi8 symbol/call boundary for the concrete viewport provider.

Until that join is complete, report the scale as `0.25 × default viewport`, not an invented absolute pixel size.
