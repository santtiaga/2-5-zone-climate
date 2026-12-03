# BMW ID8 climate slider — OEM resource research

> Research log for the OEM horizontal climate temperature bar in BMW MGU22 / ID8.
> This document is the persistent record of findings. Update it when new evidence is extracted; do not repeat completed extraction work without first checking this file.

## Source and scope

- Local source dump used: `bmw mgu22 filesystem`.
- Relevant resource package:
  `rootfs/id8/widgetasset/deliveries/climatecontrol/id8_climatecontrol/`
- Companion package:
  `rootfs/id8/widgetasset/deliveries/climatecontrol/id8_climatecontrol_menutouchfeedback/`
- Main package files: `widget.pbw`, `scene.pbx`, `meshes.res`, `meshes.res.attributes`, `bitmaps.res`, `bitmaps.res.ids`, `effects.res`, `effects.res.ids`.
- The main `widget.pbw` identifies the component as `WIDGET_CLIMATE_BAR`. The package does not contain a file named `LT_Slider_ClimateBar.pbw`; that name should not be used as the package filename for this dump.
- The package is a Ramses resource set. The resource header reports Ramses version `27.0.140` and GitHash `30966`.

## Scene structure and effect bindings

The scene contains the climate bar's gradient layers and a base shape:

| Scene object / material | Effect | Texture sampler binding |
|---|---|---|
| `cold_gradient` / `mat_cold_gradient` | `fx_cold_gradient` | `tex_cold_gradient_bitmap` → `tex0`; `tex_cold_gradient_pulse_bitmap` → `tex1` |
| `heat_gradient` / `mat_heat_gradient` | `fx_heat_gradient` | `tex_cold_gradient2_bitmap` → `tex0`; `tex_cold_gradient_pulse2_bitmap` → `tex1` |
| `cold_gradient_touch` / `mat_cold_gradient3` | `fx_cold_gradient3` | `tex_cool_touch3_bitmap` → `tex3` |
| `heat_gradient_touch` / `mat_heat_gradient1` | `fx_heat_gradient_touch` | `tex_cool_touch4_bitmap` → `tex3` |
| `baseShape` | `WI_HwShader8` | `WI_Texture2d7_bitmap` → scene-side name `tex02` |

Effect IDs from `effects.res.ids`:

- `0x47443C011FD57BCA451FAD18B4019F53` — `fx_cold_gradient`
- `0x5317E4ED2D64BFC4AD70948545BD3208` — `fx_cold_gradient3`
- `0xB3F1D651421606867B16087BFC64B5A9` — `WI_HwShader8`
- `0xC7E99DED3517B6E17C138C3BB72E4C0F` — `fx_heat_gradient_touch`
- `0xE2C5A8D85C27886EB629C142000282B5` — `fx_heat_gradient`

The scene references shader source paths for all five effects under `shaders/`, including `shaders/WI_HwShader8.vert` and `shaders/WI_HwShader8.frag`. These paths are evidence of the referenced source names, not proof that the GLSL source files have already been extracted as standalone files.

## Bitmap inventory

Names and dimensions are derived from the package's bitmap ID table and resource descriptors.

| Bitmap | Dimensions | Ramses format enum value |
|---|---:|---:|
| `tex_cool_touch3_bitmap` | 128 × 4 | 5 |
| `tex_cool_touch4_bitmap` | 128 × 4 | 5 |
| `tex_cold_gradient_pulse2_bitmap` | 128 × 4 | 5 |
| `tex_cold_gradient_pulse_bitmap` | 128 × 4 | 3 |
| `tex_cold_gradient2_bitmap` | 254 × 105 | 5 |
| `tex_cold_gradient_bitmap` | 254 × 105 | 3 |
| `WI_Texture2d7_bitmap` | 512 × 512 | 3 |

The inspected texture descriptors report channel swizzle `0,1,2,3` (identity order: Red, Green, Blue, Alpha, assuming the Ramses enum ordering).

### Format enum interpretation — version caveat

The public Ramses `ETextureFormat` enum is zero-based and ordered:
`R8=0, RG8=1, RGB8=2, RGB565=3, RGBA8=4, RGBA4=5, ...`.
Therefore values `3` and `5` correspond to `RGB565` and `RGBA4` respectively, **if** the MGU22 serialization uses the same enum ordering.

Reference inspected: Ramses `TextureEnums.h`, revision
`068163a64bde899c55e05bfbc99fbfe379ccec7b`:
https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/include/ramses/framework/TextureEnums.h

That source revision reports a nearby Ramses 27.0.130 codebase, whereas the MGU resource header says 27.0.140. Treat the enum mapping as strongly indicated but not yet version-matched to the exact MGU build. Verify against the matching 27.0.140 serialization/runtime source before relying on it in a decoder.

## Bitmap resource block offsets

The following offsets and lengths were previously parsed from `bitmaps.res`. They are useful for repeatable extraction, but should be revalidated against the raw file before implementing a production decoder.

| Bitmap | Block offset | Block length |
|---|---:|---:|
| `tex_cool_touch4_bitmap` | 993 | 470 |
| `tex_cool_touch3_bitmap` | 1463 | 468 |
| `tex_cold_gradient2_bitmap` | 1931 | 17199 |
| `WI_Texture2d7_bitmap` | 19130 | 3459 |
| `tex_cold_gradient_pulse2_bitmap` | 22589 | 507 |
| `tex_cold_gradient_pulse_bitmap` | 23096 | 397 |
| `tex_cold_gradient_bitmap` | 23493 | 16018 |

The prior parser observed a 49-byte per-block header in the examined records. Standard zlib decompression attempts on the payloads did not decode them. Do not assume the payload is zlib; the compression/encoding is still unidentified.

## WI_HwShader8 findings

The effect descriptor exposes parameters with these names:

- Matrices and dimensions: `u_MVPMatrix`, `u_SizeX`, `u_SizeZ`
- Opacity and segment: `u_opacity`, `u_Segment`
- Center-gap controls: `u_alphaframe`, `u_gapOffset`, `u_gab_0`, `u_t_cut2`
- Edge controls: `u_Hardness`, `u_HardnessX`, `u_angle`
- Colors: `u_Color1`, `u_Color2`
- Texture sampler observed in effect descriptor: `tex0`

Previously extracted shader logic indicates that the shader computes two softened side boundaries (`triLeft` and `triRight`) and two center-cut masks (`finalCut_1`, `finalCut_2`), rather than using a fully pre-rendered bar image. This is a working extraction result; preserve the original shader source and verify it against the effect binary before treating any transcribed GLSL as byte-for-byte authoritative.

### Open sampler-name discrepancy

The scene material binding for `WI_HwShader8` uses the scene-side name `tex02`, while the effect descriptor reports sampler `tex0`. This is unresolved. Possible causes include a scene/resource binding alias or Ramses effect-input indexing. Do not rename the sampler or hard-code a mapping until the serialized effect input layout and material binding indices have been decoded.

## Mesh inventory already identified

The scene and `meshes.res.attributes` reference these mesh names:

- `BDA7F8AE99514FA7cold_gradientShape`
- `D7C4E3F1DE9BAB6Fcold_gradient_touchShape`
- `7AA7D89D6ECF96C3heat_gradientShape`
- `5245B1545BD7FDD3heat_gradient_touchShape`
- `C04DC8C7F5C544E9baseShape`

Earlier mesh parsing identified `baseShape` as a four-vertex quad with UVs spanning the unit square and indices `[0,1,3,1,2,3]`. Re-check the raw `meshes.res` if mesh parsing code is changed.

## Next tasks — do not repeat completed work

1. Find the exact Ramses 27.0.140 texture serialization / bitmap payload decoder used by this MGU build.
2. Decode all seven bitmaps to lossless images while preserving original channel values; prioritize `WI_Texture2d7_bitmap`.
3. Decode the effect descriptor's input/sampler layout and resolve scene `tex02` versus effect `tex0`.
4. Extract or reconstruct all five effect vertex/fragment shader sources and verify their hashes/IDs against `effects.res`.
5. Add a reproducible extraction/inspection script and record its invocation and output hashes here.
6. Only after these steps, implement the OEM-equivalent shader and texture pipeline in the web climate app.

## Working rules for this research

- Check this document before re-running an extraction or repeating a conclusion.
- Record every new verified result, command, parser version, source revision, and unresolved discrepancy here in the same change that introduces it.
- Label evidence as **verified**, **inferred**, or **unresolved**. Do not silently promote a hypothesis to a fact.


## New source-code findings — Ramses texture metadata and format enum

Inspected BMW Car IT Ramses source at commit
`068163a64bde899c55e05bfbc99fbfe379ccec7b` (public source tree identifies as the nearby 27.0.130 line, not the exact MGU 27.0.140 build).

### Important correction: serialized format enum

The earlier interpretation of bitmap format values `3` and `5` as `RGB565` and `RGBA4` was based on the public API `ETextureFormat` enum and is incorrect for the internal texture-resource metadata.

Verified in:
- `src/framework/internal/SceneGraph/Resource/TextureResource.h`
- `src/framework/internal/SceneGraph/SceneAPI/TextureEnums.h`

`TextureResource::CreateResourceFromMetadataStream` reads the serialized uint32 directly into internal `EPixelStorageFormat`. In that internal enum, `Invalid=0` is present at the beginning, so:
- value `3` = `RGB8`
- value `5` = `RGBA8`

This changes the likely raw pixel sizes:
- format 3: 3 bytes/pixel
- format 5: 4 bytes/pixel

**Status:** verified for the inspected Ramses source revision; strongly indicated, but not yet version-matched to the exact 27.0.140 MGU build. The previous table's interpretation as RGB565/RGBA4 is superseded.

### Texture metadata serialization layout

Verified in `TextureResource.h`:
- Texture2D metadata serializes width, height, then uint32 pixel-storage format.
- Then four swizzle channel enum values are serialized.
- Then uint32 mip-level count.
- Then one uint32 byte size per mip level.
- Then the generate-mip-chain boolean.

The generic resource metadata wrapper in
`src/framework/internal/Components/ResourceSerializationHelper.cpp`
serializes, before type-specific metadata:
- uint32 resource type ID
- resource name
- uint32 compression-status enum
- uint32 compressed data size
- uint32 decompressed data size

The wrapper then dispatches Texture2D/Texture3D/TextureCube metadata parsing to `TextureResource::CreateResourceFromMetadataStream`.

**Important limitation:** this is the resource metadata stream layout. It does not by itself establish the exact on-disk framing of the MGU `bitmaps.res` blocks or identify their payload compression codec.

### Decoder implications

- Do not interpret bitmap format enum values using the public `ETextureFormat` enum.
- For format values 3 and 5, expect uncompressed RGB8 and RGBA8 pixel payloads respectively if MGU 27.0.140 retains this internal enum.
- Use the serialized mip data sizes as authoritative payload lengths once the bitmap block's metadata region has been located.
- The observed 49-byte block header and unknown payload encoding remain unresolved; the generic Ramses resource wrapper's compression status and compressed/uncompressed sizes are promising fields to correlate with that header, but the mapping has not yet been proven.

### Source references inspected

- `TextureResource.h`: https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/SceneGraph/Resource/TextureResource.h
- `TextureEnums.h`: https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/SceneGraph/SceneAPI/TextureEnums.h
- `ResourceSerializationHelper.cpp`: https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/Components/ResourceSerializationHelper.cpp

### Next focused step

Inspect `ResourceBase` / resource compression implementation and the resource-file reader/writer to determine the exact compression codec and how the generic metadata fields map onto the observed MGU bitmap block header. Do not retry generic zlib guessing without evidence of the codec.


## New finding — Ramses resource compression codec

Inspected:
- `src/framework/internal/SceneGraph/Resource/ResourceBase.cpp`
- `src/framework/internal/SceneGraph/Resource/ResourceBase.h`
- `src/framework/internal/SceneGraph/Resource/LZ4CompressionUtils.cpp`
- `src/framework/internal/SceneGraph/Resource/LZ4CompressionUtils.h`

at Ramses source commit `068163a64bde899c55e05bfbc99fbfe379ccec7b`.

**Verified for this source revision:** Ramses resource compression uses the LZ4 block API:
- compression: `LZ4_compress_default` (Realtime) or `LZ4_compress_HC` (Offline);
- decompression: `LZ4_decompress_safe`, with the expected uncompressed byte count supplied separately;
- the compressed payload is an LZ4 block, not an LZ4 frame (the implementation calls the block API directly).

The generic resource metadata's compression status and compressed/decompressed sizes determine whether a resource payload is stored compressed. `ResourceBase::compress` only attempts compression when the resource data exceeds 1000 bytes, and keeps compressed data only if it is available; `getCompressedDataSize()` returns zero when not compressed.

**Decoder implication:** if the MGU bitmap block's compression status says compressed, decode its payload using an LZ4 block decoder with the metadata's decompressed-size field. Do not expect a frame header or use zlib. The mapping from the previously observed 49-byte MGU block header to the generic resource metadata fields is not yet byte-offset verified, and exact 27.0.140 source parity remains unconfirmed.

Source references:
- https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/SceneGraph/Resource/ResourceBase.cpp
- https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/SceneGraph/Resource/LZ4CompressionUtils.cpp
- https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/SceneGraph/Resource/ResourceBase.h

### Next focused step

Inspect the Ramses resource-file writer/reader serialization code and compare its field order and sizes to the 49-byte MGU bitmap block header. Then test LZ4 block decompression using the actual per-resource compressed size and decompressed size, not guessed offsets.


## New finding — serialized resource payload framing

Inspected `src/framework/internal/Components/SingleResourceSerialization.cpp` at Ramses source commit `068163a64bde899c55e05bfbc99fbfe379ccec7b`.

**Verified for this source revision:**
- `SingleResourceSerialization::SerializeResource` writes the generic resource metadata header first, then writes exactly one data blob.
- If compressed data is available, the blob written is `getCompressedResourceData()`; otherwise it writes `getResourceData()`.
- `DeserializeResource` first parses the metadata header, then reads exactly `compressedSize` bytes for compressed resources, or `decompressedSize` bytes for uncompressed resources.
- Compressed resources are restored with compression level `Offline`, the metadata's decompressed size, and the resource hash.

This confirms the conceptual payload framing and the fact that the generic metadata sizes directly bound the following blob. It does **not** yet prove that the local `bitmaps.res` is byte-for-byte a direct concatenation of these single-resource records, nor does it map the prior 49-byte observation to a complete metadata header. The file may have additional package/index framing around these records.

Source:
https://github.com/bmwcarit/ramses/blob/068163a64bde899c55e05bfbc99fbfe379ccec7b/src/framework/internal/Components/SingleResourceSerialization.cpp

### Current decoder state

The codec is now identified for the inspected Ramses implementation: raw LZ4 block, with expected output length supplied externally. The remaining blocker is locating the exact metadata and payload boundaries in the MGU bitmap package and confirming the 27.0.140 build uses the same serialization path. Next inspection should target the package reader/writer and the raw bytes around one known bitmap record, rather than trying alternative compression algorithms.


## Located source archives in ChatGPT Library (2026-11-30)

The user asked to reuse previously uploaded archives rather than request another upload. Located and materialized these existing Library files:

1. `id8_climatecontrol_oem.zip` — 56,175 bytes. ZIP inventory confirms it contains:
   - `id8_climatecontrol/bitmaps.res` — 39,511 bytes
   - `bitmaps.res.ids`, `effects.res`, `effects.res.ids`, `meshes.res`, `meshes.res.attributes`, `scene.pbx`, `widget.pbw`
   - companion `id8_climatecontrol_menutouchfeedback` resources.
   This is the exact resource package previously analyzed for the seven climate-bar textures.

2. `mgu22_climate_payload.zip` — 10,405,421 bytes. ZIP inventory includes the broader MGU22 payload, including:
   - `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/LT_Slider_ClimateBar.pbw`
   - `LT_Slider_ClimateRound.pbw` and other climate widgets
   - the `swfk_0000a6b1_007_023_004/rootfs/id8/widgetasset/deliveries/climatesliderround/...` resources and related climate assets.

Both archives were successfully materialized to the current working container:
- `/mnt/data/mgu_archives/id8_climatecontrol_oem.zip`
- `/mnt/data/mgu_archives/mgu22_climate_payload.zip`

The binary extraction/decompression pass was **not completed in this turn** because the data-analysis capability was temporarily unavailable. No claim is made that the 39,511-byte bitmap payload has now been decoded. Next action: extract the exact `bitmaps.res` from the already-materialized OEM ZIP, inspect the raw bytes and metadata, and validate the LZ4 block boundaries against the Ramses serialization findings above. No new user upload should be requested.


## Project application — climate strip geometry update (app 0.1.4)

Applied the already-established strip geometry requirements to the rear-climate canvas in `main.js`:

- Retained 25 selectable positions for 16.0–28.0 °C at 0.5 °C increments.
- Replaced the previous centre-dependent tick drawing with a consistent 3-row parallelogram construction. Each inner mark has a constant width and both long edges share the same 45-degree slope.
- The first and last marks keep their outward-facing edge vertical; only their inward-facing edge is beveled.
- Changed the selection marker's side inset from a 60-degree slope approximation (`row / sqrt(3)`) to one pixel per row, producing 45-degree sides.
- Preserved the existing 4x marker width, lowered overlap with the strip, colours, dimensions, and all climate read-only behavior.

Files changed:
- `main.js` — strip and marker geometry; displayed build label/log updated to 0.1.4.
- `app.json` — version bumped to 0.1.4.
- `README.md` — documented the geometry change and its evidence status.

**Evidence boundary:** this is a code-level geometry correction from the previously recorded UI requirements. It is not yet a pixel-verified reproduction of the OEM climate bar. OEM textures, exact shader parameters, and effect/material binding are still pending extraction from the resource archives. No OEM shader or texture values have been fabricated or hard-coded.

### Archive availability

Located two existing Library archives (no re-upload requested):
- `id8_climatecontrol_oem.zip` — 56,175 bytes.
- `mgu22_climate_payload.zip` — 10,405,421 bytes.

Both were materialized to the working container under `/mnt/data/mgu_archives/`. The raw archive bytes have not yet been inspected in this work segment, so no new claims are made about their internal file inventory or texture contents.

### Verification status for 0.1.4

- Static source edits committed successfully.
- The 25-position count follows directly from `(28 - 16) / 0.5 + 1`.
- Runtime screenshot / pixel comparison and automated build/test execution have not been performed in this work segment.
- Next: resume binary inspection of `bitmaps.res` from the already located archive; then implement a lossless texture decoder and compare the rendered bar against the OEM resources before further styling changes.


## 0.1.5 interface implementation — repeated tick geometry

The extracted ID8 division shader is now preserved as source under
`assets/oem_id8/fx_divisions.vert` and `assets/oem_id8/fx_divisions.frag`.
The vertex shader multiplies the horizontal texture coordinate by
`u_segments`; the fragment shader applies `fract(uvB.x)` and the
`subdivs()` boundary mask. The mask width depends on `v_scale` and the
segment count, and final alpha also depends on the sampled texture red
channel, `fade1`, scroll-area fading and `u_Opacity`. Therefore the
extracted GLSL confirms periodic segment construction, but does not by itself
give a pixel-exact tick silhouette without the matching texture and runtime
uniform values.

The app's current rear temperature strip uses a separate explicit geometry
contract established during interface review:

- 25 positions from 16.0 to 28.0 °C, inclusive, in 0.5 °C increments.
- Interior marks are parallelograms with 3 px vertical height and 3 px horizontal
  edge displacement (45-degree sides).
- The visible gap is 1 px at both top and bottom; bounding boxes overlap to
  compensate for the skew.
- The first mark keeps its outer left edge vertical; the last keeps its outer
  right edge vertical.
- The MGU app's `ctx.canvas()` returns a `Recorder`, not the lower-level pixel
  `Canvas`. The renderer records anti-aliased `Recorder.quad()` operations for
  each mark; this primitive is present in the exact MGU App Kit revision pinned
  by the build workflow.
- The browser preview uses the same dimensions, skew, spacing and end-edge
  rules. A shared test validates mark count, side vectors, endpoint alignment
  and visible gaps.

This is an implementation of the agreed UI geometry, **not** a claim that the
OEM division shader or bitmap output has been fully reproduced. Exact texture
sampling, alpha/fade behavior, shader uniform values and runtime animation
remain separate reconstruction tasks.


## 0.1.6 — round-slider curve study in browser preview

Added a dedicated **Round slider lab** page to the browser simulator. It uses the already extracted `progress_u_Scale` and `outline_round_u_Scale` keyframes and their relative incoming/outgoing Bezier handles from the original `id8_climate_slider_round/widget.pbw` (see [`oem_climate_round_curves.js`](../../oem_climate_round_curves.js) and [oem-climate-round-curves.md](../runtime/oem-climate-round-curves.md)).

The browser preview evaluates each cubic segment by solving its graph-time coordinate with 36-step bisection, then evaluates the value coordinate. The graph-time scrubber spans the source key range 0–320. Temperature is independently adjustable from 16–28 °C.

**Evidence boundary:**
- Verified/source-derived: both curve point sets, tangent vectors, graph-time endpoints, and curve evaluation method already committed in [`oem_climate_round_curves.js`](../../oem_climate_round_curves.js).
- Provisional visualization only: circular 360° track, tick positions/count, ring radii, and the temperature-to-progress mapping. These are scaffolding to inspect the recovered curve outputs, not recovered OEM geometry or touch calibration.
- The new page does not alter the existing rear climate strip or MGU read-only implementation.


## 0.1.7 — layered round-slider study

Expanded the browser Round slider lab using the already decoded ID8 round-slider scene graph and effect research:

- Added separate visual layers for progress background, progress, round outline, reflection, reflection frame/mid, and edit-mode glow.
- Added browser controls for `Opacity`, `ReflectionOpacity`, and `IsEditMode`.
- The displayed reflection output follows the recovered arithmetic connection `ReflectionOpa = ReflectionOpacity × Opacity`.
- The two glow layers are represented by one combined SVG glow visualization and are enabled by the `IsEditMode` control; the recovered PBW connects `u_Glow <- IsEditMode` and gates both objects through `WI_booleanOp3`.
- Added a 48-division radial preview. Its spacing/opacity is a shader-inspired approximation based on the recovered `fx_divisions` logic: `u_segments`, `fract(uvB.x)`, `subdivs()`, `scaleWidth = mix(0.007, 0.002, v_scale)`, and `hardness = 800/num`.

**Evidence boundary:** scene object names/material/effect/texture relationships and runtime graph connections are source-derived from the PBX/PBW and are documented in [oem-climate-round-scene-bindings.md](../materials/oem-climate-round-scene-bindings.md), [oem-climate-runtime-graph.md](../runtime/oem-climate-runtime-graph.md), and [oem-climate-effect-toc-map.md](../resources/oem-climate-effect-toc-map.md). The reflection multiplication and edit-mode glow gate are recovered graph facts. However, the browser does not yet have the OEM bitmap textures, exact meshes, all resolved shader-to-effect name bindings, or live uniform values. All SVG layer radii, paths, colours, angular placement, 48-division count, glow blur, and the division shader's 2D-to-radial adaptation are provisional presentation scaffolding. This is not a pixel-exact reconstruction and does not change the read-only MGU app.

Static JavaScript syntax check of `web-preview/index.html` passed after this change. No browser runtime screenshot or visual comparison against the BMW OEM screen was performed.


## 0.1.8 — division shader inspector and parent-input controls

Added a division-shader diagnostic panel to the browser Round slider lab. It exposes `NumSegments`, division `u_Scale`, and `u_Opacity`, and plots the one-dimensional alpha mask implied by the extracted `fx_divisions` fragment shader.

The plot follows the recovered shader equations directly:

- `hardness = 800.0 / num`
- `scaleWidth = mix(0.007, 0.002, v_scale)`
- `width = scaleWidth * num`
- `sep = clamp((fract(uvB.x) - width) * hardness, 0, 1) * clamp(((1 - fract(uvB.x)) - width) * hardness, 0, 1)`
- final division multiplier: `u_Opacity - sep`

The controls use the parent PBW's `NumSegments` input and the effect uniforms `u_Scale` and `u_Opacity`. The shader's `u_segments` is the vertex-side value receiving that segment count. The current SVG radial ticks remain only a schematic layout; the diagnostic plot is the part that reproduces the scalar mask equation.

### New parent-widget evidence recorded

The decoded `LT_Slider_ClimateRound.pbw` parent topology identifies `ClimateRoundSlider` as the round-slider asset instance and `ClimateRoundTouchArea` as a separate input widget. Parent inputs include `SizeX`, `Opacity`, `Composition`, `NumSegments`, `CurrentStateComputed`, `AutomaticMode`, `IsEditMode`, `Darken`, `Heating`, `Cooling`, `Active`, and `ReflectionOpacity`. The plus/minus controls are separate button widgets and their cursor mesh is not the round progress-ring mesh. See [oem-climate-parent-widget-topology.md](../geometry/oem-climate-parent-widget-topology.md).

### Evidence boundary / texture and mesh status

The repository currently contains the decoded shader text, curve records, scene binding tables and a cursor mesh record. It does **not** contain the round widget's decoded bitmap payloads or its progress-ring mesh vertex/UV/index buffers. The scene binding names identify the bitmap resources semantically, but the exact resource TOC cross-reference is unresolved for several effects and textures. No OEM texture pixels, ring dimensions, mesh silhouette, or UV-to-angle mapping have been fabricated in this iteration. The already located source archives remain the required source for the binary texture/mesh extraction pass; until that pass can be run and validated, the SVG ring remains explicitly provisional.

Static JavaScript syntax validation passed for the updated browser preview. No browser runtime capture, pixel comparison, MGU build, or on-car validation was performed for 0.1.8.
