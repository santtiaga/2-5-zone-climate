# Hmi8 → renderer offscreen bridge: focused disassembly (2026-12-06)

## Scope and anti-duplication note

This is a focused follow-up, not a claim that the RAMSES renderer ELF was previously unknown. The same `libshark.plugin.renderer.ramses.so` object had already been hydrated and examined in the earlier RAMSES renderer analysis documented in `RAMSES_STAGEBACKGROUND_ELF_FINDINGS_2026-12-05.md`. This pass isolates `RendererLocal::createOffscreenBuffer` and compares its public interface shape with the already extracted Hmi8 external-scene manager path.

Source artifacts:
- Hmi8 workflow #13, run `47573487388`, artifact `mgu22-hmi8-elf-analysis`.
- Focused renderer workflow #1, run `47576294921`, artifact `mgu22-superstack-ramses-plugin-analysis`, artifact ID `15955984368`, GitHub digest `sha256:95b4924688b8f38873fc25fbaac2154731b6c7d1fdb7d1d69e6b3ec4f2791b75`.
- Branch: `research/mgu22-research-consolidation`.
- Renderer object SHA-256 matches the earlier recorded object: `c4b654dabca30f0c296374f71c915b73fa5d8cad3730506e1264d4ee2c6f4c75`.

## Confirmed Hmi8 data path

### 1. Public setup call carries width and height

Hmi8 symbol:
`CHmiExternalSceneOffscreenBufferManager::setupOffscreenBuffer(CGfxIdentifier, ContentId, SceneId, unsigned int, unsigned int, GalClearMode, bool, bool, bool)`

Entry: `Hmi8 + 0x58da230`.

Relevant instructions:
- `0x58da284: mov w25, w4` — preserves the first explicit unsigned dimension argument.
- `0x58da298: stp w5, w1, [sp, #0x14]` — preserves the second dimension argument alongside a boolean.
- `0x58da4e0: ldr w6, [sp, #0x14]` — reloads the second dimension.
- `0x58da4fc: stp w25, w6, [sp, #0x78]` — places the two dimensions into the temporary descriptor.
- `0x58da574: ldp w11, w10, [sp, #0x78]`
- `0x58da594: stp w11, w10, [x1, #0x18]` — commits them to `OffscreenBufferData + 0x18` and `+0x1c`.

Thus the manager does not derive these two dimensions in this function: it receives them as explicit arguments and stores them unchanged in the descriptor. This establishes the source boundary for numeric recovery: the next missing evidence is the caller/resource path that supplies the two arguments.

### 2. Initialization forwards descriptor dimensions into a plugin-scope interface

Hmi8 symbol:
`CHmiExternalSceneOffscreenBufferManager::initializeOffscreenBuffer(OffscreenBufferData&)`

Entry: `Hmi8 + 0x58d942c`.

Relevant instructions:
- `0x58d9550: ldp w1, w2, [x19, #0x18]` — loads the stored width and height.
- `0x58d9560: ldr x6, [x6, #0x20]` — resolves a virtual method at vtable byte offset `0x20` on an object obtained from the current HMI plugin scope.
- `0x58d957c: blr x6` — invokes that interface method with the dimensions and additional descriptor/configuration arguments.

The call is indirect. The target is not statically named in Hmi8's disassembly, so it must not be labelled as `RendererLocal::createOffscreenBuffer` without resolving the runtime interface/vtable identity.

### 3. RAMSES renderer exposes a dimension-taking creation method

In `libshark.plugin.renderer.ramses.so`:
- `RendererLocal::createOffscreenBuffer(OffscreenBufferType, unsigned long, unsigned long)` begins at ELF VA `0x00e8b90`.
- A non-virtual thunk begins at `0x00e9330`.
- The vtable relocation entries at `0x1c0fc0` and `0x1c1010` point to the implementation and thunk respectively.
- At entry, the method preserves `w1` as buffer type, `x2` as width and `x3` as height (`0xe8ba8`, `0xe8bb0`, `0xe8bb4`).
- In its successful creation path it constructs an `Offscreen` object and calls `Offscreen::init(width,height,Format,bool)` at `0xe8de8` (PLT target `0x6ae90`).

This confirms a real renderer-side buffer creation API that consumes explicit dimensions. It does **not** yet prove that the Hmi8 virtual call at `0x58d957c` resolves to this method: the Hmi8 call has a different visible argument shape (width, height, descriptor/config pointer and flags), implying an adapter/interface layer or a different API slot.

## What is and is not established

Established:
1. Hmi8's offscreen manager accepts width and height from its caller.
2. Those values are stored at `OffscreenBufferData + 0x18/+0x1c`.
3. Initialization forwards those values through an indirect plugin-scope interface call.
4. RAMSES RendererLocal has a separate concrete API that accepts type, width and height and initializes an Offscreen resource.

Not established by this external-scene manager path:
- the identity and implementation of the virtual method called at `Hmi8 + 0x58d957c`;
- whether that manager is used by any of the named Superstack PBX targets.

The second point is now resolved for the two named PBX targets: their allocation path is the scenegraph render-buffer path described below, not the `CHmiExternalSceneOffscreenBufferManager` / `RendererLocal::createOffscreenBuffer` API. The latter remains a separate external-scene/offscreen API and should not be used as evidence for these PBX resources.

## Resolution: actual Superstack PBX allocation path

The production `scene_base_superstack/scene.pbx` is consumed through:

1. `GalLoader::readRenderBuffer` (Hmi8 `0x51a50c0`) parses each `TBitmap`, reads semantic width/height selectors and its scale, obtains screen dimensions from `ISystemPropertyService`, multiplies by scale, and sets the `GalRenderBuffer` dimensions.
2. `GalLoader::readRenderTarget` (Hmi8 `0x51a6b20`) performs the corresponding calculation for the `TRenderTarget` object.
3. `RamsesRenderBuffer::create` (Hmi8 `0x5262010`) reads those dimensions and passes them to `ramses::Scene::createRenderBuffer` (`0x5262250`).
4. `RamsesRenderTarget::create` (Hmi8 `0x5263168`) attaches the Ramses render buffers and calls `ramses::Scene::createRenderTarget`.

The PBX field mappings and profile-specific pixel results are documented in [`SUPERSTACK_OFFSCREEN_PIXEL_DIMENSIONS_2026-12-06.md`](SUPERSTACK_OFFSCREEN_PIXEL_DIMENSIONS_2026-12-06.md). That report establishes 0.25 scale for both Superstack targets and the profile-dependent absolute dimensions (720×240 for the embedded 14.9-inch wide-display coding snapshot; 480×160 for the 12.3-inch 1920×720 profile whose logical render height is 640).

No numeric Superstack buffer dimensions are inferred in this report.
