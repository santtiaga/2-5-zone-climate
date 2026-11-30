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

The base mesh has **4 vertices** in the attribute manifest. Its index-array metadata reports a count of 2, but the meaning of that count in this resource format has not yet been verified, so it is not interpreted here as a primitive count. The gradient and touch-gradient meshes each expose 12 vertices and index-array metadata count 6. The four-vertex base is consistent with a compact quad whose silhouette is produced by shader/vertex deformation.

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

The resource records are serialized payloads, not zlib streams. At least two resource header tags occur in this file (`0x33` and `0x0e`); their meanings have not been mapped to the current public RAMSES enum and must not be guessed from the current SDK. The final resource (table entry 20, byte offset 3341) contains a nested mesh/array structure and raw binary data. Its internal array records and payload boundaries are not yet fully decoded, so vertex coordinates and indices are not published as extracted values.

Cross-check: the same 41-byte text header and 24-byte table-entry layout were observed in the climate-bar, cursor, and round-air `meshes.res` files, with different entry counts and offsets. This confirms that the layout is not a one-off corruption of the climate-bar file.

## 45-degree caveat

The shader supports slanted edges whose apparent angle depends on the runtime scalar and rendered aspect ratio. The binary proves that `u_angle` and `u_SizeX` share `G`; it does not prove a universal fixed 45-degree angle.
