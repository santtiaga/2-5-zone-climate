# ID8 decoded textures and mesh topology — 2026-12-02

## Verified extraction run

- Workflow: [46763038707](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46763038707)
- Artifact: `mgu22-global-id8`, ID `15548697690`, 14,472,611 bytes.
- Artifact SHA-256: `1195fc7851d5e721116e5dcc27f48b40446e004cca604492e4412a8e62abb77f`.
- The artifact ZIP contains the global inspection ZIP, which includes the original eight package folders and a `decoded-assets/` tree.
- Decoding completed successfully for all eight selected package folders. The output contains 20 PNG textures and raw mesh attribute arrays with JSON manifests.

## Bitmap inventory

| Package | Texture | Dimensions | Decoded mode |
|---|---|---:|---|
| Radiobutton | tex_outer_bitmap | 35×35 | RGBA |
| Radiobutton | tex_frame_bitmap | 35×35 | RGBA |
| Checkbox | tex_frame2_bitmap | 36×36 | RGBA |
| Checkbox | tex_checkmark_bitmap | 33×33 | RGBA |
| Checkbox | pasted__tex_checkmark1_bitmap | 36×36 | RGB |
| DirectTouchButton | tex_twoSegments_bitmap | 120×33 | RGBA |
| DirectTouchButton | tex_threeSegments_bitmap | 120×33 | RGBA |
| DirectTouchButton | tex_shadow_bitmap | 239×236 | RGB |
| DirectTouchButton | tex_oneSegment_ShadowHighlight_bitmap | 120×33 | RGBA |
| OnOffSwitch | tex_body1_bitmap | 64×64 | RGB |
| OnOffSwitch | tex_body_bitmap | 64×64 | RGB |
| TouchFeedback | WI_Texture2d1_bitmap | 512×512 | RGBA |
| TouchFeedback | WI_Texture2d2_bitmap | 512×512 | RGBA |
| Selectionbar | tex_tile_bitmap | 32×4 | RGBA |
| Selectionbar | tex_shadow_outer_bitmap | 64×4 | RGB |
| Selectionbar | tex_noise_tile_bitmap | 64×64 | RGBA |
| Selectionbar | tex_edge_bitmap | 4×32 | RGB |
| Selectionbar | tex_ManubarMask_bitmap | 128×4 | RGB |
| Selectionbar | WI_Texture2d2_bitmap | 4×128 | RGB |
| Selectionbar | WI_Texture2d1_bitmap | 325×480 | RGB |

The PNGs are decoded source bitmaps, not final screenshots of the rendered controls. Their colour channels may be masks, ramps, noise or shader inputs. In particular, do not interpret the colourful gradients in the control textures as the literal on-screen control colours without applying the original material/shader.

## Mesh topology findings

The decoded `Vector3fArray` positions and `UInt16Array` index buffers reveal the following exact topology:

| Component / shape | Vertices | Indices | Triangles | Position bounds (X,Z) |
|---|---:|---:|---:|---|
| OnOffSwitch / bodyShape | 1,398 | 1,944 | 648 | approximately 0..1 × 0..1 |
| DirectTouchButton / shadowShape | 36 | 54 | 18 | X 3.176..27.475; Z -12.420..11.879 |
| DirectTouchButton / backgroundShape | 4 | 6 | 2 | 0..1 × 0..1 |
| DirectTouchButton / segmentbarShape | 40 | 60 | 20 | 0..1 × 0..1 |
| Selectionbar / triangleShape | 7 | 9 | 3 | -1..1 × -1..1 |
| Selectionbar / triangleMenubarShape | 7 | 9 | 3 | -1..1 × -1..1 |
| Selectionbar / selectionbarShape | 4 | 6 | 2 | 0..1 × 0..1 |
| Selectionbar / selectionbarMenubarShape | 4 | 6 | 2 | 0..1 × 0..1 |
| Selectionbar / edge_rightShape | 4 | 6 | 2 | 0..3 × 0..1 |
| Selectionbar / shadow_edgeShape | 4 | 6 | 2 | 0..50 × 0..1 |
| Checkbox / frameShape | 4 | 6 | 2 | -16.5..16.5 × -16.5..16.5 |
| Checkbox / checkmarkShape | 4 | 6 | 2 | -16.5..16.5 × -16.5..16.5 |
| Checkbox / checkmarkbgShape | 4 | 6 | 2 | -16.5..16.5 × -16.5..16.5 |
| Radiobutton / outerShape | 4 | 6 | 2 | -17.5..17.5 × -17.5..17.5 |
| Radiobutton / frameShape | 4 | 6 | 2 | -17.5..17.5 × -17.5..17.5 |
| TouchFeedback / TouchFeedbackShape | 4 | 6 | 2 | 0..1 × 0..1 |
| MenuDock / Menudock_GlowShape | 4 | 6 | 2 | 0..1 × 0..1 |
| MenuDock / Menudock_CursorShape | 4 | 6 | 2 | X -6..7; Z 0..1 |

### Important deductions

1. **OnOffSwitch is the major procedural geometry exception.** Its body is not a four-vertex quad: the decoded mesh has 1,398 vertices and 648 triangles, with position/UV/color attributes. The switch's rounded/variable body contour is therefore substantially represented in mesh geometry, while the two 64×64 bitmaps and `u_uncheck`/colour uniforms contribute material state. Exact vertex-to-visual mapping and the shader's colour math remain to be examined.
2. **Checkbox and Radiobutton use texture-on-quad layers.** Their principal meshes are four-vertex/two-triangle planes. Checkbox separates frame, checkmark and checkmark-background into independent quads; Radiobutton has separate outer and frame quads.
3. **Selectionbar is a nine-layer geometry/material construction**, not one rounded rectangle: panel, menubar, triangle, menubar triangle, right edge, shadow plane and shadow edge are independent scene branches (plus associated effect/shadow branches). The small 4×32 and 32×4 textures and masks are intended for edge/strip treatment, not full-resolution imagery.
4. **DirectTouchButton's segmented control is a separate 40-vertex/20-triangle mesh** with three UV attribute sets, matching its shader's multiple segment textures. This strongly supports a shader-driven multi-segment renderer.
5. **TouchFeedback is a full-screen-normalized quad with two 512×512 textures.** The shader, not the mesh, determines the touch ripple/feedback appearance.

## Visual inspection

A contact sheet was generated from the 20 decoded PNGs and inspected. It shows:
- small frame/ring/checkmark bitmaps for the selection controls;
- separate segment-count bitmaps and a shadow texture for DirectTouchButton;
- two 512×512 TouchFeedback inputs with visibly different texture character;
- narrow tile/edge/menubar masks and noise inputs for Selectionbar;
- 64×64 switch body textures.

The contact sheet is a diagnostic view of raw inputs, not an OEM screenshot. Its rendered colour appearance is not evidence of final UI colours.

## Remaining work

- Reconstruct OnOffSwitch mesh contours and normals/UV mapping, then correlate mesh segments to the shader.
- Inspect the two TouchFeedback textures statistically and correlate them with the fragment shader inputs.
- Decode Selectionbar panel and edge shaders sufficiently to reproduce noise, masks, navigation transparency and shadow.
- Trace DirectTouchButton segment geometry and all three UV sets to the segment shader samplers.
- Add global geometry and colour token values from the constant registries; avoid guessing dimensions from normalized mesh coordinates.
- Extend the same extraction/decoding pipeline to Start Menu, Tiles, Titlebar, Statusbar and Toolbelt asset families.

## Reproducibility

Decoded outputs are in workflow artifact `15548697690` from run `46763038707`. The workflow now installs the required LZ4/Pillow dependencies and runs both mesh and bitmap decoders for the eight packages. The ZIP includes per-resource manifests, decoded raw arrays and PNGs. No changes were made to `main` or the working application.
