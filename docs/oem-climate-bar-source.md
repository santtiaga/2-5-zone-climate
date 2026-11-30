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

The fragment shader performs three important operations:

1. Mixes cold and hot colour masks from texture channels G and B, using alpha-aware `colMix()`.
2. Creates the slanted left and right outer edges using `u_angle`, `u_Hardness`, `u_HardnessX`, and the `sstep()` smooth transition.
3. Cuts the central gap using two mirrored `finalCut` masks driven by `u_Segment`, `u_alphaframe`, `u_gapOffset`, `u_t_cut2`, and `u_gab_0`.

The `baseShape` binding connects both `u_SizeX` and `u_angle` to `multiplyDivide16.outputX`. The latter is `Composition * (SizeX + animCurveTU1(SizeZ))`. The same scalar participates in further inline arithmetic for `u_gapOffset` and `u_alphaframe`, so those uniforms must not be described as direct connections to that scalar or to `CenterGap_inPixel`.

The vertex shader uses per-vertex colour channels as geometry expansion weights:
- R expands the left X side,
- B expands/contracts the opposite X side,
- G expands Z height.

This confirms the slanted sides and central gap are shader-generated and mesh-expanded, not ordinary CSS borders or a simple rectangular fill.

## Runtime graph connections

Directly verified bindings:

- Base `u_Color1` = `Content_Climate_Cold2_V4`
- Base `u_Color2` = `Content_Climate_Hot2_V4`
- Base `u_gab_0` = `CenterGap`
- Base `u_opacity` = `Opacity`
- Base `u_SizeZ` = `SizeZ`
- Base `u_SizeX`, `u_angle` = `multiplyDivide16.outputX`
- Base `u_t_cut2` = `animCurveTU3(SizeZ)`
- Base `u_gapOffset` = inline arithmetic node combining constant 4 and `multiplyDivide16.outputX`; exact operator still to be decoded
- Base `u_alphaframe` = inline arithmetic node combining `CenterGap_inPixel(CenterGap)` with `multiplyDivide16.outputX`; exact operator still to be decoded

The exact source graph for `u_Hardness` and `u_HardnessX` is not yet confirmed. Do not infer their drivers from the neighbouring geometry graph.

Cold gradient `u_uvX` is driven by `MDL_Composition_Progress_forGradient.output`; heat gradient `u_uvX` is driven by `Progress`. Cold/heat touch layers are separately gated by `Cool_Touch` / `Heat_Touch` and composition comparisons.

## What this establishes

The original horizontal bar is a shader-composed base/gradient system with a parametrically generated slanted outline, dynamically expanded mesh, and central cutout. The exact numeric `u_angle` value depends on the runtime `SizeX`, `SizeZ`, `Composition`, and animation-curve evaluation; it must not be hardcoded as 45 degrees without evaluating that graph.
