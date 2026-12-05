# Superstack core widget chain and next allocator boundary (2026-12-06)

## Scope

This pass targets the actual Superstack app/widget package `swfk_0000a6b1_007_023_004`, not the separate `EventlineNEXT_SuperStack` traffic overlay widgets under the common ID8 tree.

Focused workflow: [47577046595](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47577046595), artifact `mgu22-superstack-core-chain`, artifact ID `15956611846`, digest `sha256:85192957130e059905166ebd7a0f23bb97ba68fce37c1c94c084579b5569d5c3`.

Hydrated LFS objects:
- `rootfs/id8/widget/LT_State_Superstack.pbw`: 10,182 bytes; SHA-256 `1a0509850301e294825d33b1a1658ef2f12dc607a548db18933765a1a436a902`.
- `rootfs/id8/widget/BasicSuperStackWidget.pbw`: 8,042 bytes; SHA-256 `3e3d649f356810ca7963fce1bfa595fa1ad6e7fcbbaf83d1a5a8a0b9f15437dd`.
- `rootfs/id8/widget/BasicSuperStackStage.pbw`: 2,726 bytes; SHA-256 `63c942849e3a45a1ef6a3578f814e4d5f175824321d8c2c7364b6fddb2542132`.
- `rootfs/id8/widgetasset/stage_superstack/widget.pbw`: 88 bytes; SHA-256 `23dac01f0f1419be50affd9d3b6cf9453f575668a4c0529c95ba61bb79d12362`.
- `rootfs/id8/widgetasset/stage_superstack/scene.pbx`: 920 bytes; SHA-256 `9c94a897f827218cd885a141cb8151f2d7ca10bc8f63b4ed645891c0fc155f23`.

## 1. The actual Superstack state binds both StageBlur and the stage scene

The hydrated `LT_State_Superstack.pbw` contains:
- asset child `StageBlur` with `eParam_AssetId = blur_superstack_background`;
- stage asset child with `eParam_AssetId = stage_superstack`;
- `eParam_RenderPassRankBlur` as a type-6 expression with literal 3 and reference `RenderPassRank`, i.e. `RenderPassRank + 3`.

This re-confirms the previously decoded parent-state join against the actual LFS object in the `swfk_0000a6b1` package. The state and rank-expression findings were already documented in the main resource-join report; this pass verifies their source object identity and package location.

## 2. The independent panel blur is in BasicSuperStackWidget

`BasicSuperStackWidget.pbw` contains an asset child with `eParam_AssetId = blur_superstack_panel`. This remains separate from the StageBlur overlay's `blur_superstack_background` asset.

The widget exposes `SizeX = eParam_WidgetWidth` and `SizeZ = eParam_WidgetHeight`; these are widget geometry bindings, not the offscreen buffer allocation dimensions.

## 3. BasicSuperStackStage and stage_superstack do not provide absolute offscreen sizes

`BasicSuperStackStage.pbw` exposes:
- `SizeX = eParam_WidgetWidth`;
- `SizeZ = eParam_WidgetHeight`;
- content-area expressions based on `SuperStack_Stage_ContentArea_Width`, `SuperStack_Stage_ContentArea_Height`, and `SuperStack_Stage_ContentOffset_PositionZ`.

The 88-byte `stage_superstack/widget.pbw` identifies the scene resource. Its 920-byte `scene.pbx` contains only:
- `scene_superstack_root`;
- `superstack_stage_root`;
- `superstack_widgets_root`.

The PBX scene index reports no bitmaps, meshes, materials, effects or draw-list entries. Therefore this stage scene does not itself declare the two offscreen targets or their absolute dimensions.

## 4. The common display_3to1 SceneBase contains the two target scale factors

See `SCENE_BASE_SUPERSTACK_OFFSCREEN_SCALE_2026-12-06.md`.

In `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/display_3to1/widgetasset/scene_base_superstack/scene.pbx`:
- `superstack_offscreen_horizontal` links to `superstack_offscreen_bitmap_horizontal`;
- `superstack_offscreen_vertical` links to `superstack_offscreen_bitmap_vertical`;
- both bitmap declarations (field 15) and target records (field 11) encode scale `0.25`;
- `default_offscreen` / `default_offscreen_bitmap` encode scale `1.0`.

This proves the relative scale in the common Superstack SceneBase. It does not by itself prove the absolute dimensions of the default offscreen source or a runtime join from that SceneBase to a particular render-pipeline instance.

## 5. Global constants file does not contain the missing dimensions

The exact common ID8 `system_constants.pbconst` object was separately hydrated:
- 5,881 bytes;
- SHA-256 `1ca77556d88bbc32cf0c858627d583268634a767964749c79a667dee4bdecea1`;
- workflow [47577125944](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47577125944), artifact `mgu22-superstack-global-constants`, ID `15956915745`.

Its strings include general UI/animation constants such as `Superstack_LoadingAnimation_AnimationDurationSeconds`, but no definitions for:
- `SuperStack_Widget_Width`;
- `SuperStack_Widget_Height`;
- `SuperStack_Stage_ContentArea_Width`;
- `SuperStack_Stage_ContentArea_Height`;
- `SYSTEM_GRAPHIC_SCREEN_WIDTH/HEIGHT/VIEWPORT`;
- `SYSTEM_GRAPHIC_VEHICLEBUFFER_WIDTH/HEIGHT`;
- `COD_HW_INFO_DISPLAY_RES_WIDTH/HEIGHT`.

A targeted byte scan for those keys returned zero hits. This file is not the source of the missing numeric viewport dimensions.

## 6. New renderer-side lead: RenderPipelineStage receives dimensions before allocating buffers

The already extracted `libshark.plugin.renderer.ramses.so` disassembly contains a useful function-level path; this is a targeted read of an existing artifact, not a new ELF inventory.

- `RenderPipeline::RenderPipelineStage::RenderPipelineStage(..., size_t, size_t, ...)` begins at ELF VA `0xDADEC`.
- The constructor preserves its two size arguments in `x23` and `x24` (`0xDAE24`, `0xDAE28`).
- At `0xDAFB4`, it calls `RenderPipelineStage::recreateBuffers(size_t,size_t)` via the PLT, passing `x23` and `x24` unchanged in `x1` and `x2`.
- `RenderPipelineStage::recreateBuffers` begins at `0xDA548`.
- In its render-buffer creation path, it passes the two received dimensions directly to `ramses::Scene::createRenderBuffer` (call at `0xDA830`; another path at `0xDA8E4`).
- It then assembles a `RenderTargetDescription`, creates a render target and assigns it to the render pass.

This establishes that this renderer stage's allocation dimensions are caller-supplied. The 0.25 PBX scale must therefore be applied upstream of `recreateBuffers` if this is the allocator used for the named Superstack targets.

Not yet established:
- the caller that constructs this `RenderPipelineStage` for `scene_base_superstack`;
- whether the constructor's two size arguments are the default offscreen dimensions, already-scaled target dimensions, or dimensions for another pipeline stage;
- whether the two Superstack targets use this exact `RenderPipelineStage` path.

The constructor has no direct callsite within the inspected renderer ELF disassembly; the next step is to resolve its exported/plugin call boundary and the upstream scene/render-pipeline builder that supplies the two size arguments. This is now a more relevant path than repeating the Hmi8 external-content manager scan, which remains a separate API and has no proven join to the Superstack targets.

## Current numeric conclusion

The strongest supported result remains:
- horizontal target scale = 0.25 × default offscreen width and 0.25 × default offscreen height;
- vertical target scale = 0.25 × default offscreen width and 0.25 × default offscreen height.

Absolute pixel dimensions are still **not proven**. No display profile, panel inverse-screen uniform, StageBackground model size, or prototype blur size is substituted for the missing default-offscreen viewport dimensions.
