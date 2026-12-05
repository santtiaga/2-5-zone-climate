# GalLoader PBX scale application to offscreen resources (2026-12-06)

## Scope and artifacts

Focused Hmi8 disassembly:
- Workflow [47578439209](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47578439209), artifact `mgu22-galloader-render-target-sizing`, artifact ID `15956614383`.
- Hmi8 LFS object SHA-256 recorded in the artifact.

The inspected functions are:
- `GalLoader::readRenderBuffer(HmiScenegraph::TBitmap const&)` at ELF VA `0x51A50C0`;
- `GalLoader::readRenderTarget(HmiScenegraph::TRenderTarget const&)` at ELF VA `0x51A6B00`;
- `RamsesRenderTarget::create()` at `0x5263168`;
- `RamsesRenderTarget::setWidth/ setHeight/ setSamples`.

## 1. TBitmap scale is read directly by GalLoader

In `GalLoader::readRenderBuffer`:
- the `TBitmap` flags are read from `bitmap + 0x10`;
- when the optional scale flag (bit 14) is present, the float scale is loaded from `bitmap + 0x78`;
- otherwise the scale defaults to `1.0`;
- explicit width and height are optional fields at `bitmap + 0x54` and `bitmap + 0x58` (presence flags bits 5 and 6);
- when explicit dimensions are present, the loader multiplies them by the scale and converts the results to unsigned integer dimensions;
- when explicit dimensions are absent, it obtains the fallback viewport dimensions from Gal data-object providers and applies the same scale before conversion.

The two fallback provider lookups visible in this function use IDs `0x10002` and `0x10009`. Their symbolic mapping to the named viewport providers still needs confirmation, but the code establishes that the bitmap can inherit dimensions from the HMI viewport provider instead of carrying absolute width/height in PBX.

## 2. TRenderTarget has an independent scale path

In `GalLoader::readRenderTarget`:
- the `TRenderTarget` flags are read from the message;
- when its optional scale flag (bit 10) is present, the float is loaded from `renderTarget + 0x68`;
- otherwise it defaults to `1.0`;
- the loader obtains viewport geometry from provider IDs `0x10006` through `0x10009`;
- it applies the target's scale to the relevant dimensions/viewport values before converting them to integer coordinates.

Thus the bitmap and render-target protobuf messages have separate scale fields and separate loader paths. In the Superstack SceneBase PBX both horizontal/vertical bitmap declarations and their matching render-target records encode `0.25`; the default offscreen bitmap/target encode `1.0`. These are parallel resource/target scales, not evidence that the two 0.25 values should be multiplied together into 0.0625.

## 3. Relation to the actual Superstack PBX

For `scene_base_superstack/scene.pbx`:
- `superstack_offscreen_horizontal` → `superstack_offscreen_bitmap_horizontal`, scale 0.25;
- `superstack_offscreen_vertical` → `superstack_offscreen_bitmap_vertical`, scale 0.25;
- `default_offscreen` → `default_offscreen_bitmap`, scale 1.0.

The PBX entries do not specify explicit width/height values. Therefore the loader's fallback viewport-provider path is the relevant path for these resources.

The supported relative-size conclusion is now stronger than a static PBX observation:

```text
Superstack bitmap width  = trunc(default viewport width  × 0.25)
Superstack bitmap height = trunc(default viewport height × 0.25)
Default offscreen width  = trunc(default viewport width  × 1.0)
Default offscreen height = trunc(default viewport height × 1.0)
```

The render-target records independently apply their matching 0.25/1.0 scale to viewport geometry.

## 4. RenderTarget is not the final buffer allocator

`RamsesRenderTarget::create()` assembles a Ramses render target from its existing render-buffer resources. It does not itself create the offscreen render buffers. The actual buffer resource path is through `RamsesRenderBuffer::create()` and its width/height state; this function is the next renderer-side method to inspect.

## 5. Remaining unknown: the default viewport's absolute integer size

The Hmi8 symbol scan found:
- `CGfxWidgetScene::updateDefaultViewport()` reads the size and offset from scene transform nodes and updates the `GalScene` default viewport;
- `GalScene::setDefaultViewportSize(glm::ivec2)` stores that size;
- Hmi8 contains `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`, `eParam_DefaultViewportSize`, `ViewportSizeProviderId`, and `ViewportOffsetProviderId`.

The exact mapping of provider IDs `0x10002`, `0x10006`–`0x10009` to viewport size/offset components, and the actual integer values supplied by the screen-viewport provider, are not yet proven.

Do not substitute prototype blur dimensions, logical panel design size, or renderer BlurPass intermediate dimensions for this default viewport.

## 6. Next steps

1. Inspect `RamsesRenderBuffer::create()` and its size setters to close the actual allocation call.
2. Inspect `CGfxWidgetScene::initExternalInterface()` and its constructor to identify the binding from `SYSTEM_GRAPHIC_SCREEN_VIEWPORT` to the default viewport transform nodes.
3. Map provider IDs `0x10002`, `0x10006`–`0x10009` to named size/offset components.
4. Recover the concrete default viewport width/height from the system provider or its configuration.

Absolute pixel dimensions remain open until step 4 is supported by evidence.
