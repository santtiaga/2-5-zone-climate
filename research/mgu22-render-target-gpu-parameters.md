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

## Production SuperStack offscreen resource join (2026-12-06)

The scenegraph value index was corrected to distinguish `TMaterial` field 2 (uniform records) from field 4 (sampler records), and to parse `TRenderTarget` field 7 as the nested discard-framebuffer message and field 12 as the target name.

### Confirmed enum values

The serialized protobuf enum descriptors in the Hmi8 binary give the following numeric assignments:

- `TEBitmapType_Resource = 0`
- `TEBitmapType_Texture = 1`
- `TEBitmapType_RenderBuffer = 2`
- `TEBitmapType_TextureBuffer = 3`
- `TEPixelFormat_DEPTH24 = 11`
- `TEPixelFormat_RGBA8 = 23`
- `TEPixelFormat_R32F = 28`
- `TEPixelFormat_RGB32F = 30`
- `TETextureFilter_Linear = 2`
- `TETextureWrapMode_ClampToEdge = 2`

This corrects the earlier tentative interpretation of pixel-format value 23: it is **RGBA8**, not RGB32F.

### Production SuperStack scene

In `scene_base_superstack`, the three offscreen bitmap resources are all `TEBitmapType_Texture` (1), `TEPixelFormat_RGBA8` (23), and access mode 1. Their scale factors are 1.0 for `default_offscreen_bitmap` and 0.25 for `superstack_offscreen_horizontal` and `superstack_offscreen_vertical`.

The bitmap records do not contain fixed width/height values. Their dimension selectors are `0` and `1`; `GalLoader::readRenderBuffer` resolves these through `ISystemPropertyService` and applies the bitmap scale. Therefore the production dimensions are dynamic: `(ScreenWidth × scale, ScreenHeight × scale)`, with scales 1.0 and 0.25. Do not hardcode a 1920×720 assumption from this scene data.

The three `TRenderTarget` records each reference exactly one corresponding bitmap:
- `default_offscreen` → `default_offscreen_bitmap`
- `superstack_offscreen_horizontal` → `superstack_offscreen_horizontal`
- `superstack_offscreen_vertical` → `superstack_offscreen_vertical`

All three have an empty auxiliary-reference list. There is no depth bitmap or second attachment in this production SuperStack scene.

The generic prototype `scene_base` is different: it contains a separate `default_offscreen_depth` resource with `TEBitmapType_RenderBuffer` (2), `TEPixelFormat_DEPTH24` (11), and access mode 0. That resource is absent from `scene_base_superstack`. Therefore the production SuperStack scene does **not declare an explicit depth attachment**. The discard-framebuffer flags in a target record do not create an attachment and are not evidence that one exists.

The protobuf enum label `TEBitmapType_Texture` must not be mistaken for a Ramses `Texture2D` object: the production scene's bitmap is loaded through `GalLoader::readRenderBuffer`, represented by `GalRenderBuffer`, and instantiated by `RamsesRenderBuffer::create` through `Scene::createRenderBuffer`. The sample-count field (bitmap field 7) is zero. `RamsesRenderBuffer::create` passes that zero unchanged as the `sampleCount` argument. In the bundled Ramses API, `sampleCount = 0` means no MSAA; a multisampled renderbuffer is requested only when the value is greater than zero. Therefore these SuperStack render-target attachments are single-sample (no MSAA).
The final `Scene::createRenderBuffer` argument tuple for each production bitmap is therefore: runtime width, runtime height, render-buffer type `1`, format `4` (`RGBA8`), access mode `1` (`ReadWrite`), sample count `0`, and the resource name. The enum conversion functions preserve type value 1 and map the access-mode value 1 to RAMSES value 1.

### Sampler and shader evidence

The production panel material's `tex0` sampler record has:
- minification and magnification filter: `TETextureFilter_Linear` (2)
- U and V wrap: `TETextureWrapMode_ClampToEdge` (2)
- anisotropy passed to the RAMSES sampler creation call: 1

The conversion tables prove the full mapping:
- TE filter 2 → internal `ETextureFilter` 1 → RAMSES `ETextureSamplingMethod` 1 (**Linear**)
- TE wrap 2 → internal `ETextureWrapMode` 1 → RAMSES `ETextureAddressMode` 0 (**Clamp**)

Thus the explicit `tex0` sampler is **Linear / Linear, Clamp / Clamp, anisotropy 1**. Neither filter selects a mipmap-dependent mode.

The `blur_superstack_panel` material directly references `superstack_offscreen_bitmap_vertical` as its `tex0` bitmap. That name joins to the bitmap of the same name in `scene_base_superstack`, whose runtime object path is `GalRenderBuffer` → `RamsesRenderBuffer`. The sampler therefore uses the `RamsesSamplerInternal::createRamsesSampler<RamsesRenderBuffer>` specialization and calls the RAMSES `Scene::createTextureSampler` overload taking `const RenderBuffer&` (not the Texture2D overload). Its arguments are U/V `Clamp`, min/mag `Linear`, anisotropy level `1`, and null optional name. This closes the sampler resource join.

The production `blur_superstack_background/effects.res` contains the copy, horizontal Gaussian-blur, and vertical Gaussian-blur shader sources. They sample `sampler2D tex0`, use texture coordinates/textureSize, and process color values; they are not depth-only shaders. The effect resource records `RamsesVersion:27.0.140`.
The RAMSES API contract corroborates the binary call arguments: `Scene::createRenderBuffer` defines `sampleCount = 0` as no MSAA and says multisampling is requested only for values greater than zero; its `RenderBuffer` API also explicitly supports sampling a RenderBuffer through a TextureSampler. See [Ramses Core API](https://ramses-sdk.readthedocs.io/en/stable/classes/core.html).

### Remaining open point

The protobuf bitmap type is `TEBitmapType_Texture`; the runtime object path is `GalRenderBuffer` → `RamsesRenderBuffer`, with RGBA8 attachment format. The conversion used by the production SuperStack render-target path is distinct from the ordinary Texture2D resource path. `TEPixelFormat_RGBA8` (23) becomes internal `gal::EPixelFormat` 14; `RamsesRenderBuffer::create` calls `mapToRamsesRenderBufferFormat(14)`, which returns `ramses::ERenderBufferFormat` numeric value 4. In the bundled Ramses enum declaration, value 4 is `RGBA8`. Thus the SuperStack render-target attachment format is confirmed as **RGBA8**. A separate `mapToRamses(EPixelFormat)` overload used by `RamsesTexture2D` returns `ETextureFormat` numeric value 5 plus identity swizzle `[0, 1, 2, 3]`; that value belongs to the separate texture-resource path and must not be conflated with the render-target attachment format. The separate `GalTexture2D::setGenerateMipmaps(bool)` flag and explicit mip-level data path belong to ordinary Texture2D resources and do not apply to this RenderBuffer sampler. The SuperStack target has no Texture2D mip chain; the sampler uses non-mipmap Linear filters.
## Runtime dimension provider and semantic selectors (2026-12-06)

The two dimension-selector fields in the production SuperStack bitmap records are `TESemanticValue` enum values, not literal pixel dimensions. The embedded enum descriptor proves:
- `TESemanticValue_ScreenWidth = 0`
- `TESemanticValue_ScreenHeight = 1`

For `scene_base_superstack`, every bitmap uses selector A = 0 and selector B = 1. In `GalLoader::readRenderBuffer` (Hmi8 address `0x51a50c0`), these selector values select two unsigned system properties through the plugin interface `ISystemPropertyService`:
- ScreenWidth selector 0 → property ID `0x10006`
- ScreenHeight selector 1 → property ID `0x10003`

The loader reads each property's unsigned value, converts it to float, multiplies by the bitmap scale, then converts to unsigned integer with AArch64 `FCVTZU` (round toward zero). Thus the production dimensions are:
- default offscreen: `uint32(ScreenWidth × 1.0)` × `uint32(ScreenHeight × 1.0)`
- horizontal/vertical SuperStack offscreen: `uint32(ScreenWidth × 0.25)` × `uint32(ScreenHeight × 0.25)`
The quarter-scale buffers therefore use 1/16 of the full-resolution pixel count (before alignment/driver allocation overhead).

This closes the provider and selector identity. It does not establish the runtime values of the two system properties on a particular vehicle/session; those remain dynamic, so no fixed resolution is hardcoded.

The provider lookup is plugin-mediated: `GalLoader::readRenderBuffer` constructs a `CHmiPluginUsage` for `ISystemPropertyService` and invokes its interface method with the numeric property ID. It is not a direct call to a hardcoded screen-size constant, nor is it the separate `IHmiExternalSceneOffscreenBufferManager` registration path.


## Sampler factory dispatch trace — status update (2026-12-06)

The resource join above establishes that the production SuperStack `blur_superstack_panel/tex0` sampler is created from the `superstack_offscreen_bitmap_vertical` resource, whose runtime object is a `GalRenderBuffer` and whose RAMSES object is a `RamsesRenderBuffer`. The expected concrete specialization is therefore `RamsesSamplerInternal::createRamsesSampler<RamsesRenderBuffer>`. This resource-level join does **not** by itself prove the conditional predicate used by `RamsesSamplerInternal::createSamplerInternal()`.

ELF symbol table addresses from the previously inspected trace:

| Symbol | Address | Size |
|---|---:|---:|
| `RamsesSamplerInternal::createSamplerInternal()` | `0x5253530` | 1576 bytes |
| `createRamsesSampler<RamsesTexture2D>` | `0x5254960` | 5828 bytes |
| `createRamsesSampler<RamsesRenderBuffer>` | `0x525bc20` | 5812 bytes |

A focused disassembly collection was added to the already-proven renderbuffer resource workflow:
- `.github/workflows/temporary-mgu22-renderbuffer-resource-and-sample-trace.yml` now emits `RamsesSamplerInternal-createSamplerInternal.disasm.txt`, `createRamsesSampler-Texture2D.disasm.txt`, and `createRamsesSampler-RenderBuffer.disasm.txt` into the existing artifact.
- Change commit: `28b67bb59dab78550df808d0681b825b0b0bdfbb`.
- A standalone focused workflow also exists at `.github/workflows/temporary-mgu22-sampler-dispatch-branch-trace.yml`; it was touched again to produce a fresh push event (commit `ea33f2949b5a421821974a253616710b6780c609`).

**Execution status:** as of this note, `fetch_commit_workflow_runs` returned an empty run list for both new commits, and the combined status endpoint returned no status checks for `28b67bb`. The prior successful run `47586470535` / artifact `15960832603` predates these added disassembly commands and does not contain the factory disassembly. Consequently, the machine-level dispatch predicate, compared object fields, conditional branch addresses, and selected call target remain **unverified**. Do not infer the predicate from the resource type or from the existence of the two template specializations.

Next required evidence: retrieve a fresh artifact containing the three disassemblies, then annotate the conditional branch(es) in `createSamplerInternal` and trace the tested object field / vtable / resource type to the selected specialization. Runtime values of system properties `0x10006` (ScreenWidth) and `0x10003` (ScreenHeight) also remain unavailable without a runtime system-property dump.


## Machine-level sampler dispatch — confirmed (2026-12-06)

Fresh AArch64 disassembly was obtained from the production `Hmi8` binary. Binary SHA-256 in the artifact is `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`, matching the identity at the top of this report.

Evidence:
- Workflow run `47627784869`, successful; artifact `15978975019` (`mgu22-sampler-dispatch-branch-trace`).
- The already-successful renderbuffer trace workflow was also extended and completed as run `47627806231`; artifact `15979025016`.
- Primary disassembly: `RamsesSamplerInternal-createSamplerInternal.disasm.txt`.
- Candidate specializations: `createRamsesSampler-Texture2D.disasm.txt` and `createRamsesSampler-RenderBuffer.disasm.txt`.

### RenderBuffer dispatch path

The function is `RamsesSamplerInternal::createSamplerInternal()` at `0x5253530`.

The RenderBuffer candidate branch is:

| Address | Instruction / action | Meaning |
|---|---|---|
| `0x5253980` | `ldr x0, [x19, #0x50]` | Load candidate resource pointer from the sampler-internal object at offset `+0x50`. |
| `0x5253984` | `cbz x0, 0x5253a70` | Null pointer skips this candidate and reaches fallback handling. |
| `0x5253988–0x5253998` | Load RTTI arguments into `x1` and `x2`; set `x3=0`. | Prepare a C++ runtime type check. |
| `0x525399c` | `bl __dynamic_cast@plt` | Perform the runtime class cast on the candidate pointer. |
| `0x52539a4` | `cbz x0, 0x5253a70` | A failed cast skips the RenderBuffer specialization. |
| `0x52539a8–0x52539cc` | Success-side setup; `mov x0, x19`. | Continue through the successful candidate path. |
| `0x52539d0` | `bl 0x525bc20` | Call `createRamsesSampler<RamsesRenderBuffer>`. |

The symbol table identifies `0x525bc20` as `RamsesSamplerInternal::createRamsesSampler<RamsesRenderBuffer>`. It also contains the RTTI symbol `_ZTIN3gal8internal18RamsesRenderBufferE` at `0xfb9c0c0`. The machine-code branch therefore establishes that the RenderBuffer specialization is selected by a **successful C++ RTTI dynamic cast of the candidate resource pointer**, not by a numeric pixel-format, bitmap-type, or sampler-filter enum comparison.

For comparison, the ordinary Texture2D path is also a runtime cast:
- candidate pointer loaded from `[x19 + 0x30]` at `0x5253560`;
- `__dynamic_cast` at `0x52535a0`;
- null-result branch at `0x52535a8`;
- successful path calls `createRamsesSampler<RamsesTexture2D>` at `0x52535d4` (target `0x5254960`).

The dispatch function also checks other candidate resource slots and classes (stream textures and texture buffers) before reaching the RenderBuffer candidate at `[x19 + 0x50]`. This is an ordered runtime-type dispatch chain, not a single enum switch.

### Application to production SuperStack

The resource join established above resolves `blur_superstack_panel/tex0` to `superstack_offscreen_bitmap_vertical`, whose loaded resource object is `GalRenderBuffer` and whose RAMSES wrapper is `RamsesRenderBuffer`. The newly recovered machine branch independently shows how a `RamsesRenderBuffer` candidate reaches the RenderBuffer sampler specialization. Together these establish the production path:

`superstack_offscreen_bitmap_vertical` → `GalRenderBuffer` → `RamsesRenderBuffer` → successful RTTI cast in `createSamplerInternal()` → `createRamsesSampler<RamsesRenderBuffer>()` at `0x525bc20`.

### Precision boundary

The dispatch predicate is now established at the class level: the candidate pointer at sampler-internal offset `+0x50` must be non-null and `__dynamic_cast` must return non-null. The current trace does not yet decode the two GOT-loaded RTTI operands at `0x5253990–0x5253998` through their relocation entries; do not claim their exact source/target descriptor slot mapping without that additional relocation dump. This does not affect the identified successful branch target or the production resource-to-specialization join.

The runtime numerical values of system properties `0x10006` (ScreenWidth) and `0x10003` (ScreenHeight) remain unknown without a runtime system-property dump.


## RTTI descriptor operands for RenderBuffer sampler dispatch — resolved (2026-12-06)

The follow-up artifact with ELF dynamic relocations completed successfully:
- Workflow run: `47628027407` (job `trace-sampler-dispatch`, success).
- Artifact: `15978586444` (`mgu22-sampler-dispatch-branch-trace`).
- Binary SHA-256: unchanged, `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.
- Evidence files: `RamsesSamplerInternal-createSamplerInternal.disasm.txt`, `relocations.txt`, `symbols.txt`.

The disassembly at `0x5253988–0x5253998` loads the two RTTI arguments for the call to `__dynamic_cast`:

| Address | Instruction | Result |
|---|---|---|
| `0x5253988` | `adrp x2, 0x10649000` | GOT page for destination type operand |
| `0x525398c` | `adrp x1, 0x10683000` | GOT page for source type operand |
| `0x5253990` | `mov x3, #0` | `src2dst_offset = 0` |
| `0x5253994` | `ldr x1, [x1, #0x478]` | Load pointer from GOT address `0x10683478` |
| `0x5253998` | `ldr x2, [x2, #0x458]` | Load pointer from GOT address `0x10649458` |
| `0x525399c` | `bl __dynamic_cast@plt` | Perform cast |

The relocation dump resolves these GOT slots exactly:

- `0x10683478`: `R_AARCH64_RELATIVE` addend `0xfb9bf80`; the ELF symbol table identifies this address as `_ZTIN3gal16IGalRenderBufferE` (24-byte RTTI object).
- `0x10649458`: `R_AARCH64_RELATIVE` addend `0xfb9c0c0`; the ELF symbol table identifies this address as `_ZTIN3gal8internal18RamsesRenderBufferE` (24-byte RTTI object).

Under the AArch64 Itanium C++ ABI calling convention for `__dynamic_cast`, the arguments are therefore:
- source type (`x1`): `gal::IGalRenderBuffer`;
- destination type (`x2`): `gal::internal::RamsesRenderBuffer`;
- source-to-destination offset hint (`x3`): zero.

This resolves the prior “Precision boundary” note: the RenderBuffer branch is specifically a runtime cast from the `IGalRenderBuffer` interface to `RamsesRenderBuffer`, after checking that the candidate pointer at sampler-internal offset `+0x50` is non-null. A successful cast reaches `createRamsesSampler<RamsesRenderBuffer>()` at `0x525bc20`; a null result branches to `0x5253a70`. This is direct relocation-backed evidence, not inference from the specialization name.

The runtime numerical values of system properties `0x10006` (ScreenWidth) and `0x10003` (ScreenHeight) remain unknown; they require a runtime system-property dump. No fixed display resolution is inferred.


## ScreenWidth/ScreenHeight: first system-property-service check (2026-12-06)

A successful follow-up binary trace was produced:
- Workflow run: `47632703551` (job `trace-sampler-dispatch`, success).
- Artifact: `15980805600` (`mgu22-sampler-dispatch-branch-trace`).
- The artifact includes disassembly of `CSystemPropertyService::initializeSystemProperties()` at `0xd36bbe8` (symbol size 9512 bytes) and its constructor at `0xd36e110`.

The initialization routine was inspected for direct references to the known property identifiers `0x10006` (ScreenWidth) and `0x10003` (ScreenHeight), and for literal labels `ScreenWidth` / `ScreenHeight`. No direct occurrences were found in this function's disassembly. Its visible early property-map setup uses IDs such as `0x01000001`, `0x01000004`, and `0x01000005`; these are not the two target identifiers. This is a negative result scoped to this function only: it does not prove that the service cannot provide those properties indirectly or that the IDs are not registered elsewhere.

The RenderBuffer sampler specialization itself (`0x525bc20`) does not fetch dimensions. It obtains the Ramses render buffer through `RamsesRenderBuffer::getRamsesRenderBuffer()` at `0x5262404`, reads sampler filter/wrap settings from the sampler object, and calls `ramses::Scene::createTextureSampler(..., RenderBuffer&, ...)`. Thus the next useful code path is upstream buffer creation, not sampler creation.

The next trace has been prepared to cover:
- `CGfxUtility::createOffscreenBuffer` at `0x535d260`;
- `CHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer` at `0x58d8c60`;
- `RamsesResourceFactory::createOffscreenBuffer` at `0x522efc8`;
- `RamsesRenderBuffer::create` at `0x5262010`;
- binary strings containing screen/display/render/offscreen dimension labels.

This should establish whether the dimensions are supplied by the generic offscreen-buffer manager, a graphics utility, or the renderbuffer resource path. The follow-up extraction workflow has been updated in commit `05c91c48722f91443528f0e8977cdce2bccce7c2`; a corresponding Actions run has not yet appeared in the run listing, so no findings from those additional functions are claimed here. The runtime values of `ScreenWidth` and `ScreenHeight` remain unverified.


## External display offscreen-buffer API: first call-path separation (2026-12-06)

A fresh trace of the external display-buffer path was obtained from the same `Hmi8` binary (artifact `15986301179`, run `47645659882`; SHA-256 matches the report identity).

### `CGfxUtility::createOffscreenBuffer` at `0x535d260`

The function signature is `createOffscreenBuffer(uint32_t, uint32_t, GalClearMode, bool, bool)`. It preserves the first two integer arguments in `w23` / `w24` and passes them as the width and height arguments to a plugin-provided interface method. The method is reached indirectly through the `CHmiPluginUsage` proxy/vtable, rather than by a direct call to `RamsesResourceFactory::createOffscreenBuffer`.

The `GalClearMode` and two boolean options are copied into a temporary argument structure before the indirect call. This routine therefore receives dimensions from its caller; it does not calculate them from `ScreenWidth` / `ScreenHeight` in the inspected body.

### `CHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer` at `0x58d8c60`

The recovered symbol is a short 188-byte forwarding/thunk layer. It packages the supplied width and height together with identifiers, clear-mode data and flags, then calls a method through the manager object's vtable at offset `+0x28`. It is not the full implementation of setup. The symbol table identifies a second, 1408-byte implementation overload at `0x58da230`, plus `initializeOffscreenBuffer` at `0x58d942c`; these are the next targets required to trace how the supplied dimensions and depth/stencil options are stored and applied.

### Boundary with production SuperStack

This external display offscreen-buffer path is distinct from the production SuperStack render-target path already joined from scenegraph resources:

`scene_base_superstack bitmap → GalLoader::readRenderBuffer → GalRenderBuffer → RamsesRenderBuffer::create → Scene::createRenderBuffer`.

The external API uses `RamsesClientService::createOffscreenBuffer` / `RamsesRenderer::createOffscreenBuffer`, while the SuperStack resources use `Scene::createRenderBuffer` and `Scene::createRenderTarget`. Therefore the external path's depth-buffer enum or depth/stencil flags must not be used to revise the established SuperStack conclusion: the production SuperStack target records contain only their single RGBA8 renderbuffer attachment and declare no separate depth attachment.

### Next trace

The public thunk does not expose the implementation's allocation decisions. A follow-up artifact is being collected for:
- `CHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer` implementation at `0x58da230`;
- `CHmiExternalSceneOffscreenBufferManager::initializeOffscreenBuffer` at `0x58d942c`;
- `RamsesClientService::createOffscreenBuffer` at `0x5169000`.

Until those disassemblies are inspected, the exact external-buffer depth/stencil selection and the relationship between the manager's input dimensions and its stored `OffscreenBufferData` remain open. No external API result is being treated as a SuperStack attachment.


## External offscreen-buffer implementation and depth/stencil flags — traced (2026-12-06)

A second successful artifact extends the external-buffer trace:
- Workflow run 47646219185, job trace-sampler-dispatch, success.
- Artifact 15986336183 (mgu22-sampler-dispatch-branch-trace).
- Binary SHA-256: 9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c.

### Manager data record and lazy initialization

CHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer implementation is at 0x58da230 (1408 bytes). The public entry at 0x58d8c60 is a forwarding layer; the actual implementation is the longer overload at 0x58da230.

On the creation/update path, the implementation stores the supplied width and height in OffscreenBufferData at offsets +0x18 and +0x1c. The buffer ID/result is stored at +0x20. The two boolean options are stored separately at +0x50 and +0x51; initialization state is tracked at +0x52. When the lazy-initialization flag is false, setup calls initializeOffscreenBuffer at 0x58d942c before adding/updating the manager entry.

initializeOffscreenBuffer reads width/height from +0x18/+0x1c and the two booleans from +0x50/+0x51. It passes those values through the plugin-provided service interface; on success it writes the returned offscreen-buffer identifier to +0x20 and marks +0x52 initialized. This is the concrete bridge from the manager's stored dimensions/options to the external offscreen-buffer creation service.

### Depth/stencil option mapping in RamsesResourceFactory::createOffscreenBuffer

At 0x522efc8, the resource factory receives two boolean options. The disassembly shows:
- w4 is masked to one byte and preserved as the first boolean;
- w5 is masked to one byte and tested;
- the outgoing depth-buffer enum argument (w3) is selected as the first boolean when the second boolean is false, and numeric value 2 when the second boolean is true;
- the outgoing sample-count argument (w2) is explicitly zero.

The resource factory then calls RamsesClientService::createOffscreenBuffer at 0x5169000 with the requested width/height, clear-mode data, sample count zero, and selected depth-buffer enum. This confirms that the two manager booleans are not renderbuffer sample settings: they feed the separate external-display depth-buffer selection. The enum's semantic labels are not assigned here beyond the numeric branch result.

### Ramses renderer boundary

At 0x5169080, RamsesClientService::createOffscreenBuffer calls RamsesRenderer::createOffscreenBuffer with:
- display ID loaded from the client-service state;
- width and height loaded from the supplied 2D unsigned-size vector;
- sample count passed as the fourth scalar argument;
- depth-buffer enum passed as the final argument.

The external display-buffer path therefore has its own explicit width/height, sample-count and depth-buffer configuration. It is not the scenegraph renderbuffer path.

### Consequence for the SuperStack investigation

This trace does not change the production SuperStack conclusions. SuperStack render targets are created through RamsesRenderBuffer::create → ramses::Scene::createRenderBuffer and assembled with ramses::Scene::createRenderTarget. External display buffers are created through RamsesResourceFactory → RamsesClientService → RamsesRenderer::createOffscreenBuffer. The depth-buffer enum and two boolean options from the latter route must not be retroactively applied to the SuperStack render-target attachments.

The external route is now traced through its manager record, lazy initialization, boolean-to-enum selection, sample-count argument and renderer call. The actual runtime values of those external manager booleans for a particular display/content instance remain data/runtime-dependent; no claim is made that this path is active for the three production SuperStack targets.


### Dispatch precision boundary

The manager's initialize routine is proven to invoke a plugin-provided interface with its stored dimensions and two boolean options. The resource-factory function is independently proven to map two boolean inputs to the depth-buffer enum and then call the Ramses client service; the client service is proven to call the renderer API. The exact plugin vtable implementation address joining the manager's indirect interface call to the resource-factory function has not yet been recovered in this artifact. Accordingly, the manager-to-interface leg and resource-factory-to-renderer leg are documented as adjacent proven paths, not as a fully resolved single direct call chain.


## External offscreen manager vtable: implementation slot resolved (2026-12-06)

A bounded ELF vtable dump was collected from the same Hmi8 binary:
- Workflow run: 47647692300, job 146076324704, success.
- Artifact: 15986284993.
- Binary SHA-256: 9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c.
- Dump files: `CHmiExternalSceneOffscreenBufferManager-vtable.dump.txt`, `THmiPluginProxy-vtable.dump.txt`, and `THmiPluginUsage-vtable.dump.txt`.

### Manager vtable mapping

The ELF symbol table identifies the manager vtable at `0xfd815d0` as `_ZTV39CHmiExternalSceneOffscreenBufferManager`. Interpreting its function entries from the Itanium ABI address point (vtable symbol + 0x10), the dump resolves:

| Vtable byte offset from address point | Function pointer | Symbol / meaning |
|---:|---:|---|
| +0x00 | 0x58da8a0 | destructor entry (not separately named in the exported symbol list) |
| +0x08 | 0x58da7e0 | destructor entry (not separately named in the exported symbol list) |
| +0x10 | 0x58d8c00 | `startPlugin` |
| +0x18 | 0x58d8c24 | `stopPlugin` |
| +0x20 | 0x58d8c60 | public `setupOffscreenBuffer` thunk |
| +0x28 | 0x58da230 | full `setupOffscreenBuffer` implementation overload |
| +0x30 | 0x58d8c40 | `getOffscreenBufferData` |
| +0x38 | 0x58d9a24 | typed `getOffscreenBufferData` overload |
| +0x40 | 0x58d9c28 | typed `getOffscreenBufferData` overload |
| +0x48 | 0x58d9e2c | identifier-based `getOffscreenBufferData` overload |

This resolves the previously observed indirect call in the public thunk: at `0x58d8ce8`, the thunk loads the manager object's vptr and calls vtable offset `+0x28`; the vtable dump shows that this slot points to `0x58da230`, the full 1408-byte implementation. The thunk-to-implementation edge is now directly proven by both the machine instruction and the actual vtable contents.

### Plugin proxy boundary — still unresolved

The symbol table identifies the proxy vtable at `0xfd81630` as `THmiPluginProxy<CHmiExternalSceneOffscreenBufferManager, IHmiExternalSceneOffscreenBufferManager>`. Its bounded dump includes the generic `PluginProxy` entries as well as additional proxy-specific entries. The separate `THmiPluginUsage<IHmiExternalSceneOffscreenBufferManager>` vtable is at `0xfb392f0`.

However, the indirect call inside `initializeOffscreenBuffer` at `0x58d957c` still cannot be assigned to a concrete resource-factory method solely from these table dumps: the object pointer and its effective vptr/address point at that call must be traced through the preceding plugin-scope lookup. In particular, do not identify the `THmiPluginProxy` table's generic `PluginProxy` methods as the offscreen-buffer creation implementation. The plugin manager's internal thunk-to-implementation edge is closed; the plugin usage/proxy-to-`RamsesResourceFactory::createOffscreenBuffer` edge remains open.

The next trace should disassemble the proxy-specific function pointers present in the proxy vtable, identify the object returned by the plugin-scope lookup at `0x58d9520`, and trace its effective interface vptr through the call at `0x58d957c`. This remains a separate external-display path and does not change any production SuperStack render-target conclusions above.


## Plugin proxy vtable and interface-dispatch correction (2026-12-06)

A fresh successful trace was inspected:
- Workflow run: 47648290219, job 146078246039, success.
- Artifact: 15986813907 (mgu22-sampler-dispatch-branch-trace).
- Hmi8 SHA-256: 9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c.

The bounded `THmiPluginProxy` vtable dump at VMA `0xfd81630` has the Itanium ABI address point at `+0x10`. Its generic `PluginFramework::PluginProxy` entries resolve as follows:

| Address-point offset | Function pointer | Symbol |
|---:|---:|---|
| +0x00 | 0x50228c0 | `PluginProxy::getImplementedInterface()` |
| +0x08 | 0x50228cc | `PluginProxy::getVersion()` |
| +0x10 | 0x5022970 | `PluginProxy::getMetaInformation()` |
| +0x18 | 0x50228e0 | `PluginProxy::reloadMetaInformation()` |

**Correction to the previous note:** the generic proxy slot at address-point offset `+0x00` (absolute vtable byte offset `+0x20` from the vtable symbol) is `getImplementedInterface()`, not `getVersion()`. `getVersion()` is the next slot, at address-point offset `+0x08` (absolute `+0x28`). The earlier short-form statement that the call at `0x58d9524` selected `getVersion` was incorrect.

The manager's own vtable mapping remains independently confirmed: its address-point offset `+0x20` points to the public `setupOffscreenBuffer` thunk at `0x58d8c60`, and offset `+0x28` points to the full implementation at `0x58da230`.

### What initializeOffscreenBuffer proves

At `0x58d94d4–0x58d9500`, `initializeOffscreenBuffer` obtains the current-thread plugin scope, constructs a `CHmiPluginUsage`, and passes the stored OffscreenBufferData values onward. At `0x58d9534`, it loads an object vptr; at `0x58d9560`, it loads that object's vtable slot at `+0x20`; at `0x58d957c`, it invokes the slot indirectly. The argument registers are populated from:
- `w1/w2`: width and height from OffscreenBufferData `+0x18/+0x1c`;
- `w4/w5`: the two flags from `+0x50/+0x51`;
- other fields copied from `+0x30`, `+0x32`, `+0x34`, `+0x3c`, and `+0x44`.

This proves that the call uses a plugin-provided interface object and passes the dimensions/options, but the currently collected dump does not yet identify the effective interface object's vptr/address point at `0x58d9534`. The generic `PluginProxy` vtable must not be mistaken for that service-interface vtable.

### Current boundary

- **Proven:** manager vtable thunk `0x58d8c60` → manager implementation `0x58da230`.
- **Proven:** generic `PluginProxy` slot meanings, including `getImplementedInterface` and `getVersion`.
- **Proven:** `initializeOffscreenBuffer` passes its stored width, height and flags through an indirect plugin-interface call.
- **Not yet proven:** the effective service-interface vptr and concrete method target at `0x58d957c`; therefore the connection from that call to `RamsesResourceFactory::createOffscreenBuffer` remains open.

The next trace must resolve the object returned by the plugin-scope/proxy lookup and follow the interface pointer returned by `getImplementedInterface()` into the effective vtable used at `0x58d957c`. This remains the separate external-display offscreen path, not the production SuperStack `Scene::createRenderBuffer` path.


## External offscreen manager interface dispatch: slot target resolved (2026-12-06)

Artifact 15986813907 (workflow run 47648290219) contains the complete call window for `initializeOffscreenBuffer` and the manager/proxy vtable dumps.

At `0x58d94dc–0x58d500`, `initializeOffscreenBuffer` constructs `CHmiPluginUsage` with the interface-name string at `0xd3ea228), whose decoded value is `IHmiExternalSceneOffscreenBufferManager`. The plugin-usage object is then queried for its proxy/interface.

The call sequence is:

1. `0x58d9520`: load the proxy object's vptr.
2. `0x58d9524`: load proxy vtable slot `+0x20).
3. `0x58d9528`: indirect call. In the generic proxy vtable, this slot is `PluginProxy::getImplementedInterface()`.
4. The returned `x0) is the implemented interface pointer.
5. `0x58d9534`: load that interface object's vptr.
6. `0x58d9560`: load interface vtable slot `+0x20).
7. `0x58d957c`: indirect call through that slot.

The registered concrete proxy type is `THmiPluginProxy<CHmiExternalSceneOffscreenBufferManager, IHmiExternalSceneOffscreenBufferManager>`; its vtable is at `0xfd81630`. The manager vtable is at `0xfd815d0). Its address-point slot `+0x20) is the public `setupOffscreenBuffer` thunk at `0x58d8c60), which in turn dispatches via manager vtable slot `+0x28) to the full implementation at `0x58da230).

Consequently, the method selected by the interface slot at `0x58d957c) is the `IHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer` interface method, whose concrete manager thunk is `0x58d8c60). **It is not a direct call to `RamsesResourceFactory::createOffscreenBuffer`.** The call's arguments include the stored width/height and option fields; the interface call is a manager-level setup operation.

The setup implementation at `0x58da230) itself calls `initializeOffscreenBuffer` at `0x58d942c` on its new/update path (e.g. `0x58da530`). This means the manager-level interface dispatch and the internal initialization routine form a re-entrant/plugin-mediated flow. The precise plugin-scope instance/lifetime semantics and the lower-level creation service invoked by the resolved interface implementation still need to be established; do not simplify this into a direct factory call or assume the proxy necessarily resolves to the same manager instance.

### Corrected boundary

- **Proven:** plugin lookup is for `IHmiExternalSceneOffscreenBufferManager`.
- **Proven:** proxy slot `+0x20` obtains the implemented interface.
- **Proven:** interface slot `+0x20` selects `setupOffscreenBuffer` (manager thunk `0x58d8c60`).
- **Proven:** thunk slot `+0x28` reaches full manager implementation `0x58da230`.
- **Not proven:** a direct edge from this interface call to `RamsesResourceFactory::createOffscreenBuffer`; this remains a distinct unresolved lower-level path.

A follow-up trace has been added to collect the manager helper at `0x58da8e0`, plugin-scope lookup/lifecycle, manager entry helpers, and the complete setup-thunk window. This is still the external display offscreen subsystem and must not be used to revise production SuperStack render-target attachments.


### Runtime-vptr validation caveat (added after instruction-level recheck)

The static type and vtable evidence make `setupOffscreenBuffer` the expected interface slot at address-point offset `+0x20`, but the exact runtime target at `0x58d957c` must not yet be marked fully closed. In the collected call-window disassembly, the sequence at `0x58d951c–0x58d9528` appears as `mov x0, #0; ldr x1, [x0]; ldr x1, [x1, #0x20]; blr x1`. Taken literally, this would dereference a null pointer on the non-null plugin-usage path, which is inconsistent with a normal successful dispatch. The object/register provenance across this sequence therefore needs another focused trace or a verified raw-byte/relocation check before assigning the runtime proxy and interface pointers.

Accordingly, downgrade the previous paragraph's concrete runtime claim: **the static manager vtable slot mapping is proven, and the plugin lookup is for the named manager interface, but the effective object/vptr used by the indirect call at `0x58d957c` is not yet independently verified.** Do not state the call target as conclusively resolved until the apparent null-base sequence is explained. The next workflow captures plugin-scope lookup, usage callbacks, manager entry helpers, the thunk, and helper `0x58da8e0` to resolve this discrepancy.


## Workflow 11: manager-side plugin proxy search (2026-12-06)

Fresh trace:
- Workflow run 47650715371, job 146085874498, success.
- Artifact 15987649962.
- Binary SHA-256 unchanged: 9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c.

Newly inspected paths:
- `getCurrentThreadPluginScope(bool)` at `0x501d924`;
- `CHmiPluginUsage` constructor/callbacks and its vtable;
- manager setup thunk `0x58d8c60`;
- manager setup implementation `0x58da230);
- helper beginning `0x58da8e0);
- manager `getEntry` helper.

The setup implementation at `0x58da230` performs a plugin-proxy query in its later block. It obtains a proxy method at `0x58da96c` through the object's vtable slot `+0x18`, builds an interface-name string using the constant at `0xd3eb228`, and calls `PluginProxy::implementsInterface(std::string const&)` at `0x5023130` (`0x58daa3c`). If the check succeeds, it calls `PluginProxy::getAbstractPluginPointer()` at `0x50237f0` (`0x58daa68`) and examines the returned object's vtable/type information. This is a separate plugin-proxy lookup path inside the manager setup implementation; it is not itself a call to `RamsesResourceFactory::createOffscreenBuffer`.

The inspected helper range contains no direct call or relocation to `RamsesResourceFactory::createOffscreenBuffer` at `0x522efc8`. The external path therefore remains unresolved below the manager/proxy layer. The string at `0xd3eb228` and the concrete interface/type check around `0x58daa74–0x58dab18` must be decoded before naming the plugin being queried.

### Outstanding dispatch validation

The instruction window at `0x58d951c–0x58d9528` still appears to contain a null-base load after `mov x0,#0`. The workflow 11 re-disassembly reproduces this sequence. Until raw bytes and the exact plugin-usage object layout/callback state are reconciled, the effective runtime vptr and concrete target at `0x58d957c` remain unverified. Static vtable slot mappings are retained as evidence, but are not promoted to a proven runtime call chain.

Next trace: dump the exact `.rodata` string at `0xd3eb228`, inspect the object/type check target around `0x58da7e0`, and collect the relevant `PluginProxy` methods and relocation-backed globals used by `initializeOffscreenBuffer`. Separately, keep the production SuperStack path distinct: its confirmed renderbuffer settings remain RGBA8, ReadWrite, sampleCount 0, with one color attachment and no declared depth attachment; runtime ScreenWidth/ScreenHeight values remain unknown.


## Workflow 12: interface-string and dispatch-byte validation (2026-12-06)

- Workflow run: 47650949229; job 146086633402; success.
- Artifact: 15988496948 (the full artifact was 527,911,743 bytes).
- Binary SHA-256 remained `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

The exact byte/string dump at VMA `0xd3eb228` decodes to `IHmiExternalSceneOffscreenBufferManager`. It is the manager interface name, not a Ramses factory interface name.

The exact instruction dump independently reproduces the sequence:
```
0x58d9518  cbz  w1, 0x58d969c
0x58d951c  mov  x0, #0
0x58d9520  ldr  x1, [x0]
0x58d9524  ldr  x1, [x1, #0x20]
0x58d9528  blr  x1
```
This confirms the null-base load is present in the actual instruction bytes, not just a disassembler formatting artefact. The runtime condition/register provenance remains unexplained; the branch cannot be represented as a proven successful proxy dispatch. The separate `PluginProxy::getImplementedInterface` method is a trivial accessor returning `this+0x48`; `implementsInterface` compares the proxy's stored interface name, and `getAbstractPluginPointer` returns the pointer at `this+0x8`. These method bodies do not explain the null `x0` sequence.

### Artifact-size correction

The compact artifact generated by the previous workflow was unexpectedly 506,184,535 bytes. Inspection of its ZIP directory showed two files named `plugin-usage-global-pointer.dump.txt` and `plugin-usage-interface-name-global.dump.txt` were each 1,087,420,182 bytes uncompressed. They came from `llvm-objdump -s --start-address ... --stop-address ...`, which dumped broad ELF section contents rather than the intended narrow address windows. These two outputs are not valid bounded global dumps and must not be used as evidence. The other compact files are small, bounded outputs and remain usable. The next workflow excludes those two oversized files.

The additional `GalService` / `RamsesService` vtable and method dumps describe the generic GAL/Ramses service plumbing. They do not provide a direct edge from `IHmiExternalSceneOffscreenBufferManager` to `RamsesResourceFactory::createOffscreenBuffer`; that edge remains unproven.

## Production SuperStack renderbuffer path: next disassembly set

The Hmi8 symbol table identifies these production scenegraph path functions (binary SHA above):
- `GalLoader::readRenderBuffer(TBitmap const&)`: `0x51a50c0`, size 6716 bytes.
- `GalLoader::readRenderTarget(TRenderTarget const&, ...)`: `0x51a6b00`, size 6936 bytes.
- `GalRenderBuffer` setters/accessors: `0x5278c60–0x5278e30`.
- `RamsesRenderBuffer::create()`: `0x5262010`; constructor `0x5261f80`.
- `RamsesScene::createRenderBuffer()`: `0x51cf844`.
- `RamsesScene::createRenderTarget()`: `0x51cf960`.
- `RamsesRenderTarget::addRenderBuffer()`: `0x5262c80`.
- `RamsesScene::createSceneResource<RamsesRenderBuffer>()`: `0x51e3660`.
- Pixel-format mapping helper: `0x5205b2c`.

Workflow run 47655853111 (run number 15) has been started to extract these function bodies into a dedicated `mgu22-superstack-renderbuffer-pipeline` artifact. The old full sampler artifact upload is disabled to avoid repeating the oversized archive. Until the new function bodies are inspected, no new claim is made about the source or numeric values of SuperStack target dimensions.


## Workflow 15: production SuperStack RenderBuffer path (2026-12-06)

- Workflow run: 47655853111; job 146101950093; success.
- Focused artifact: 15990431234 (`mgu22-superstack-renderbuffer-pipeline`, 46,578 bytes).
- Hmi8 SHA-256: `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

### Confirmed creation chain

`GalLoader::readRenderBuffer(TBitmap const&)` at `0x51a50c0` creates/populates the GAL-side `GalRenderBuffer`. It obtains the scenegraph bitmap's dimension inputs, computes width and height, and writes the resulting values through the GalRenderBuffer interface. The vtable setter calls in the loader correspond to:
- slot `+0x50`: `GalRenderBuffer::setWidth` → member `+0x28`;
- slot `+0x60`: `setHeight` → member `+0x2c`;
- slot `+0x70`: `setBufferType` → member `+0x34`;
- slot `+0x80`: `setPixelFormat` → member `+0x38`;
- slot `+0x90`: `setSamples` → member `+0x30`;
- slot `+0xa0`: `setAccessMode` → member `+0x3c`.

The `GalRenderBuffer` getters are confirmed by their bodies: width reads `+0x28`, height `+0x2c`, samples `+0x30`, type `+0x34`, pixel format `+0x38`, access mode `+0x3c`.

`RamsesRenderBuffer::create()` at `0x5262010` reads those getters via vtable slots `+0x58` (width), `+0x68` (height), `+0x78` (buffer type), `+0x88` (pixel format), `+0x98` (samples), and `+0xa8` (access mode). It maps the enum fields and calls the Ramses API:
```
0x5262250  ramses::Scene::createRenderBuffer(
             width, height, bufferType, format, accessMode, samples, name)
```
The returned Ramses renderbuffer is wrapped and stored in the `RamsesRenderBuffer` resource.

`RamsesScene::createRenderBuffer()` at `0x51cf844` delegates to `RamsesScene::createSceneResource<RamsesRenderBuffer>()` at `0x51e3660`. The latter allocates the GAL resource wrapper and constructs `RamsesRenderBuffer`. `RamsesScene::createRenderTarget()` follows the parallel `createSceneResource<RamsesRenderTarget>()` path. `RamsesRenderTarget::addRenderBuffer()` checks compatibility through the buffer/target interfaces before attaching the resource.

This establishes the actual production path from scenegraph bitmap resource to Ramses renderbuffer creation. It is separate from the external-display `CGfxUtility::createOffscreenBuffer` / `RamsesResourceFactory::createOffscreenBuffer` path.

### Dimension calculation: narrowed, not yet numerically resolved

In `GalLoader::readRenderBuffer`:
- The bitmap flags are read from `TBitmap +0x10`.
- The ordinary/fixed width and height values are read from `TBitmap +0x54` and `TBitmap +0x58`.
- If flag bit 11 is set, the width selector is read from `TBitmap +0x6c`; otherwise the fixed width field is used.
- If flag bit 12 is set, the height selector is read from `TBitmap +0x70`; otherwise the fixed height field is used.
- If flag bit 14 is set, the scale factor is read from `TBitmap +0x78`; otherwise the scale factor is exactly 1.0.
- The selector path queries six property IDs: `0x01000002`, `0x01000003`, `0x01000006`, `0x01000007`, `0x01000008`, and `0x01000009`. The selected property value is converted to float, multiplied by the scale factor, and converted to an unsigned integer before being passed to `setWidth` / `setHeight`.

The selector values observed in the switch are 0, 1, 4, 5, 6, and 7, selecting among those six property values. The semantic enum is now decoded: `TESemanticValue` value 0 is `ScreenWidth` and value 1 is `ScreenHeight`. In `readRenderBuffer`, these select system-property IDs `0x01000006` and `0x01000003`, respectively. The dimension formulas are therefore `uint32(ScreenWidth × scale)` and `uint32(ScreenHeight × scale)`; when the scale field is absent, it is 1.0. The concrete runtime values of those two properties are still unresolved.

### Next dimension trace

1. Decode the interface name at `0xd3eb1f8` used by the property lookup helper in `readRenderBuffer`.
2. Inspect the helper at `0x4f98820` and its data/property lookup path, then map all six IDs to semantic property names.
3. Inspect the actual SuperStack `TBitmap` / `TRenderTarget` resource records and resolve their flag bits, selector values, fixed dimensions, and scale factor.
4. Only after those joins, calculate the concrete SuperStack RenderBuffer dimensions. Do not substitute the panel's nominal 1920×720 resolution unless the source records and property mapping prove it.


### Workflow 17: protobuf field-number join and property-service interface

- Workflow run: 47656267178; job 146103296096; success.
- Artifact: 15989504959 (`mgu22-superstack-renderbuffer-pipeline`, 74,640 bytes).
- Confirmed the resource type is protobuf `HmiScenegraph::TBitmap`; `GalLoader::readRenderBuffer` consumes the parsed message object directly.

The `TBitmap::_InternalParse` machine code maps the relevant protobuf tags to the in-memory fields used by the loader:
- protobuf field 4 (tag `0x20`) → `TBitmap +0x54`, fixed width;
- protobuf field 5 (tag `0x28`) → `TBitmap +0x58`, fixed height;
- protobuf field 8 (tag `0x40`) → `TBitmap +0x64`, validated `TEPixelFormat`;
- protobuf field 12 (tag `0x60`) → `TBitmap +0x6c`, validated `TESemanticValue`;
- protobuf field 13 (tag `0x68`) → `TBitmap +0x70`, validated `TESemanticValue`;
- protobuf field 14 (tag `0x70`) → `TBitmap +0x74`, another `TESemanticValue`;
- protobuf field 15 (fixed32 tag `0x7d`) → `TBitmap +0x78`, floating-point scale;
- protobuf field 18 (tag `0x90`) → `TBitmap +0x7c`, `TERenderBufferAccessMode`.

The parser sets the has-bits corresponding to field 12 and field 13 at `TBitmap +0x10` masks `0x800` and `0x1000`, matching the loader's dynamic-width and dynamic-height tests. Field 15 sets mask `0x4000`, matching the loader's scale-present test. This is a direct parser-to-consumer join, not a guessed struct layout.

The property-service string at `0xd3eb1f8` begins with `ISystemPropertyService`. `readRenderBuffer` constructs a `CHmiPluginUsage` for that interface, then requests property IDs `0x01000002`, `0x01000003`, `0x01000006`, `0x01000007`, `0x01000008`, and `0x01000009`. The lookup helper at `0x4f98820` dispatches through the service object's vtable slot `+0x18` and returns a property object; the loader reads a 32-bit value at returned-object offset `+0x10`, converts it to float, applies field-15 scale, then converts to unsigned integer for width/height.

The selector enum values (0, 1, 4, 5, 6, 7) are specifically `TESemanticValue` values. Values 0 and 1 are confirmed as `ScreenWidth` and `ScreenHeight`; their corresponding system-property IDs are `0x01000006` and `0x01000003`. The remaining selector values still require mapping before they can be assigned semantic names.

The `CSystemPropertyService` vtable and `THmiPluginWrapperProxy<CSystemPropertyService,ISystemPropertyService>` vtable were also dumped. The lookup helper's indirect call is now localized to the service vtable slot, but the concrete symbol name of that slot's implementation has not yet been recovered. Do not equate this property-service lookup with the separate external offscreen-buffer manager path.



### Workflow 20: concrete property-service vtable dispatch

- Workflow run 47896519297; job 146900441525; success; branch `research/mgu22-research-consolidation`.
- Commit that added focused vtable/log output: `6eb7341fc8532acc250b622ad36a713e0e05332b`.
- Hmi8 SHA-256 remains `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

The raw vtable dump establishes two distinct address points:
- `CSystemPropertyService` vtable address point: `0x1063e328` (the preceding two words at `0x1063e318` are the Itanium ABI offset-to-top/typeinfo prefix).
- `THmiPluginWrapperProxy<CSystemPropertyService,ISystemPropertyService>` vtable address point: `0xfda5f28` (prefix at `0xfda5f18`).

The proxy vtable's function entries include `0x050228cc` at slot `+0x10` and `0x050228c0` at slot `+0x18`. The loader helper `0x4f98820` invokes slot `+0x18`, so `0x050228c0` is the immediate proxy thunk candidate—not yet the final CSystemPropertyService implementation. The CSystemPropertyService vtable itself contains function pointers beginning at `0x0d36b840`, `0x0d36ba90`, `0x05b02380`, `0x052c7a80`, and `0x052cada0`; their exact method identities still need disassembly and interface-slot alignment.

The string table also contains `storeScreenHeight`, `va_DISPLAY_RES_WIDTH_1280`, `va_DISPLAY_RES_WIDTH_1440`, `va_DISPLAY_RES_WIDTH_1536`, `va_DISPLAY_RES_WIDTH_1752`, `va_DISPLAY_RES_WIDTH_1920`, `va_DISPLAY_RES_WIDTH_2880`, `va_DISPLAY_RES_WIDTH_800`, and multiple `va_DISPLAY_RES_HEIGHT_*` entries (480, 540, 640, 720, 960, 1496, 1660). These prove the binary contains display-resolution property names/variants, but do not by themselves prove which variant is active at runtime or who supplies it.

Next:
1. Disassemble proxy thunk `0x050228c0` and follow its indirect/virtual delegation to the concrete service method.
2. Identify the property-registration or property-update path that creates `0x01000006` and `0x01000003`.
3. Trace the `va_DISPLAY_RES_WIDTH_*` / `va_DISPLAY_RES_HEIGHT_*` variant selection and the `storeScreenHeight` caller to runtime values. Do not infer the active display size from the presence of a string variant.


### Workflow 21: correcting property-service dispatch attribution

- Workflow run: 47922127046; job 146987672475; success.
- Commit used for the corrected trace setup: `4f887015966dd7df97598f010e6ecd3f813c84d5`.
- Hmi8 SHA-256: `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

The focused disassembly invalidates several earlier address attributions:

- `0x050228c0` is `PluginFramework::PluginProxy::getImplementedInterface()`. Its body is `add x0, x0, #0x48; ret`; it returns the proxy's implemented-interface storage at `this+0x48`. It is not a forwarding thunk to `CSystemPropertyService`.
- `0x05b038c0` lies inside `CLifecycleMainProcess::init()`; it is not a property-proxy method.
- `0x05b02380` allocates 0x68 bytes and calls `CSystemPropertyService::C2(CSystemPropertyService const&)` at `0xd36bac0`; it is a copy-construction path, not a property getter.
- `0x052c7a80` is inside the demangled `identifierCompareLess<EGfxIdentifierType...>` implementation, not a system-property getter.

Therefore the previous proposed direct mapping from the raw vtable words to a property-getter call chain is not accepted. The vtable address-point / relocation interpretation and the exact object used by `GalLoader::readRenderBuffer` must be reconstructed from symbol-backed vtable records and the lookup helper's actual instructions. Do not treat the addresses above as confirmed property-service virtual methods.

The initializer `CSystemPropertyService::initializeSystemProperties()` at `0xd36bbe8` begins by forming property identifier `0x01000001`, calls `0xc990c08`, and reads a 32-bit value at returned-object offset `+0x10`. The same routine contains ordered-tree lookup/insert operations keyed by 32-bit property identifiers. This indicates the service initializer participates in building/maintaining an identifier-keyed property map, but the upstream source of display dimensions is not yet established.

Next trace:
1. Disassemble the exact loader helper at `0x4f98820` with its callsite and register setup.
2. Recover the actual `_ZTV` symbol addresses and relocation-backed entries for `CSystemPropertyService` and the concrete `ISystemPropertyService` wrapper; do not infer vtable identity from a guessed address range.
3. Identify the function at `0xc990c08` and trace the initialization path for IDs `0x01000006` and `0x01000003`.
4. Only then identify the producer of `va_DISPLAY_RES_WIDTH_*` / `va_DISPLAY_RES_HEIGHT_*` and determine which variant is active.


### Workflow 22: property lookup helper and display-resolution variants

- Workflow run: 47929773937; job 147014763656; success.
- Artifact: `mgu22-renderbuffer-resource-and-sample-trace.zip`, artifact ID `16109666939`.
- Hmi8 SHA-256 remains `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

Confirmed from the focused output:

- The code at `0x4f98820` performs a virtual call through the receiver's vtable slot `+0x18`: it loads `x3=[x0]`, then `x2=[x3,#0x18]`, and calls `blr x2`. The 32-bit request value arrives in `w1); the function uses the AArch64 indirect-result register `x8` to receive a small result structure, and later reads fields from that result. This proves a generic interface dispatch, not the concrete receiver type.
- The previous assumption that this helper's receiver was necessarily `CSystemPropertyService` remains unproven. Its callsite in `GalLoader::readRenderBuffer` and the origin of `x0` still need explicit disassembly.
- `CSystemPropertyService::initializeSystemProperties()` at `0xd36bbe8` constructs property ID `0x01000001` (`mov w1,#1; movk w1,#0x100,lsl #16`) and calls `0xc990c08`, then reads a 32-bit field at returned-object offset `+0x10`. The initializer also contains IDs `0x01000004` and `0x01000005`, among many other IDs. This is not yet a trace of `ScreenWidth` or `ScreenHeight` values.
- The binary contains display-resolution variant strings:
  - heights: `1496`, `1660`, `480`, `540`, `640`, `720`, `960`, and `VariantVal`;
  - widths: `1280`, `1440`, `1536`, `1752`, `1920`, `2880`, `800`, and `VariantVal`.
  These strings establish the set of compiled variants, not which variant is selected at runtime.
- The attempted symbol-table query `readelf -Ws` only exposed dynamic symbols and did not reveal the relevant local vtable symbols. The raw relocation grep also did not provide a usable symbol-to-vtable mapping. The old vtable address interpretation must remain provisional.

Next trace in commit `c24372c7be28db6627006ef10d92f81062e8b8f5`:
1. Disassemble the complete `GalLoader::readRenderBuffer` callsite and locate the BL to `0x4f98820`; recover `x0` and `w1` immediately before the call.
2. Follow `0xc990c08` and nearby property-map helpers; determine how the `+0x10` value is produced.
3. Search code references to the display variant strings and map the selected width/height variants to system-property IDs.


### Workflow 23: concrete ISystemPropertyService acquisition in GalLoader

- Workflow run: `47930172660`; job `147016170775`; conclusion: success.
- Hmi8 SHA-256: `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

New direct callsite evidence from `GalLoader::readRenderBuffer`:

- At `0x51a5304–0x51a5320`, the code obtains the current plugin scope, constructs `CHmiPluginUsage`, and passes the interface-name address `0xd3eb1f8). The string at that address is `ISystemPropertyService`.
- At `0x51a5280–0x51a52a4`, it obtains the service interface pointer through the plugin-usage object's virtual dispatch and stores the returned pointer in a stack slot.
- At `0x51a52a8–0x51a52b4`, it passes that pointer in `x0` and property ID `0x01000002` in `w1` to `0x4f98820`.
- The same interface lookup helper is then called for IDs `0x01000003`, `0x01000006`, `0x01000007`, `0x01000008`, and `0x01000009` at callsites `0x51a537c`, `0x51a5444`, `0x51a550c`, `0x51a55d4`, and `0x51a569c`.
- This ties the six property IDs directly to `ISystemPropertyService` requests made by `GalLoader::readRenderBuffer`. It no longer relies on the earlier speculative service-vtable attribution.
- The helper at `0x4f98820` performs a vtable call at receiver slot `+0x18), passing the requested ID, and returns a small structure whose value is consumed by the loader. The value used for dimensions is read at result offset `+0x10).

Important distinction: `0xc990c08` is a PLT-style branch stub, not the implementation body. Its instructions branch to `0x4f99460` (`adrp x16,0x4f98000; add x16,#0x1460; br x16`). The implementation at `0x4f99460` has not yet been inspected, so the exact property-map lookup/value producer remains open.

The six queried IDs match the selector table previously recovered from `GalLoader::readRenderBuffer`. The two semantic selectors already identified are `ScreenHeight` → `0x01000003` and `ScreenWidth` → `0x01000006`. The remaining four IDs are queried by the same loader path, but their semantic names still require proof.

Next: disassemble `0x4f99460` and its callees, then trace registration/assignment of `0x01000003` and `0x01000006` to a display-resolution provider. The strings `va_DISPLAY_RES_WIDTH_*` and `va_DISPLAY_RES_HEIGHT_*` are compiled variants only; none is yet proven active at runtime.


### Workflow 24: correction of the property lookup implementation target

- Workflow run 47952713164; job 147094706852; success.
- Hmi8 SHA-256 remains `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

The previous note that `0xc990c08` branches to a property-service implementation at `0x4f99460` is withdrawn.

The focused disassembly at `0x4f99420–0x4f994a4` identifies `0x4f99460` as an interior instruction range of the demangled libstdc++ template function:

`std::_Rb_tree<CGfxIdentifier<...>, ...>::_M_get_insert_hint_unique_pos(...)`

The surrounding instructions perform red-black-tree insertion-position logic; they do not access a system-property value or implement `ISystemPropertyService`. Thus the prior interpretation of `0xc990c08 → 0x4f99460` as the property lookup path is not supported and must not be used.

What remains established:
- `GalLoader::readRenderBuffer` obtains `ISystemPropertyService` through `CHmiPluginUsage`.
- It calls the generic helper at `0x4f98820` with property IDs `0x01000002`, `0x01000003`, `0x01000006`, `0x01000007`, `0x01000008`, and `0x01000009`.
- The helper performs a virtual dispatch through receiver vtable slot `+0x18` and consumes the returned small structure's value at offset `+0x10`.
- `ScreenHeight` and `ScreenWidth` remain mapped to `0x01000003` and `0x01000006` respectively.

The actual implementation behind the helper's virtual slot, the exact implementation of the `0xc990c08` call target, and the producer/registration of the display dimensions remain unresolved. The fact that `0x4f99460` is a tree helper does not identify those missing pieces.

Workflow 12 was started with an expanded trace to inspect the exact `0xc990c08` bytes, the helper at `0x4f98820`, relocation/symbol context, and property registration/setter symbols. No findings from that run are accepted until its job completes and the output is examined.


### Workflow 12: helper dispatch and correction of the 0xc990c08 lead

- Run: 47953148203; job: 147096205762; conclusion: success.
- Hmi8 SHA-256 unchanged: 9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c.

The exact stub at 0xc990c08 is a three-instruction branch veneer:
- 0xc990c08: adrp x16, 0x4f98000
- 0xc990c0c: add x16, x16, #0x460
- 0xc990c10: br x16

Thus it branches to 0x4f99460. The latter address is inside the demangled std::_Rb_tree<CGfxIdentifier<...>>::_M_get_insert_hint_unique_pos routine. It is not a property getter. Calls to this veneer in the system-property initializer must therefore be treated as tree/container operations unless a distinct call-site context proves otherwise; they do not establish the property read path.

The helper at 0x4f98820, called by GalLoader::readRenderBuffer, has this relevant sequence:
- ldr x3,[x0]: load receiver vtable.
- ldr x2,[x3,#0x18]: select virtual slot +0x18.
- blr x2: invoke it indirectly.
- The call receives an output area at stack sp+0x8; subsequent code reads the returned object/pointer from sp+0x8 and sp+0x10, then follows the success/null branches.

This is consistent with the previously established generic interface dispatch, but does not identify the concrete implementation address because the vtable belongs to the runtime interface object returned by plugin usage. It also does not establish that the call stub at 0xc990c08 is the implementation of this virtual slot.

The strings/symbol scan again confirms the registration type name CHmiPluginRegistrationAuto<CSystemPropertyService,ISystemPropertyService>, and the early exchange service constructor symbol CEarlySystemPropertyExchangeService. It did not expose a symbol named for a display-resolution setter or a direct storeScreenHeight string in this executable. This negative result is limited to the queried symbols/strings.

Next trace: resolve the concrete ISystemPropertyService implementation from the correct vtable address point and trace the producer/registration of IDs 0x01000003 and 0x01000006. Do not infer the runtime display mode from the compiled variant strings alone.


### Workflow 25: system-property name lookup and setter caller classification

- Workflow run: `48035416051`; job: `147370805043`; conclusion: success.
- Hmi8 SHA-256 remains `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.

The follow-up disassembly resolves the role of two previously investigated helpers:

- `getSystemPropertyName(unsigned int)` at `0x5c326c0` is a name-formatting routine used by `CHmiSystemPropertiesWebInspector::handleInspectionEvent`. Direct callsites occur at `0x5c33e54`, `0x5c344d0`, `0x5c3462c`, and `0x5c34814` inside that inspector handler. It is not a property registration or value setter.
- The function dispatches through a compact switch/jump table for a bounded range of IDs, but the corresponding name table has not yet been decoded to individual property names.
- `setValue<unsigned int>` at `0x5c37da0` is directly called at `0x5c333a8` from the web-inspector handler after parsing an HTTP integer request parameter. The float specialization at `0x5c388a0` is called at `0x5c342e8` and `0x5c3482c` after parsing an HTTP float parameter.
- Therefore, the observed direct references to these `setValue<T>` instantiations belong to the diagnostic/web-inspector write path. They do not establish that startup display dimensions are initialized through these calls.

The previous evidence that `setValue<T>` compares the current property value, stores a changed value at property-object offset `+0x10`, and notifies delegates remains valid as a description of the generic update mechanism. Its use as evidence for the producer of `ScreenWidth`/`ScreenHeight` is withdrawn.

A follow-up trace has been added to inspect `PropertyID::getName(unsigned int)`, the complete name-switch table and its read-only data, the full `CSystemPropertyService::initializeSystemProperties()` body, and candidate display-dimension producers. Its run is tracked separately and is not yet treated as evidence.

Next unresolved target: establish which component first populates property IDs `0x01000003` and `0x01000006`, and recover the concrete runtime implementation behind the `ISystemPropertyService` interface call used by `GalLoader::readRenderBuffer`.
