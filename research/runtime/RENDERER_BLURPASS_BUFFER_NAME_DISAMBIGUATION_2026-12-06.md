# Renderer BlurPass buffer-name disambiguation (2026-12-06)

## Finding

The generic `shark::plugins::renderer::ramses::BlurPass` path examined in `RAMSES_VIEWPORT_TO_OFFSCREEN_SIZING_2026-12-06.md` creates its own internal buffers. It is not yet a name-resolved match for the PBX targets `superstack_offscreen_horizontal` and `superstack_offscreen_vertical`.

Evidence from the same renderer ELF SHA-256 `c4b654dabca30f0c296374f71c915b73fa5d8cad3730506e1264d4ee2c6f4c75`:

- `BlurPass::initializePassResources()` calls `ramses::Scene::createRenderBuffer` with the string at ELF/file offset `0x165310`.
- The string at `0x165310` is `blurIntermediate1`.
- A second `createRenderBuffer` call uses the string at `0x165328`, which is `blurIntermediate2`.
- Related strings include `BlurPassSubPassRT` at `0x1652f8`, `blurTex` at `0x165668`, `horizontalBlur` at `0x165670`, and `blurPass` at `0x16ee70`.
- The two internal buffers are created at half the dimensions of the input stage render buffer in `BlurPass::initializePassResources()`.

The renderer's generic BlurPass therefore has an internal two-buffer chain named `blurIntermediate1/2`. These names do not match the two PBX render-target names. Do not equate this generic BlurPass allocation with the Superstack PBX targets without a separate call/resource join.

## Consequence for the Superstack investigation

The earlier `Viewport → toAbsolute → RenderPipelineStage::recreateBuffers` path remains useful for understanding renderer viewport sizing, but it is not sufficient evidence for the absolute dimensions of `superstack_offscreen_horizontal/vertical`.

The more direct next path is now the Hmi8 Gal scene/render-pass bridge:
- `CGfxWidgetScene::updateDefaultViewport`;
- `GalScene::setDefaultViewportSize`;
- `GalRenderPass::setViewportSize`;
- `RamsesRenderPass::setViewportSize`;
- `RamsesResourceFactory::createOffscreenBuffer`;
- `RamsesClientService::createOffscreenBuffer`.

These functions are being disassembled in a focused Hmi8 workflow. The Hmi8 symbol/string scan has already confirmed the identifiers `ViewportSizeProviderId`, `ViewportSizeConsumerId`, `eParam_DefaultViewportSize`, and `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`.

## Source artifact

Workflow [47577837456](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47577837456), artifact `mgu22-renderer-blur-resource-names`, artifact ID `15956119317`, digest `sha256:3962cbc7f4762760363f7d495d18c8d6c5aca68d4e978cc7e3bc47f7a135b9db`.

This was a small .rodata lookup only; no renderer functions or PBX assets were reprocessed.
