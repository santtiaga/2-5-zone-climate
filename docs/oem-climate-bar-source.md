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

The `baseShape` binding connects both `u_SizeX` and `u_angle` to the same `multiplyDivide16.outputX`. Thus the edge slope follows the bar's width/height scaling rather than using a fixed CSS angle. When `u_SizeX` is the width-to-height ratio, the shader's UV-space slope converts to 45° in screen coordinates.

The vertex shader uses per-vertex colour channels as geometry expansion weights:
- R expands the left/right X side,
- B contracts the opposite X side,
- G expands Z height.

This confirms the slanted sides and central gap are shader-generated, not ordinary CSS borders or a simple rectangular fill.

## Runtime graph connections

- Base `u_Color1` = `Content_Climate_Cold2_V4`
- Base `u_Color2` = `Content_Climate_Hot2_V4`
- Base `u_gab_0` = `CenterGap`
- Base `u_opacity` = `Opacity`
- Base `u_SizeZ` = `SizeZ`
- Base `u_SizeX`, `u_gapOffset`, `u_angle`, `u_HardnessX` and related geometry controls are driven by the `multiplyDivide16` / `addDoubleLinear1` graph.
- Cold gradient `u_uvX` is driven by `MDL_Composition_Progress_forGradient.output`; heat gradient `u_uvX` is driven by `Progress`.
- Cold/heat touch layers are separately gated by `Cool_Touch` / `Heat_Touch` and composition comparisons.

## What this establishes

The original horizontal bar is not a set of independent rectangular tick marks. It is a shader-composed base/gradient system with a parametrically generated slanted outline and a central cutout. The exact numeric `u_angle` value still depends on the decoded SizeX/Composition graph and runtime parent parameters; it must not be hardcoded as 45 degrees without evaluating that graph.
