# OEM ID8 horizontal climate bar

Source: original `LT_Slider_ClimateBar.pbw` and `id8_climatecontrol/widget.pbw`, `scene.pbx`, `effects.res`.

## Parent widget binding

The parent exposes a `temperatureIndicator` instance of the `id8_climatecontrol` asset. Its runtime inputs include:

- `SizeX` ← `ClimateArea_ClimateIndicator_Width`
- `SizeZ` ← `ClimateArea_ClimateIndicator_BarHeight`
- `SizeBarZ` ← the upper-bar-height/total-bar-height calculation
- `Progress` ← current temperature progress
- `CenterGap` ← central gap width
- `Heat_Touch` and `Cool_Touch` ← touch-state inputs
- `Opacity`, `Pulse`, `Composition`

The asset scene contains a base shape plus separate cold/heat gradient and cold/heat touch-gradient layers. The parent widget—not the round dial asset—owns the horizontal temperature indicator.

## Base shader

`assets/oem_id8/climate_bar_base.vert/.frag` are the original TOC-2 shader source, identified by its unique uniform signature and the scene's `WI_HwShader8` material.

The fragment shader:
1. Mixes cold/hot colour masks from texture channels G/B using alpha-aware `colMix()`.
2. Creates slanted left/right outer edges using `u_angle`, `u_Hardness`, `u_HardnessX`, and `sstep()`.
3. Cuts the central gap using mirrored `finalCut` masks driven by `u_Segment`, `u_alphaframe`, `u_gapOffset`, `u_t_cut2`, and `u_gab_0`.

The vertex shader uses per-vertex colour channels as geometry expansion weights:
- R expands one X side,
- B expands/contracts the opposite X side,
- G expands Z height.

The base mesh has **4 vertices** and 2 triangles. Each gradient/touch-gradient mesh has **12 vertices** and 6 triangles. The `.attributes` manifest's `indexArray.count` is the triangle count, not the number of UInt16 indices: the base stores 6 indices and each gradient mesh stores 18.

## Runtime graph connections

Let:

```text
A = SizeX + animCurveTU1(SizeZ)
G = Composition * A
```

Direct base bindings:
- `u_SizeX` = `G`
- `u_angle` = `G`
- `u_gab_0` = `CenterGap`
- `u_opacity` = `Opacity`
- `u_SizeZ` = `SizeZ`
- `u_t_cut2` = `animCurveTU3(SizeZ)`

The two intermediate arithmetic nodes are now decoded:
- `u_gapOffset = 4 * G`
- `u_alphaframe = CenterGap_inPixel(CenterGap) * G`

The scene default for `u_Hardness` is approximately `0.995`; no dynamic connection is serialized for that uniform.

`u_HardnessX` is dynamically connected to a nested node-type-8 expression containing `Composition`, `SizeX`, constants `300`, `1`, `0`, and `addDoubleLinear1.output`. Its complete operation nesting has not yet been decoded; no simplified formula is claimed.

Cold gradient `u_uvX` is driven by `MDL_Composition_Progress_forGradient.output`; heat gradient `u_uvX` is driven by `Progress`. Cold/heat touch layers are separately gated by `Cool_Touch` / `Heat_Touch` and composition comparisons.

## Animation curve handles

The PBW stores incoming/outgoing tangent records alongside every curve key. For most adjacent keys, the previous key's outgoing coordinate is byte-for-byte identical to the next key's incoming coordinate. This strongly suggests shared segment control-point coordinates, but it does not yet prove the exact runtime interpolation convention. The full values are retained in the research archive; the repository's compact curve JSON currently contains keyframe values only.

## meshes.res container — confirmed structure

The climate-bar `meshes.res` begins with the ASCII build header:

```text
[RamsesVersion:27.0.140]
[GitHash:30966]
```

The binary section starts at byte 41. Its first 24 bytes are three little-endian 64-bit fields:

- `57`
- `3405`
- `20`

The third field is the number of table entries. It is followed by exactly 20 records, each 24 bytes long: a 16-byte resource hash and a 64-bit file offset. The table therefore ends at byte 545, which matches the first resource offset. All recorded offsets are monotonic and remain within the 12,427-byte file. The second header field equals the start offset of the final resource in this particular file; the meaning of the first field and whether the second field is a general size/offset field still require cross-file validation.

The resource records are serialized payloads, not zlib streams. At least two resource header tags occur in this file (`0x33` and `0x0e`); their meanings have not been mapped to the current public RAMSES enum and must not be guessed from the current SDK. The final resource (table entry 20, byte offset 3341) is the mesh container. Its 20-entry descriptor table maps 15 unique vertex/index array resources and 5 shader/effect resources. Each array descriptor is 36 bytes: internal hash, decompressed byte count, a zero/reserved field, absolute file offset, serialized resource size, and a resource-kind field. Array resource headers are 32 bytes when unnamed and 53 bytes for the named `GFXIDENTIFIER_INVALID` index arrays; raw array data follows the header.

Cross-check: the same 41-byte text header and 24-byte table-entry layout were observed in the climate-bar, cursor, and round-air `meshes.res` files, with different entry counts and offsets. This confirms that the layout is not a one-off corruption of the climate-bar file.

## Extracted geometry — verified

All 15 unique array payloads were decoded as little-endian float32 or UInt16 data. The type codes are consistent with the manifest: `3 = Vector2f`, `4 = Vector3f`, `5 = Vector4f`, `0 = UInt16`. Each extracted payload length equals `elementCount × elementSize`.

The complete per-mesh arrays (positions, colours, UVs and indices), retaining source float32 precision, are included in the companion JSON extraction artifact.

Key geometry checks:

- `baseShape`: 4 positions at X = −0.5/+0.5 and Z = 0/1; UVs are the four unit-square corners; colour weights are `(0,1,1,1)`, `(1,1,0,1)`, `(1,0,0,1)`, `(0,0,1,1)`; indices are `[0,1,3,1,2,3]`.
- All four gradient meshes use 12 vertices and the same 18-index topology: `[0,1,3,1,2,3,4,5,7,5,6,7,8,9,11,9,10,11]`.
- Cold and heat gradient meshes share their 12-element colour array. The two touch-gradient meshes share a separate colour array. Their UV and position arrays remain distinct.
- Vertex positions are stored in the original local coordinate system. The near-zero Y values are preserved as serialized, not rounded away; the runtime vertex shader and mesh transform determine their rendered orientation.

The `scene.pbx` node transforms were also decoded and applied to the companion export. The common `gradients_t` parent translates Z by `+6`. Child transforms are:

| Node | Rotation Z | Translation X |
|---|---:|---:|
| `cold_gradient` | 180° | +4.7158498764 |
| `cold_gradient_touch` | 180° | +4.7158498764 |
| `heat_gradient` | 0° | −4.5 |
| `heat_gradient_touch` | 0° | −8.0 |
| `base` | 0° | 0 |

Scale is `(1,1,1)` for all listed nodes. The JSON export includes both unmodified local positions and positions with these scene transforms applied. Touch meshes deliberately extend much farther in X than the visible gradient meshes; this is present in the source coordinates and must not be cropped as if it were accidental geometry.

This closes the earlier geometry-extraction gap: the raw vertex coordinates, UVs, per-vertex channel weights, index topology and scene-node transforms are now available directly from the OEM binary.

## Texture resource mapping

The seven `bitmaps.res` TOC entries map to the seven extracted PNGs in TOC order:

| PNG | Original bitmap resource |
|---|---|
| `bitmap_00.png` | `tex_cool_touch3_bitmap` |
| `bitmap_01.png` | `tex_cool_touch4_bitmap` |
| `bitmap_02.png` | `tex_cold_gradient_pulse2_bitmap` |
| `bitmap_03.png` | `tex_cold_gradient_pulse_bitmap` |
| `bitmap_04.png` | `tex_cold_gradient2_bitmap` |
| `bitmap_05.png` | `tex_cold_gradient_bitmap` |
| `bitmap_06.png` | `WI_Texture2d7_bitmap` (base-shape texture) |

This mapping is cross-checked against the seven hashes in `bitmaps.res.ids` and the texture names referenced by the scene materials. It distinguishes the two pulse textures from the static cold/heat gradient and touch textures; the similarly named `cold_gradient` and `cold_gradient2` resources are not interchangeable.

## 45-degree caveat

The shader supports slanted edges whose apparent angle depends on the runtime scalar and rendered aspect ratio. The binary proves that `u_angle` and `u_SizeX` share `G`; it does not prove a universal fixed 45-degree angle.


## Texture pixel inspection and shader sampling — verified

The extracted PNG dimensions and active channels are:

| PNG | Dimensions | Non-constant channels | Observed role |
|---|---:|---|---|
| `bitmap_00.png` | 128×4 | R, A | Cool-touch mask/gradient; touch shader samples R |
| `bitmap_01.png` | 128×4 | R, A | Heat-touch mask/gradient; touch shader samples R |
| `bitmap_02.png` | 254×105 | R (A fully opaque) | Red-channel pulse/gradient field |
| `bitmap_03.png` | 512×512 | G, B (A fully opaque) | Two-channel mask; shader samples G and B independently |
| `bitmap_04.png` | 128×4 | R, A | Red-channel gradient field |
| `bitmap_05.png` | 128×4 | B (A fully opaque) | Blue-channel gradient field |
| `bitmap_06.png` | 254×105 | R (A fully opaque) | Base-shape texture; shader samples R |

These channel facts are measured directly from the decoded PNG pixels. They are distinct from semantic labels inferred from resource names. In particular, `bitmap_03` has no R data; its G and B channels contain separate spatial masks, while A is 255 everywhere. `bitmap_06` has only R varying; G and B are zero and A is 255 everywhere. `bitmap_02` is opaque and uses R only; its far-right column is zero, so the ramp does not wrap continuously at that edge.

The 128×4 touch strips (`bitmap_00`, `bitmap_01`) have identical pixel rows within each image; their R and A channels vary together. `bitmap_04` is a red/alpha strip, whereas `bitmap_05` is a separate blue-only strip with opaque alpha. They must not be reduced to one interchangeable grayscale texture.

The shader source clarifies the sampling paths:
- `effect_02.frag` samples G and B from its texture and applies `u_Color1` / `u_Color2` to those masks before alpha-aware `colMix()`.
- `effect_00.frag` and `effect_01.frag` sample only R from their touch texture and multiply it by the supplied colour. Their vertex shaders attenuate alpha using vertex-colour R.
- `effect_03.vert` rotates its secondary UV by −0.26 radians and offsets it by `u_uvB`; `effect_04.vert` uses a different −3.4-radian transform. These are separate UV sampling paths, not a reason to pre-rotate the source PNGs.

The scene material-to-texture mapping remains the authority for assigning each bitmap to a layer. The channel measurements above deliberately avoid claiming a more specific visual role where the material graph and shader sampler association have not yet been fully cross-joined.


### Spatial layout of the two-channel base mask

A pixel-weighted analysis of `bitmap_03.png` confirms the two masks are arranged horizontally, not vertically:

- G occupies the left side (nonzero X range 0–306; weighted centroid X ≈129.21).
- B occupies the right side (nonzero X range 205–511; weighted centroid X ≈381.79).
- Both channels are constant along Y (all 512 rows have the same per-row channel mean).
- Their overlap from X=205 through X=306 is the smooth transition band; the masks are not disjoint at a hard seam.

This matches the shader's use of the two channels as independently coloured portions of one horizontal bar. The UV orientation in the mesh still determines the final on-screen left/right orientation, so the channel order should be checked together with the actual UVs and scene transforms when reproducing the rendered result.


## Material sampler bindings — binary cross-check and open mismatch

The scene material records expose the sampler names as well as the bitmap resources:

| Scene material | Texture resource | Sampler name in scene |
|---|---|---|
| `mat_cold_gradient` | `tex_cold_gradient_bitmap` | `tex0` |
| `mat_cold_gradient` | `tex_cold_gradient_pulse_bitmap` | `tex1` |
| `mat_heat_gradient` | `tex_cold_gradient2_bitmap` | `tex0` |
| `mat_heat_gradient` | `tex_cold_gradient_pulse2_bitmap` | `tex1` |
| `mat_cold_gradient3` | `tex_cool_touch3_bitmap` | `tex3` |
| `mat_heat_gradient1` | `tex_cool_touch4_bitmap` | `tex3` |
| `baseShape` / `WI_HwShader8` | `WI_Texture2d7_bitmap` | `tex02` |

Important unresolved cross-check: the extracted `WI_Texture2d7_bitmap` PNG has only its R channel varying, whereas the currently extracted base-shader fragment source samples G and B. In addition, the scene material binds the texture to sampler name `tex02`, while the extracted generic shader source declares `tex0`. These facts do not line up, so the generic `effect_02.frag` must not yet be treated as a fully verified, sampler-for-sampler copy of the scene's named `WI_HwShader8.frag`. The source asset explicitly names `shaders/WI_HwShader8.vert` and `shaders/WI_HwShader8.frag`; a correct final reconstruction must reconcile that named shader source (including any uniform renaming/swizzle) against the scene material before reproducing its texture sampling. This is now tracked as an explicit verification gap rather than silently assuming the channel mapping is correct.


## Effects resource TOC cross-check — resolved shader identity, sampler gap remains

The earlier wording that the named WI_HwShader8 source was absent was too strong. The five entries in effects.res can be matched to the five IDs in effects.res.ids by the same reversed-half hash convention used for the other Ramses resource tables. The WI_HwShader8 entry is TOC entry 4 (zero-based), and its payload contains the distinctive base-shader uniform set: u_Segment, u_alphaframe, u_Hardness, u_angle, u_gapOffset, u_t_cut2, u_HardnessX, and u_gab_0.

That payload is the base shader represented by the extracted effect_02.vert/.frag pair. Its binary shader metadata declares sampler tex0; the extracted fragment source also samples tex0.g and tex0.b. Thus the shader identity is confirmed by its resource identity and uniform signature, not merely by guessing from the filename. The earlier “not yet verified copy” wording should be narrowed: the base shader is correctly identified, but its texture binding is still inconsistent with the scene record.

The remaining discrepancy is specifically:
- scene material baseShape / WI_HwShader8 associates WI_Texture2d7_bitmap with sampler label tex02;
- the WI_HwShader8 effect payload declares tex0;
- decoded WI_Texture2d7_bitmap pixels have varying R only, while the fragment shader reads G and B.

The current evidence does not justify silently renaming tex02 to tex0, applying a channel swizzle, or substituting another bitmap. The next verification target is the Ramses material-to-effect binding/serialization convention (including whether tex02 is a scene-side slot identifier rather than the GLSL uniform name) and the bitmap's original GPU pixel format/swizzle metadata. Until those are resolved, keep the exact shader source and exact scene material binding as separate verified facts, and do not claim a pixel-identical base layer.


## Texture channel interpretation — important qualification

The PNG preview's RGBA channel values are not, by themselves, proof of the channels presented to the GLSL sampler at runtime. Ramses Composer's documented texture import path allows the texture object's `format` property to select the channels exposed to the shader; a single-channel R image configured as RGBA is exposed as `RRR1`, while the same source configured as R is exposed as `R001`. Therefore an R-only extracted preview can correspond to different shader-visible G/B values depending on the original texture format setting. The current climate-bar extraction does not yet decode that setting from the legacy bitmap resource header, so the earlier inference “G/B are zero at runtime” is withdrawn.

This narrows the open issue to two independent metadata questions:
1. Which legacy texture format/swizzle is serialized for `WI_Texture2d7_bitmap`, and therefore what values does the shader actually receive for `.g` and `.b`?
2. How does the scene's texture binding label `tex02` resolve to the effect's sampler uniform `tex0`? The scene record visibly stores `tex02`; the effect payload and GLSL visibly declare `tex0`. The current evidence does not establish whether `tex02` is a scene-side slot label mapped by ordinal, a legacy alias, or a genuine mismatch.

The authoritative Ramses Composer documentation for texture-channel conversion is https://ramses-composer.readthedocs.io/en/latest/basics/conventions/README.html#texture-loading-and-conversion. It documents the `R` → `RGBA` shader view as `RRR1`, and the `R` → `R` view as `R001`. This is a useful format-level precedent, not proof that this older BMW asset uses the same serialized setting or exact implementation.


## Texture channel format versus PNG channels — important distinction

Ramses Composer's documented texture conversion rules establish that the decoded PNG channel count is not, by itself, the channel layout seen by GLSL. The Texture object's `format` property controls the Ramses data-buffer format and the shader-visible channel values. For a one-channel (R-only) PNG:

| Texture format | Shader-visible RGBA |
|---|---|
| RGBA or RGB | RRR1 |
| RG | RR01 |
| R | R001 |

Therefore `WI_Texture2d7_bitmap` (the extracted PNG has R-only pixel variation) is compatible with a shader reading `.g` and `.b` **if and only if** its original Texture format expands R into RGB (for example `RGBA`/`RGB`). In that case both G and B receive the same grayscale mask. If its format is `R`, then G and B are constants zero and the shader cannot obtain the two masks from that texture. The PNG inspection alone cannot distinguish these cases.

This also clarifies what evidence is still required: recover the Texture object's serialized format (and any explicit swizzle, if present) from the original Ramses resource/scene metadata. Do not infer the format from PNG mode, the extracted RGBA preview, or the shader's sampler declaration. Ramses Core exposes texture format and swizzle as separate properties; the documented Composer conversion table explicitly describes the channel values seen by GLSL.

The `tex02` versus `tex0` name mismatch remains a separate serialization/binding question. The public documentation confirms that a texture sampler is bound to an effect sampler input, but it does not explain this legacy scene's `tex02` field encoding. No rename or alias is assumed here.


## Texture2D binary format fields — serialization layout recovered from Ramses source

The public Ramses 27 implementation gives the exact `Texture2DImpl` payload order after the base `ResourceImpl` header. `Texture2DImpl::serialize()` writes, in order:

1. `width` — uint32
2. `height` — uint32
3. `textureFormat` — uint32 (the numeric value of `ETextureFormat`)
4. `swizzle.channelRed` — one-byte enum
5. `swizzle.channelGreen` — one-byte enum
6. `swizzle.channelBlue` — one-byte enum
7. `swizzle.channelAlpha` — one-byte enum

The deserializer reads the same fields in the same order. The enum values in `TextureEnums.h` are `R8=0`, `RG8=1`, `RGB8=2`, `RGB565=3`, `RGBA8=4`, `RGBA4=5`, `RGBA5551=6`, `ETC2RGB=7`, `ETC2RGBA=8`, followed by the float and sRGB formats. `ETextureChannelColor` values are `Red=0`, `Green=1`, `Blue=2`, `Alpha=3`, `One=4`, `Zero=5`.

This means the target fields are not an opaque guess: once the `ResourceImpl` prefix length and stream endianness are confirmed for the legacy `.res` wrapper, the format and swizzle can be decoded directly from the texture resource record. The format alone is not enough; the four explicit swizzle bytes must also be read. For the grayscale PNG case, a stored `R8` plus swizzle `(Red,Red,Red,One)` yields shader-visible `RRR1`, whereas `R8` plus `(Red,Zero,Zero,One)` yields `R001`.

### Sampler name versus serialized binding index

Ramses `AppearanceImpl` does not serialize a GLSL sampler's text name alongside each texture binding. It serializes the effect object reference, uniform layout/instance, then each bindable input as a numeric `inputIndex`, referenced data object ID, and data-reference handle. `setInputTexture()` validates the supplied `EffectInput` against the effect hash and sampler data type, then writes the texture-sampler handle into the uniform data field identified by that input's data-field index.

Consequently, a scene-side label such as `tex02` is not, by itself, proof that the GLSL uniform is named `tex02`. It may be an intermediate serialized field/slot identifier. The correct cross-check is to resolve the scene material's referenced effect, enumerate that effect's sampler `UniformInput` names and indices, and compare the serialized appearance uniform-layout field/index to the scene texture-sampler handle. The text label and GLSL name must not be equated until this index-level join is made.

Source implementation references: Ramses `Texture2DImpl.cpp` (`serialize`/`deserialize`), `TextureEnums.h` (format and swizzle enum values), and `AppearanceImpl.cpp` (`serialize`, `setInputTextureInternal`).
