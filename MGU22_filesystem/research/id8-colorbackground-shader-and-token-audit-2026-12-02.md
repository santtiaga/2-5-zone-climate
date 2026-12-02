# ID8 ColorBackground shader reconstruction and token-coverage audit — 2026-12-02

## Scope and method

This pass re-opened the nested `mgu22-global-id8.zip` corpus and decoded the ColorBackground `scene.pbx` at protobuf-wire level, inspected the Ramses `effects.res` embedded GLSL source and `meshes.res.attributes`, and searched the full 6,406-entry archive for previously identified dimension/font/text-class tokens.

This is a binary/string-level reconstruction of the resource payload. The shader source is directly present in the effect resource. Numeric runtime values for the color and blend uniforms are not supplied by the PBX defaults inspected here.

## ColorBackground scene and mesh

Asset path:

`id8/widgetasset/deliveries/colorbackground/id8_colorbackground/`

Scene structure:
- Root node: `root`
- Widget node: `|WIDGET_COLORBACKGROUND`
- Child node: `|WIDGET_COLORBACKGROUND|colorpicker`
- Mesh/material object: `colorpickerShape` / `mat_colorcard`
- Effect: `fx_colorcard`
- Bitmap: `tex_colorcard_RUEKO_bitmap`

The mesh attribute manifest contains exactly four vertices for each attribute:
- `a_Position`: Vector3fArray, count 4
- `a_TextureCoordinate`: Vector2fArray, count 4
- `a_TextureCoordinate1`: Vector2fArray, count 4
- `indexArray`: UInt16Array, count 2

This is consistent with a simple two-triangle quad surface rather than a complex 3D model. Exact vertex positions/UV values are stored in the CTM mesh payload and were not numerically decoded in this pass.

The PBX defines the root and widget transform scale vectors as 1,1,1; nested child transforms also show identity/default transforms. The effect's initial uniform values in PBX include `u_Opacity = 1`, while `u_SizeX`, `u_SizeZ`, and the blend boundaries are zero/default placeholders. The three color uniforms are wired to the ColorA/ColorA2/ColorB parameters and are runtime inputs, not baked palette constants.

## Embedded vertex shader: geometry expansion and clipping

The embedded vertex shader uses GLSL ES 1.00 and declares:
- `u_SizeX`, `u_SizeZ`
- `u_MVPMatrix`, `u_MMatrix`
- scroll-area fade uniforms
- two UV sets: `a_TextureCoordinate`, `a_TextureCoordinate1`

The mesh is expanded in local X/Z according to its UV coordinates:
- `p.x += uv.x * (u_SizeX - 1.)`
- `p.z += uv.y * (u_SizeZ - 1.)`

The shader transforms the vertex into scroll-area coordinates and calculates two directional fade factors from `u_ScrollAreaDirection` and `u_ScrollAreaFadeParameters`. The two factors are clamped in the fragment shader and multiplied into final alpha.

Practical implication: ColorBackground is a scalable quad with built-in scroll-area fade support, not just a static bitmap rectangle.

## Embedded fragment shader: three-color segmented gradient

The fragment shader is also GLSL ES 1.00. It samples `tex1` using the first UV set and reads the second UV set's X coordinate as the gradient position:

`float ramp2 = uv1.x;`

It declares three runtime colors:
- `u_Color1`
- `u_Color2`
- `u_Color3`

The shader uses piecewise color intervals:
1. Before `u_blendABEnd`: blend Color1 → Color2, with interval `u_blendABStart` to `u_blendABEnd`.
2. A second Color1-only interval is guarded by `u_blendAAEnd`; in the compiled source `u_blendAAEnd` is constant-optimized to 0.0, so this branch is not expected to contribute for normal non-negative gradient positions.
3. Before `u_blendBCEnd`: blend Color2 → Color3 using `u_blendBCStart` to `u_blendBCEnd`, with a fixed ramp bias of 0.30.
4. Before `u_blendCDEnd`: hold Color3 → Color3 over `u_blendCDStart` to `u_blendCDEnd`.

The interpolation function is:

`mix(t, t*t, -bias)`

The shader premultiplies RGB by alpha before interpolation, un-premultiplies with a denominator floor of 0.05, then multiplies output alpha by:
- sampled bitmap red channel (`smpl.r`)
- `u_Opacity`
- the product of the two scroll fade factors.

The sampled bitmap therefore acts as a mask/shape modulation channel; it is not itself the source of the three palette colors.

### What can and cannot be reconstructed

Directly established:
- Two UV sets serve different purposes: first UV samples the mask; second UV X controls the gradient.
- Three runtime color channels are interpolated in multiple intervals.
- The Color2→Color3 interval has a non-linear bias of 0.30.
- The texture's red channel modulates alpha.
- Scroll-area fade modulates final alpha.
- Geometry scales in X/Z through runtime size uniforms.

Not established:
- Actual RGB/alpha values for any palette.
- Runtime blend-boundary values (`u_blendABStart/End`, `u_blendBCStart/End`, `u_blendCDStart/End`).
- Actual four mesh vertex/UV coordinates.
- Exact dimensions and pixel content of `tex_colorcard_RUEKO_bitmap` from the RES payload.

## Archive-wide token coverage audit

A full byte search across the 6,406-entry nested archive found the following references:

| Token | Files containing token |
|---|---|
| `Tiles_Slider_BarWidth` | `LT_Tile_Slider.pbw`, `LT_Tile_ChargingTarget.pbw` |
| `AmbientLight_ColorCard_Width` | `LT_Button_Labeled_ColorCard.pbw`, `LT_Button_CarPaint.pbw`, `LT_Label_Popup_Header_CarPaint.pbw`, `LT_Matrix_ColorSelection.pbw`, `ColorConfigurationPreview.pbw` |
| `Global_FontSize_StandardSmall` | `ImportCustomTextclass.pbw`, `LT_Button_DeviceList.pbw`, `LT_Button_Selection.pbw`, `LT_Label_Lyrics.pbw` |
| `TextClass_Widget_Header` | `LT_Tile_MyModes.pbw`, `BasicStartmenuWidgetTitle.pbw` |

No independent global parameter-table file, font directory, or font binary was found in the 6,406-entry corpus. This is a corpus-bounded negative result, not proof that the full MGU22 filesystem lacks those resources; the archive may contain references whose values are supplied by another runtime package or omitted source corpus.

The repeated token references show that the named dimensions/classes are shared dependencies, but do not reveal their numeric values.

## Reconstruction guidance

1. Recreate ColorBackground as a four-vertex scalable quad with two UV sets.
2. Keep mask sampling and gradient-position coordinates separate.
3. Implement the three-color piecewise gradient and the Color2→Color3 bias of 0.30.
4. Preserve premultiplied-alpha interpolation, mask-red alpha modulation, opacity, and scroll fade.
5. Keep all blend thresholds and colors data-driven; do not substitute guessed RGB values or threshold positions.
6. Treat dimension/font tokens as unresolved shared parameters until a source that actually defines their values is found.
7. Do not equate this asset with the missing ColorCard/AmbientColorPreview delivery paths.

## Evidence confidence

- **Directly decoded:** scene node names, mesh/material/effect/bitmap joins, four-vertex attribute counts, GLSL source, uniform names, shader operations, and archive-wide token occurrence lists.
- **Strong structural interpretation:** scalable two-triangle color surface, mask/gradient UV separation, segmented three-color gradient.
- **Not established:** actual runtime colors, blend thresholds, CTM vertex/UV numbers, bitmap dimensions/pixels, and resolved global font/layout values.
