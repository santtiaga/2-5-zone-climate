# MGU22 render-target GPU parameters — investigation log

Binary identity for all traces in this note:

- `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/bin/Hmi8`
- SHA-256: `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`

Scope: determine color/renderbuffer format, depth/stencil attachment, sample count, and texture sampler filtering independently of already-established offscreen dimensions. Do not infer these values from dimensions or from similarly named renderer APIs.

## Confirmed implementation path

### GalRenderBuffer → RamsesRenderBuffer

`GalRenderBuffer` stores these fields:

| Field | Offset | Evidence |
|---|---:|---|
| width | 0x28 | getter/setter at 0x5278d28 / 0x5278d0c |
| height | 0x2c | getter/setter at 0x5278d60 / 0x5278d40 |
| samples | 0x30 | getter/setter at 0x5278dc0 / 0x5278dac |
| buffer type | 0x34 | getter/setter at 0x5278d80 / 0x5278d6c |
| pixel format | 0x38 | getter/setter at 0x5278da0 / 0x5278d8c |
| access mode | 0x3c | getter/setter at 0x5278de0 / 0x5278dcc |

Constructor at 0x5278dec initializes width, height, samples and buffer type to zero; pixel-format field to 15; access-mode field to 1. These are constructor defaults only, not proof of final values for SuperStack resources.

`GalRenderBuffer::validate` at 0x5278ca0 only checks width and height. It does not validate or establish samples, format, or attachment type.

`RamsesRenderBuffer::create` at 0x5262010 reads width, height, buffer type, pixel format, access mode, and samples through virtual getters, maps enum values, then calls:

`ramses::Scene::createRenderBuffer(width, height, bufferType, format, accessMode, samples, name)`

This proves samples and format are creation-time inputs. It does not yet establish their SuperStack values.

### Render target assembly

`RamsesRenderTarget::create` at 0x5263168 constructs a `ramses::RenderTargetDescription`, iterates its renderbuffer collection, and calls `RenderTargetDescription::addRenderBuffer` for each resolved renderbuffer. It then calls `Scene::createRenderTarget`.

Depth/stencil must therefore be established by the actual buffer types and attachments in the target description. The `discardFramebufferColor/Depth/Stencil` flags alone do not prove attachment existence.

### Separate offscreen-display API — do not conflate

`RamsesResourceFactory::createOffscreenBuffer` at 0x522efc8 calls `RamsesClientService::createOffscreenBuffer`, which calls `RamsesRenderer::createOffscreenBuffer` with dimensions, clear mode and an `EDepthBufferType`.

This is a distinct display offscreen-buffer API. Its depth enum must not be used as evidence for the attachments of the SuperStack `RamsesRenderTarget` assembled from `RamsesRenderBuffer` objects.

## Texture sampler path

`GalLoader::readSampler` at 0x51a1804 reads the texture sampling parameters from the scenegraph `TTexture` object:

| TTexture field | Offset | Loader |
|---|---:|---|
| filter parameter A | 0x34 | `readTextureFilter` at 0x519bb10 |
| filter parameter B | 0x38 | `readTextureFilter` at 0x519bb10 |
| wrap parameter A | 0x3c | `readTextureWrapMode` at 0x519bb40 |
| wrap parameter B | 0x40 | `readTextureWrapMode` at 0x519bb40 |

The values are copied into `GalSampler` and later passed through enum conversion in `RamsesSamplerInternal::createRamsesSampler<RamsesTexture2D>` at 0x5254960. That function calls `Scene::createTextureSampler(addressModeA, addressModeB, samplingMethodA, samplingMethodB, texture, mipmap flag, name)`.

Thus minification/magnification and wrap modes are scenegraph-resource inputs, not consequences of the renderbuffer size. Exact values still require extracting the relevant SuperStack `TTexture` records and decoding the enum conversions.

## Open items

1. Trace the concrete SuperStack render-target resource and each renderbuffer record to its setter values.
2. Resolve `bufferType` values into color/depth/stencil semantics from the enum mapping and actual resource records.
3. Resolve the actual `EPixelFormat` value for each attachment and map it to the RAMSES renderbuffer format.
4. Establish per-buffer samples, distinguishing zero/default from explicit multisampling.
5. Extract the exact SuperStack `TTexture` records, decode both filter values and both wrap values, and follow the mapping functions to RAMSES enums.
6. Confirm whether mipmaps are enabled for the relevant texture resources; do not treat this as equivalent to min/mag filtering.

## Trace artifacts

- Workflow: `.github/workflows/temporary-mgu22-offscreen-buffer-parameter-trace.yml`
- Workflow: `.github/workflows/temporary-mgu22-superstack-sampler-filter-trace.yml`
- Workflow: `.github/workflows/temporary-mgu22-renderbuffer-resource-and-sample-trace.yml`

All three workflows completed successfully and their artifacts were inspected. The third trace is artifact 15960832603 from run 47586470535 (commit c8d1ce5a).

All work is confined to `research/mgu22-research-consolidation`. No changes were made to `main` or `work/mgu22-native-climate-shell`.

## Additional findings from the completed resource-loader trace

### Scenegraph bitmap to GalRenderBuffer

GalLoader::readRenderBuffer(const TBitmap&) at 0x51a50c0 is the resource-loading entry point. Its first path attempts to resolve an existing resource through the current plugin/resource-provider interface. Only when that lookup does not return a resource does it proceed through the bitmap metadata path and ask the provider to construct a Gal renderbuffer. This is an indirect/plugin-mediated path; the trace does not show a direct machine-code call from this loader to RamsesScene::createRenderBuffer.

In the construction path, the loader populates the renderbuffer through six virtual setter slots, in this order:

1. width (vtable + 0x50)
2. height (vtable + 0x60)
3. buffer type (vtable + 0x70)
4. pixel format (vtable + 0x80)
5. access mode (vtable + 0x90)
6. samples (vtable + 0xa0)

The slot order matches the GalRenderBuffer setter family and the fields listed above. The pixel-format input is explicitly obtained by calling GalResourceLoader::readPixelFormat on the TBitmap field at offset 0x64. Width and height are selected from bitmap dimension metadata and scale/type fields; their final numerical values are still resource-dependent. The loader also reads optional metadata/flags for the remaining properties, but this binary trace alone does not provide the concrete values in the SuperStack resource records.

Important distinction: this establishes the loader-to-setter data path, not the final SuperStack renderbuffer values. A pre-existing plugin-provided GalRenderBuffer may bypass this construction path entirely, so the actual resource/provider result must be traced for each target attachment.

### Scenegraph render target to GalRenderTarget

GalLoader::readRenderTarget(const TRenderTarget&, ...) at 0x51a6b00 resolves render-target resources through the same plugin-mediated resource-provider pattern. It reads a repeated string collection beginning at TRenderTarget + 0x18 and iterates its entries to resolve the named buffer resources. The target's dimensions and sample property are populated through the target setter interface (width, height, samples); the renderbuffer names are then resolved individually before target assembly.

This confirms that attachment membership is data-driven by the TRenderTarget resource and the resolved buffer objects. It does not reveal which concrete SuperStack records are color versus depth/stencil, nor the values in those records. The remaining fields in TRenderTarget must be decoded against the actual scenegraph schema/resource payload before assigning semantics to individual attachments.

### What the trace does and does not settle

- **Settled:** the complete loader-side setter sequence for a newly constructed GalRenderBuffer; pixel format comes from TBitmap + 0x64 through readPixelFormat.
- **Settled:** a TRenderTarget carries a repeated collection of named buffer references that the loader resolves before target assembly.
- **Not settled:** whether SuperStack buffers are plugin-provided or constructed through the fallback path.
- **Not settled:** concrete buffer type, pixel format, access mode, sample count, or dimensions for each SuperStack attachment.
- **Not settled:** presence and format of depth/stencil attachments. The discard flags remain insufficient evidence.
- **Not settled:** actual SuperStack sampler filter/wrap enum values or mipmap policy. The conversion functions use lookup tables, but the relevant resource records have not yet been decoded.

Artifact inspected: mgu22-renderbuffer-resource-and-sample-trace (artifact ID 15960832603; run ID 47586470535). Binary SHA-256 matches the identity recorded at the top of this report.
