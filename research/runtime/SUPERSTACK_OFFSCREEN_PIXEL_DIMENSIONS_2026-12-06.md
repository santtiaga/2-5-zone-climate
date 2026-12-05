# SuperStack offscreen render-target pixel dimensions (2026-12-06)

## Result

The two production SuperStack render targets in `scene_base_superstack/scene.pbx` use the same explicit semantic dimensions and scale:

- `superstack_offscreen_horizontal`: `ScreenWidth × ScreenHeight × 0.25`
- `superstack_offscreen_vertical`: `ScreenWidth × ScreenHeight × 0.25`

The bitmap attachments repeat the same width/height semantics and 0.25 scale. The dimensions are therefore equal for the horizontal and vertical targets; they are two blur-pass targets, not differently oriented aspect-ratio buffers.

The absolute pixel dimensions depend on the selected HMI display profile:

| HMI profile | HMI `resolution_width × resolution_height` | SuperStack target pixels |
|---|---:|---:|
| `config.bmw_id8_display14_9_2880x960` | 2880 × 960 | **720 × 240** |
| `config.bmw_id8_display12_3_1920x720_Rueko` | 1920 × 640 | **480 × 160** |

Important: the 12.3-inch profile is named for a physical 1920×720 display, but its actual HMI render configuration sets `resolution_height=640`; the 720 value is commented out because the profile explicitly applies a workaround to use 3:1 assets on 1920×720 displays. Do not calculate 480×180 for this profile.

The embedded `MGU22_Coding.txt` snapshot in this filesystem selects `wide_display`, 2880×960, size 1490, display config index 21. Thus the filesystem's own coding snapshot corresponds to **720×240**. This is a repository coding snapshot, not a live readout of a user's vehicle coding. For a G31/12.3-inch 1920×720 target, the matching HMI profile yields **480×160**.

## 1. Resource identity and PBX values

The previously unhydrated resources were extracted from:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/display_3to1/widgetasset/scene_base_superstack/`

- `widget.pbw`: 85 bytes, SHA-256 `79dd3c0cc6e55d68a405d83f28ae7b7621fcda03733565b1195d17e4986a6408`.
- `scene.pbx`: 874 bytes, SHA-256 `5b0a1416b27085cad1396161e46a22f9cab0791f182c918209b376068b2a8bb2`.

The PBW identifies a generated `SceneBase` resource and references `scene.ptx`; it does not contain absolute pixel dimensions.

In `scene.pbx`, the bitmap declarations and render-target records are joined by name:

| Render target | Bitmap attachment | Bitmap scale (PBX field 15) | Target scale (PBX field 11) |
|---|---|---:|---:|
| `default_offscreen` | `default_offscreen_bitmap` | 1.0 | 1.0 |
| `superstack_offscreen_horizontal` | `superstack_offscreen_bitmap_horizontal` | 0.25 | 0.25 |
| `superstack_offscreen_vertical` | `superstack_offscreen_bitmap_vertical` | 0.25 | 0.25 |

For both SuperStack bitmap declarations:
- PBX field 12 = 0
- PBX field 13 = 1
- PBX field 15 = 0.25

For both SuperStack render-target records:
- PBX field 8 = 0
- PBX field 9 = 1
- PBX field 11 = 0.25

The same scale is independently recorded on the bitmap attachment and its render target. These are parallel size descriptions of the attachment and target; they are not multiplied sequentially to produce 0.0625.

## 2. Protobuf field-to-structure mapping

The mapping was verified from the generated protobuf parsers in `Hmi8`, rather than inferred from the PBX field numbers.

### TBitmap

`HmiScenegraph::TBitmap::_InternalParse`, Hmi8 VA `0xd337da0`:

- protobuf field 12 is validated by `TESemanticValue_IsValid` and stored at object offset `+0x6c`;
- protobuf field 13 is validated by `TESemanticValue_IsValid` and stored at `+0x70`;
- protobuf field 15 (fixed32 float) is stored at `+0x78`.

The consumer `GalLoader::readRenderBuffer`, Hmi8 VA `0x51a50c0`, reads those same offsets as width semantic, height semantic and scale.

### TRenderTarget

`HmiScenegraph::TRenderTarget::_InternalParse`, Hmi8 VA `0xd3366a0`:

- protobuf field 8 is validated by `TESemanticValue_IsValid` and stored at `+0x5c`;
- protobuf field 9 is validated by `TESemanticValue_IsValid` and stored at `+0x60`;
- protobuf field 11 (fixed32 float) is stored at `+0x68`.

The consumer `GalLoader::readRenderTarget`, Hmi8 VA `0x51a6b20`, reads these fields to calculate the target width and height.

The generated `TESemanticValue` enum descriptor contains `ScreenWidth` and `ScreenHeight` as its first two values (0 and 1). The SuperStack PBX values therefore select screen width for the horizontal dimension and screen height for the vertical dimension.

## 3. Runtime allocation formula

### Bitmap attachment

`GalLoader::readRenderBuffer` obtains the `ISystemPropertyService` plugin interface (the Hmi8 string `ISystemPropertyService` is at VA `0xd3eb1f8`). It queries the typed property identifiers:

- `0x01000002` — screen width
- `0x01000003` — screen height

For the PBX semantic selectors 0 and 1, the loader multiplies the retrieved values by the bitmap scale at `TBitmap + 0x78`, converts the results to unsigned integers with `fcvtzu`, and passes them to the `GalRenderBuffer` width/height setters.

In formula form:

```text
bitmap_width  = uint32(ScreenWidth  × bitmap_scale)
bitmap_height = uint32(ScreenHeight × bitmap_scale)
```

### Render target

`GalLoader::readRenderTarget` performs the corresponding calculation from `TRenderTarget + 0x5c`, `+0x64` and `+0x68`, using the same `ISystemPropertyService` identifiers.

```text
target_width  = uint32(ScreenWidth  × target_scale)
target_height = uint32(ScreenHeight × target_scale)
```

Both SuperStack targets use `ScreenWidth`, `ScreenHeight`, and scale 0.25. The bitmap and target dimensions therefore agree.

### Actual Ramses resource creation

- `RamsesRenderBuffer::create`, Hmi8 VA `0x5262010`, reads the width and height from the Gal render-buffer interface and passes them to `ramses::Scene::createRenderBuffer` at `0x5262250`.
- `RamsesRenderTarget::create`, Hmi8 VA `0x5263168`, assembles the attached Ramses render buffers into a `RenderTargetDescription` and calls `ramses::Scene::createRenderTarget`.

This closes the path from PBX semantic fields to the dimensions supplied to the actual Ramses render-buffer allocation.

A separate `RamsesResourceFactory::createOffscreenBuffer` / `RamsesClientService::createOffscreenBuffer` API also exists in Hmi8, but it is not the PBX `TRenderTarget → RamsesRenderBuffer → RamsesRenderTarget` allocation path established here. It must not be used as evidence for these two named SuperStack targets.

## 4. Where ScreenWidth and ScreenHeight come from

`CHmiHeadunitMainApplication::generateWindowInformation`, Hmi8 VA `0x4f8ef60`, reads the HMI config keys:

- `resolution_width` (string VA `0xd3ea6f0`)
- `resolution_height` (string VA `0xd3ea708`)

It converts the retrieved values to unsigned integers and returns them as the display width and height.

Its caller, `CHmiHeadunitMainApplication::initGalWindowConfig`, Hmi8 VA `0x4f8f864`, calls `generateWindowInformation` at `0x4f8fadc`. It then queries the same `ISystemPropertyService` typed identifiers used by `GalLoader`:

- at `0x4f8fc08`, property `0x01000002` is compared with the configured width at `[x19 + 0x38]`;
- at `0x4f8fc3c`, property `0x01000003` is compared with the configured height at `[x19 + 0x3c]`.

If they differ, the function updates the corresponding property through the delegate traversal path. Thus the screen dimensions used by `GalLoader` are synchronized with the selected HMI config's `resolution_width` and `resolution_height`, rather than inferred from a blur prototype or a physical panel label.

## 5. Display-profile-specific absolute dimensions

### 14.9-inch wide display

The repository's `MGU22_Coding.txt` snapshot contains:

- `DISPLAY_VARIANT = wide_display`
- `DISPLAY_RES_WIDTH = 2880`
- `DISPLAY_RES_HEIGHT = 960`
- `DISPLAY_SIZE = 1490`
- `DISPLAY_CONFIG_INDEX = 21`

The matching HMI loader section `config.bmw_id8_display14_9_2880x960` specifies `resolution_width=2880` and `resolution_height=960`, with matching 2880×960 / 14.9-inch coding flags.

Therefore:

```text
2880 × 0.25 = 720
 960 × 0.25 = 240

superstack_offscreen_horizontal = 720 × 240
superstack_offscreen_vertical   = 720 × 240
```

### 12.3-inch 1920×720 physical display

The matching HMI loader section `config.bmw_id8_display12_3_1920x720_Rueko` specifies:

```text
resolution_width=1920
#resolution_height=720
# !!! workaround to use 3to1 assets on 1920x720 displays. Remove when 8to3 is ready !!!
resolution_height=640
```

Therefore:

```text
1920 × 0.25 = 480
 640 × 0.25 = 160

superstack_offscreen_horizontal = 480 × 160
superstack_offscreen_vertical   = 480 × 160
```

The 720-pixel physical panel height is not the configured render height for this profile. A 480×180 result would be incorrect for this HMI configuration.

## 6. Anti-duplication / excluded paths

This conclusion does not use:
- `prototyping_blur` values to infer SuperStack dimensions;
- prototype blur pass sizes or the `blur_buffer_4pass` output;
- display panel physical dimensions in place of HMI `resolution_width/height`;
- the separate `RamsesResourceFactory::createOffscreenBuffer` API as a proxy for PBX render-target allocation.

The following previously completed investigations were reused rather than repeated:
- Hmi8 external-scene manager setup and registration;
- RAMSES renderer ELF offscreen API;
- SuperStack base PBX extraction and scale join;
- Hmi8 viewport and render-target allocation paths;
- TBitmap and TRenderTarget protobuf field mapping;
- display profile and MGU22 coding snapshot inspection.

No code in `main` or `work/mgu22-native-climate-shell` was changed. Findings are confined to `research/mgu22-research-consolidation`.
