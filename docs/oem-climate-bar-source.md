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


## Resource-index and texture-channel correction (2026-12-01)

This section supersedes the older pixel-inspection/channel interpretation above. The previous numeric preview sequence had been treated as main-TOC order, although it was the payload data-index order. Re-reading the original `bitmaps.res` and joining `bitmaps.res.ids` to the main TOC fixes the shift.

### Authoritative main-TOC bitmap mapping

| Main TOC | Resource | Dimensions | Decoded layout | Data index |
|---:|---|---:|---|---:|
| 0 | `tex_cool_touch3_bitmap` | 128 × 4 | RGBA; R and A vary | 1 |
| 1 | `tex_cool_touch4_bitmap` | 128 × 4 | RGBA; R and A vary | 0 |
| 2 | `tex_cold_gradient_pulse2_bitmap` | 128 × 4 | RGBA; R and A vary | 4 |
| 3 | `tex_cold_gradient_pulse_bitmap` | 128 × 4 | RGB; B varies | 5 |
| 4 | `tex_cold_gradient2_bitmap` | 254 × 105 | RGBA; R varies, A opaque | 2 |
| 5 | `tex_cold_gradient_bitmap` | 254 × 105 | RGB; R varies | 6 |
| 6 | `WI_Texture2d7_bitmap` | 512 × 512 | RGB; G and B vary, R is zero | 3 |

The 512 × 512 two-channel mask is therefore `WI_Texture2d7_bitmap`, not one of the 254 × 105 ramps. In the actual decoded pixels:
- G is populated over X=0–306; weighted centroid X≈129.21.
- B is populated over X=205–511; weighted centroid X≈381.79.
- Both channels are constant along Y, and their overlap is the smooth transition band.
- R is zero throughout.

This matches the G/B channel reads in the base fragment shader. The previous claim that this shader/texture pair was inconsistent was an indexing error and is withdrawn.

### Resource format fields

The 72-byte bitmap metadata record stores width, height, numeric format code and four swizzle bytes. For these assets, the observed decoded byte layouts correspond to:
- format code 1: one byte per pixel;
- format code 3: RGB, three bytes per pixel;
- format code 5: RGBA, four bytes per pixel.

All seven horizontal-bar bitmap metadata records carry identity swizzle bytes `[0, 1, 2, 3]`. This is direct evidence from this firmware resource set; do not generalize the numeric codes to other RAMSES versions without checking their metadata.

### Sampler names — verified, apparent suffix was a protobuf tag

The apparent `tex02` / `tex12` / `tex32` strings in earlier hex/strings output were a parsing artifact. The PBX uses field 9, tag `0x4A`, as a length-delimited sampler-name string. For the base material the bytes are:

```text
4a 04 74 65 78 30 32 24 ...
   len=4  "tex0"  ^ 
                  0x32 is the next protobuf tag (field 6, wire type 2)
```

A protobuf-aware walk of all sampler-name fields gives exactly:
- Horizontal climate bar: 7 bindings — `tex0` (3), `tex1` (2), `tex3` (2).
- Round climate slider: 14 bindings — `tex0` (14).

The names match the sampler names in the extracted effect shaders. There is no `tex02` uniform and no texture-to-sampler mismatch here. The earlier warning about `tex02` versus `tex0` is withdrawn.


## Effect source mapping

All five named scene effects have been linked to their exact extracted vertex/fragment source pairs by the effect metadata's embedded shader-resource hash and the payload index. The mapping is in `docs/oem-climate-bar-effect-toc-map.md`. The source files are also retained with semantic filenames in the research ZIP at `climate_bar/shaders/semantic/`.
