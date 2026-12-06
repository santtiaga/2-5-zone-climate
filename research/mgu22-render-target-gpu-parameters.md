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

The first two completed successfully and produced artifacts. The third is running to extend the trace through scenegraph renderbuffer/target loading and sampler enum conversion. Results must be appended only after inspecting its artifact.

All work is confined to `research/mgu22-research-consolidation`. No changes were made to `main` or `work/mgu22-native-climate-shell`.
