# Hmi8 Gal viewport symbol boundary (2026-12-06)

## Scope

Focused symbol/string scan of the existing Hmi8 LFS object; no full Hmi8 disassembly was run in this pass.

Workflow [47577710443](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47577710443), artifact `mgu22-hmi8-viewport-symbol-scan`, artifact ID `15956677124`.

The separate `libsharkcommonapi.so` scan (workflow `47577643094`) contained no `IViewport`, `CameraParams`, `Viewport`, `DisplayInfo`, `RenderPipeline`, or offscreen API symbols/strings. The useful viewport-side implementation boundary is in Hmi8, not that library.

## Relevant Hmi8 symbols

| Function | ELF VA | Size |
|---|---:|---:|
| `GalCameraNode::getViewport()` | `0x521bfac` | 24 |
| `GalCameraNode::setViewport(glm::vec4)` | `0x521c140` | 56 |
| `GalScene::getDefaultViewportOffset()` | `0x521ab0c` | 24 |
| `GalScene::getDefaultViewportSize()` | `0x521ab40` | 24 |
| `GalScene::setDefaultViewportSize(glm::ivec2)` | `0x521ab60` | 52 |
| `GalScene::isDefaultViewportValid()` | `0x521aba0` | 40 |
| `GalRenderPass::setViewportSize(glm::ivec2)` | `0x5277604` | 24 |
| `GalRenderPass::setViewportSize(shared_ptr<IGalDataObject<glm::ivec2>>)` | `0x5277bb0` | 328 |
| `GalRenderPass::setViewportOffset(shared_ptr<IGalDataObject<glm::ivec2>>)` | `0x5277a68` | 328 |
| `RamsesRenderPass::setViewportSize(shared_ptr<IGalDataObject<glm::ivec2>>)` | `0x5270448` | 584 |
| `RamsesResourceFactory::createOffscreenBuffer(unsigned,unsigned,GalClearMode,bool,bool)` | `0x522efc8` | 196 |
| `RamsesClientService::createOffscreenBuffer(glm::uvec2,GalClearMode,unsigned,EDepthBufferType)` | `0x5169000` | 1564 |
| `CGfxWidgetScene::needDefaultViewportUpdate()` | `0x5368d4c` | 20 |
| `CGfxWidgetScene::updateDefaultViewport()` | `0x536c768` | 320 |

## Relevant identifiers

Hmi8 strings include:
- `ViewportSizeProviderId`
- `ViewportSizeConsumerId`
- `ViewportOffsetProviderId`
- `ViewportOffsetConsumerId`
- `eParam_DefaultViewportSize`
- `eParam_DefaultViewportOffset`
- `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`

These identifiers connect the PBX/HMI render-pass viewport configuration to a system-level screen viewport data source. This is a much more direct lead for the Superstack target dimensions than the generic renderer BlurPass.

## Current conclusion

The Hmi8 side has explicit Gal scene/render-pass viewport APIs and a system screen viewport property. The next step is to disassemble the listed functions and resolve:
1. how `CGfxWidgetScene::updateDefaultViewport` obtains `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`;
2. how `GalScene::setDefaultViewportSize` propagates that size;
3. how the `GalRenderPass::setViewportSize` data-object binding is created from PBX `eParam_DefaultViewportSize`;
4. whether the PBX target scale `0.25` is applied before `RamsesResourceFactory::createOffscreenBuffer`;
5. the actual integer screen viewport values supplied by the system property.

A focused function-disassembly and direct-BL cross-reference workflow is running as [47577914445](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47577914445). No absolute pixel dimensions are claimed yet.
