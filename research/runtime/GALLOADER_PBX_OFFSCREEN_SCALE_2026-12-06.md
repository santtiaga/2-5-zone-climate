# GalLoader PBX scale application to offscreen resources (2026-12-06)

## Scope and artifacts

Focused Hmi8 disassembly:
- Workflow [47578439209](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47578439209), artifact `mgu22-galloader-render-target-sizing`, artifact ID `15956614383`.
- Hmi8 LFS object SHA-256 recorded in the artifact.

Inspected:
- `GalLoader::readRenderBuffer(HmiScenegraph::TBitmap const&)` at ELF VA `0x51A50C0`;
- `GalLoader::readRenderTarget(HmiScenegraph::TRenderTarget const&)` at ELF VA `0x51A6B00`;
- `RamsesRenderTarget::create()` at `0x5263168`;
- `RamsesRenderTarget::setWidth/setHeight/setSamples`.

## 1. TBitmap scale is read directly by GalLoader

In `GalLoader::readRenderBuffer`:
- the `TBitmap` flags are read from `bitmap + 0x10`;
- when the optional scale flag (bit 14) is present, the float scale is loaded from `bitmap + 0x78`;
- otherwise the scale defaults to `1.0`;
- explicit width and height are optional fields at `bitmap + 0x54` and `bitmap + 0x58` (presence flags bits 5 and 6);
- when explicit dimensions are present, the loader multiplies them by the scale and converts the results to unsigned integer dimensions;
- when explicit dimensions are absent, it obtains viewport-related values through Gal data-object lookups and applies the same scale to the relevant dimensions before integer conversion.

The lookup sequence includes provider IDs `0x10006`, `0x10007`, `0x10008`, and `0x10009`. The loader reads a scalar value from each returned data object. This matches the Hmi8 identifiers `ViewportOffsetProviderId` and `ViewportSizeProviderId`, although the exact numeric-to-component mapping (offset x/y versus size width/height) is not yet proven. The function also queries ID `0x10002` for a separate property; it should not be treated as a viewport dimension without further evidence.

## 2. TRenderTarget has an independent scale path

In `GalLoader::readRenderTarget`:
- the `TRenderTarget` flags are read from the message;
- when its optional scale flag (bit 10) is present, the float is loaded from `renderTarget + 0x68`;
- otherwise it defaults to `1.0`;
- the loader obtains viewport-related geometry through provider IDs `0x10006` through `0x10009`;
- it applies the target's scale to the relevant geometry values before converting them to integer coordinates;
- explicit target width/height fields are optional at `renderTarget + 0x5c` and `renderTarget + 0x60` (presence flags bits 7 and 8).

The bitmap and render-target protobuf messages therefore have separate scale fields and separate loader paths. In the Superstack SceneBase PBX both horizontal/vertical bitmap declarations and their matching render-target records encode `0.25`; the default offscreen bitmap/target encode `1.0`. These are parallel resource/target scales, not evidence that the two 0.25 values should be multiplied together into 0.0625.

## 3. Relation to the actual Superstack PBX

For `scene_base_superstack/scene.pbx`:
- `superstack_offscreen_horizontal` → `superstack_offscreen_bitmap_horizontal`, scale 0.25;
- `superstack_offscreen_vertical` → `superstack_offscreen_bitmap_vertical`, scale 0.25;
- `default_offscreen` → `default_offscreen_bitmap`, scale 1.0.

The PBX entries do not specify explicit width/height values. Therefore the loader's viewport-provider fallback path is relevant for these resources.

The supported relative-size conclusion is:

```text
Superstack bitmap width/height  = trunc(relevant default viewport size × 0.25)
Default offscreen width/height  = trunc(relevant default viewport size × 1.0)
```

The render-target records independently apply their matching 0.25/1.0 scale to viewport geometry. The exact mapping of provider components to width and height remains to be verified before treating the formula as a complete pixel calculation.

## 4. RenderTarget is not the final buffer allocator

`RamsesRenderTarget::create()` assembles a Ramses render target from its existing render-buffer resources. It does not itself create the offscreen render buffers. The actual buffer resource path is through `RamsesRenderBuffer::create()` and its width/height state. `GalLoader::readRenderBuffer` sets the buffer's dimensions through virtual setter calls after calculating the scaled dimensions.

## 5. Remaining unknown: the default viewport's absolute integer size

The Hmi8 symbol scan found:
- `CGfxWidgetScene::updateDefaultViewport()` reads size and offset from scene transform nodes and updates the `GalScene` default viewport;
- `GalScene::setDefaultViewportSize(glm::ivec2)` stores that size;
- Hmi8 contains `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`, `eParam_DefaultViewportSize`, `ViewportSizeProviderId`, and `ViewportOffsetProviderId`.

The exact mapping of provider IDs `0x10006`–`0x10009` to viewport size/offset components, and the actual integer values supplied by the screen-viewport provider, are not yet proven.

Do not substitute prototype blur dimensions, logical panel design size, or renderer BlurPass intermediate dimensions for this default viewport.

## 6. Next steps

1. Inspect `RamsesRenderBuffer::create()` and its size setters to close the actual allocation call.
2. Inspect `CGfxWidgetScene::initExternalInterface()` and its constructor to identify the binding from `SYSTEM_GRAPHIC_SCREEN_VIEWPORT` to the default viewport transform nodes.
3. Map provider IDs `0x10006`–`0x10009` to named size/offset components.
4. Recover the concrete default viewport width/height from the system provider or its configuration.

Absolute pixel dimensions remain open until step 4 is supported by evidence.
