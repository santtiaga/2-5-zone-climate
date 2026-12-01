# ID8 blur-superstack renderer pipeline — binary resource inspection — 2026-12-02

## Scope and evidence

Inspected the already recovered blur_superstack_background/widget.pbw, scene.pbx, meshes.res.attributes and effects.res.ids from the first successful global artifact. Also compared the previously inspected blur_superstack_panel scene. This is a focused binary-string/resource-metadata inspection; it does not decode shader bytecode or source equations.

## Background blur pass graph

blur_superstack_background/widget.pbw explicitly declares a generated/model widget and a sequence of named render passes:
- copy_pass (RenderOrderRank_Copy)
- blur_pass_1_horizontal (RenderOrderRank_1_Horizontal)
- blur_pass_1_vertical (RenderOrderRank_1_Vertical)
- blur_pass_2_horizontal (RenderOrderRank_2_Horizontal)
- blur_pass_2_vertical (RenderOrderRank_2_Vertical)
- blur_pass_3_horizontal (RenderOrderRank_3_Horizontal)
- blur_pass_3_vertical (RenderOrderRank_3_Vertical)

scene.pbx names the same pass graph and shows the texture hand-off pattern: copy pass samples default_offscreen_bitmap; horizontal passes sample superstack_offscreen_bitmap_vertical; vertical passes sample superstack_offscreen_bitmap_horizontal. This supports a separable horizontal/vertical blur pipeline with three iterations (six directional blur passes) after an initial copy pass. The exact kernel width, weights, downsample factor and blend equation are not established by these names alone.

## Shader/effect resource joins

The scene declares three shader names and source paths:
- shd_copy → shaders/shd_copy.frag (vertex shader shaders/shd_base.vert)
- shd_blur_horizontal → shaders/shd_blur_horizontal.frag (vertex shader shaders/shd_base.vert)
- shd_blur_vertical → shaders/shd_blur_vertical.frag (vertex shader shaders/shd_base.vert)

effects.res.ids provides stable hash-to-name joins:
- 0x0D3D971B29B7F5C44670D54C478AB01F → shd_copy
- 0x603B7911D9C48CAB05A793E398B803B8 → shd_blur_horizontal
- 0x30294F7F1B0BC3E3EDAE8DE07000233C → shd_blur_vertical

These are direct joins between the effect resource ID sidecar and named shaders used by the PBX scene. Shader source payloads are not yet extracted from this artifact.

## Mesh metadata

meshes.res.attributes contains repeated declarations for meshes/rectangle.ctm. Each declaration identifies a_Position as Vector3fArray with count 4 and indexArray as UInt16Array with count 2. Repetition corresponds to the several scene mesh instances/passes; it does not imply a different mesh geometry per pass.

## Contrast with blur_superstack_panel

blur_superstack_panel is a distinct composition: a single panel_background mesh/material with shd_panel_background and uniforms u_color, u_opacity, u_invScreenSize, u_scrollAreaFadeParameters, u_scrollAreaInvWM and u_fadeDirection. It samples superstack_offscreen_bitmap_vertical. This is evidence that the blurred superstack image is consumed by a separate panel-background shader which adds colour/opacity and scroll-edge fade behavior.

Together, the two packages expose a reusable compositor pattern: render/copy the superstack to offscreen textures, blur in horizontal/vertical passes, then composite a panel surface with configurable tint/opacity/fade.

## Design-system implications

- Blur is a first-class reusable rendering primitive, not just a pre-baked translucent bitmap.
- Render pass ranks are explicit widget parameters, connecting the local blur graph to the global ordering vocabulary in system_constants.pbconst.
- Panel surface appearance is data-driven through material uniforms, which can vary independently of the blurred source texture.
- The same pipeline can support visual regions beyond climate; it is part of the shared superstack/widget rendering system.

## Next steps

1. Extract Stage, graphicframe, ic_widget_background and id8_colorbackground PBX scenes after the corrected artifact is validated.
2. Recover the shader source payloads referenced by these PBX scenes (likely stored in a separate shader/resource delivery path) and document exact blur/fade equations.
3. Decode numeric RenderOrderRank and GlobalShadow values from PBW/PBCONST resources.
4. Compare the Stage and SuperStackGradientBackground materials with the blur panel to build a reusable visual component catalogue.

## Confidence

- High: named render pass sequence, texture hand-off names, shader names/source paths, effect ID mappings and mesh attribute metadata are directly present in the recovered resources.
- Medium: interpretation as three separable blur iterations and a reusable copy→blur→panel composition, supported by matching PBW/PBX identifiers.
- Not established: exact shader math, blur radius/kernel, texture dimensions, actual pixel output and numeric pass ordering.