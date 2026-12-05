# GalLoader PBX scale application to offscreen resources (2026-12-06)

## Scope and artifacts

Focused Hmi8 disassembly:
- Workflow [47578439209](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47578439209), artifact `mgu22-galloader-render-target-sizing`, artifact ID `15956614383`.
- Renderer-buffer follow-up: workflow [47578763207](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47578763207), artifact `mgu22-ramses-render-buffer-create`, artifact ID `15957448078`.

Inspected:
- `GalLoader::readRenderBuffer(HmiScenegraph::TBitmap const&)` at ELF VA `0x51A50C0`;
- `GalLoader::readRenderTarget(HmiScenegraph::TRenderTarget const&)` at ELF VA `0x51A6B00`;
- `RamsesRenderBuffer::create()` at `0x5262010`;
- `RamsesRenderTarget::create()` at `0x5263168`.

## 1. TBitmap scale and dimension-source selectors

In `GalLoader::readRenderBuffer`:
- the `TBitmap` flags are read from `bitmap + 0x10`;
- when the optional scale flag (bit 14) is present, the float scale is loaded from `bitmap + 0x78`;
- otherwise the scale defaults to `1.0`;
- explicit width and height are optional fields at `bitmap + 0x54` and `bitmap + 0x58` (presence flags bits 5 and 6);
- when explicit dimensions are present, the loader multiplies them by the scale and converts the results to unsigned integer dimensions;
- when explicit dimensions are absent, fields at `bitmap + 0x6c` and `bitmap + 0x70` select the dimension sources. The selected source value is multiplied by the scale and converted with `fcvtzu` (unsigned truncation).

For the Superstack bitmap declarations in `scene_base_superstack/scene.pbx`:
- field 13 (width-source selector) = `1`;
- field 14 (height-source selector) is absent and therefore defaults to `0`;
- field 15 (scale) = `0.25`.

The loader's switch maps selector `1` to the value retrieved using data-object ID `0x10003`, and selector `0` to the value retrieved using data-object ID `0x10002`. Therefore the Superstack bitmap size calculation is directly supported as:

```text
bufferWidth  = trunc(dataObject[0x10003] × 0.25)
bufferHeight = trunc(dataObject[0x10002] × 0.25)
```

For `default_offscreen_bitmap`, the same selectors are present but scale is `1.0`, so its dimensions are the unscaled values from those two data objects.

The loader also queries IDs `0x10006`–`0x10009` for additional viewport-related geometry. Hmi8 contains the names `ViewportOffsetProviderId` and `ViewportSizeProviderId`; the precise numeric mapping of this second group is still to be confirmed. Do not confuse those four geometry components with the two selected dimension-source IDs `0x10002` and `0x10003`.

## 2. TRenderTarget has an independent scale path

In `GalLoader::readRenderTarget`:
- the `TRenderTarget` flags are read from the message;
- when its optional scale flag (bit 10) is present, the float is loaded from `renderTarget + 0x68`;
- otherwise it defaults to `1.0`;
- the loader obtains viewport-related geometry through provider IDs `0x10006` through `0x10009`;
- it applies the target's scale to the relevant geometry values before converting them to integer coordinates;
- explicit target width/height fields are optional at `renderTarget + 0x5c` and `renderTarget + 0x60` (presence flags bits 7 and 8).

The bitmap and render-target protobuf messages therefore have separate scale fields and separate loader paths. In the Superstack SceneBase PBX both horizontal/vertical bitmap declarations and their matching render-target records encode `0.25`; the default offscreen bitmap/target encode `1.0`. These are parallel resource/target scales, not evidence that the two 0.25 values should be multiplied together into 0.0625.

## 3. Actual buffer allocation

`GalLoader::readRenderBuffer` sets the selected integer width and height on the render-buffer resource through virtual setter calls. `RamsesRenderBuffer::create()` then reads the stored width/height and calls `ramses::Scene::createRenderBuffer` with those dimensions. No additional scale is applied in `RamsesRenderBuffer::create()`.

`RamsesRenderTarget::create()` assembles a Ramses render target from its existing render-buffer resources. It is not the function that allocates the individual offscreen buffers.

## 4. Relation to the actual Superstack PBX

For `scene_base_superstack/scene.pbx`:
- `superstack_offscreen_horizontal` → `superstack_offscreen_bitmap_horizontal`, scale 0.25;
- `superstack_offscreen_vertical` → `superstack_offscreen_bitmap_vertical`, scale 0.25;
- `default_offscreen` → `default_offscreen_bitmap`, scale 1.0.

The PBX entries do not specify explicit width/height values. Their width/height selectors and scale therefore drive the loader's provider-based fallback path.

## 5. Remaining unknown: the absolute values of data objects 0x10002/0x10003

The Hmi8 symbol scan found:
- `CGfxWidgetScene::updateDefaultViewport()` reads size and offset from scene transform nodes and updates the `GalScene` default viewport;
- `GalScene::setDefaultViewportSize(glm::ivec2)` stores that size;
- Hmi8 contains `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`, `eParam_DefaultViewportSize`, `ViewportSizeProviderId`, and `ViewportOffsetProviderId`.

The remaining join is to prove that data objects `0x10003` and `0x10002` are respectively the width and height components of the default viewport (or another named screen-size provider), then recover their actual integer values.

Do not substitute prototype blur dimensions, logical panel design size, or renderer BlurPass intermediate dimensions for these runtime values.

## 6. Next steps

1. Inspect `CGfxWidgetScene::initExternalInterface()` and its constructor to identify the binding from `SYSTEM_GRAPHIC_SCREEN_VIEWPORT` to the default viewport transform nodes.
2. Map data-object IDs `0x10002` and `0x10003` to named size components, and confirm their relation to `GalScene::getDefaultViewportSize()`.
3. Recover the concrete integer values supplied by the system viewport provider or its configuration.

Absolute pixel dimensions remain open until step 3 is supported by evidence.
