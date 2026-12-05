# scene_base_superstack: offscreen target scale recovery (2026-12-06)

## Scope and anti-duplication

This pass hydrates only the two previously missing LFS resources under:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/display_3to1/widgetasset/scene_base_superstack/`

No Hmi8 functions, renderer ELF binaries, StageBackground production blur assets, or prototype blur resources were reprocessed.

Source LFS objects:
- `widget.pbw`: 85 bytes, SHA-256 `79dd3c0cc6e55d68a405d83f28ae7b7621fcda03733565b1195d17e4986a6408`.
- `scene.pbx`: 874 bytes, SHA-256 `5b0a1416b27085cad1396161e46a22f9cab0791f182c918209b376068b2a8bb2`.

Successful focused workflow: [47576706153](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47576706153), artifact `mgu22-scene-base-superstack-decode`, artifact ID `15956650652`, GitHub digest `sha256:b1a9645014f74dc5bfcd7861a570621c9bf9a247295e6ea6cb89159de61f925c`.

## 1. PBW identity

The 85-byte `widget.pbw` contains:
- `eWidgetType_Generate`
- `eWidgetType_SceneBase`
- `eParam_Resource = scene.ptx`

It contains no explicit width/height, scale or resolution values. It identifies the asset as a generated SceneBase resource, but does not give the absolute source dimensions.

## 2. PBX bitmap declarations

The 874-byte `scene.pbx` contains three bitmap declarations in top-level field 3. The nested field 15 float is the bitmap scale coefficient; this field mapping is cross-checked against the already decoded prototype `blur_buffer_4pass/scene.pbx` and the `scene_base/scene.pbx` baseline, where field 15 reproduces the previously documented 0.5 / 0.25 / 1.0 coefficients.

| Bitmap name | PBX field 15 scale |
|---|---:|
| `default_offscreen_bitmap` | 1.0 |
| `superstack_offscreen_bitmap_horizontal` | **0.25** |
| `superstack_offscreen_bitmap_vertical` | **0.25** |

The two Superstack bitmap declarations therefore use one quarter of the default bitmap's scale on each axis, assuming the PBX bitmap scale is applied uniformly to width and height. That corresponds to one sixteenth of the default bitmap's pixel area. This is a relative scale, not an absolute pixel size.

## 3. Render-target links independently repeat the scale

Top-level field 5 contains the render-target records. Their nested field 11 float repeats the same scale, while the record links the bitmap name (field 4) to the target name (field 12):

| Target name | Bitmap name | PBX field 11 scale |
|---|---|---:|
| `default_offscreen` | `default_offscreen_bitmap` | 1.0 |
| `superstack_offscreen_horizontal` | `superstack_offscreen_bitmap_horizontal` | **0.25** |
| `superstack_offscreen_vertical` | `superstack_offscreen_bitmap_vertical` | **0.25** |

This is a direct PBX resource-name join for both targets, not a name-only inference. The bitmap declaration and the render-target record independently encode the same 0.25 coefficient.

## 4. Cross-check against already decoded PBX resources

The same protobuf fields in the previously decoded prototype assets contain:

- `scene_base/scene.pbx`: `default_offscreen_bitmap` field 15 = 1.0 and `default_offscreen` field 11 = 1.0.
- `blur_buffer_4pass/scene.pbx`:
  - `blur_buffer_pass1_bitmap` and `blur_buffer_pass2_bitmap`: fields 15/11 = 0.5;
  - `blur_buffer_pass3_bitmap` and `blur_buffer_output_bitmap`: fields 15/11 = 0.25.

Those are the exact coefficients previously recorded in the resource-join report. The matching field positions in `scene_base_superstack` provide an independent schema-level cross-check that its 0.25 values are bitmap/render-target scale values, rather than unrelated floats.

## 5. What this resolves

- Both named Superstack offscreen targets are explicitly present in `scene_base_superstack/scene.pbx`.
- Each target is linked to its correspondingly named bitmap.
- Both bitmap declarations and target records encode scale 0.25.
- The default offscreen bitmap/target in the same scene is scale 1.0.

The strongest supported relative relationship is therefore:

```text
superstack_offscreen_horizontal.width  = default_offscreen.width  × 0.25
superstack_offscreen_horizontal.height = default_offscreen.height × 0.25

superstack_offscreen_vertical.width    = default_offscreen.width  × 0.25
superstack_offscreen_vertical.height   = default_offscreen.height × 0.25
```

This does not yet yield pixel dimensions because the absolute dimensions of `default_offscreen_bitmap` / `default_offscreen` are not stored in these two PBW/PBX files.

## 6. Remaining absolute-size join

The PBX contains a `scene_camera` node and the three bitmap/target records, but no explicit pixel width or height for the default offscreen source. The camera's nested configuration includes numeric values, including 3.0, but its private field semantics are not fully mapped; none is labelled or established as an absolute pixel dimension. The PBW only references `scene.ptx`.

Next, the Superstack widget/state/applet chain must be joined to this SceneBase resource to identify the runtime source viewport or default offscreen allocation dimensions. The follow-up extraction is isolated to:
- `EventlineNEXT_SuperStack_SharedProxy.pbw`
- `LT_EventlineNEXT_SuperStack.pbw`
- `LT_State_EventlineNEXT_SuperStack.pbw`
- `hmistartmenu/hmisuperstack.pba`

No 1920×640, 1920×720, 2880×960 or other absolute pixel size is inferred from unrelated display profiles, StageBackground model dimensions, panel uniforms, or the prototype blur graph.


## Absolute pixel dimensions (resolved 2026-12-06)

The PBX coefficients are now joined to the runtime `GalLoader` size calculation and the `ISystemPropertyService` screen-width/height values. See [`SUPERSTACK_OFFSCREEN_PIXEL_DIMENSIONS_2026-12-06.md`](SUPERSTACK_OFFSCREEN_PIXEL_DIMENSIONS_2026-12-06.md) for the full protobuf field mapping, allocation call chain and display-profile results. In short, both named SuperStack targets are `ScreenWidth × ScreenHeight × 0.25`: 720×240 for the filesystem's embedded 14.9-inch wide-display coding snapshot, or 480×160 for the 12.3-inch 1920×720 profile (logical render height 640).
