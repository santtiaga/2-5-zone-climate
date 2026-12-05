# OEM ID8 panel scene defaults and depth-first mesh order

**Status:** all 21 mesh attachments in the three panel `scene.pbx` files have been enumerated in serialized hierarchy order. Their material shader names and serialized scalar/vector uniform defaults have been decoded from PBX field 11 attachments.

**Source build:** RAMSES 27.0.140, GitHash 30966.
**Source archive:** `Archive_id8_panel_.zip`.
**Method:** protobuf wire decode of root node → repeated child node messages → mesh attachment; material uniforms are decoded from repeated attachment field 4 records. Mesh order is the order in which mesh attachments are encountered in depth-first traversal of the ordered PBX child hierarchy. The parser is checked in as [research/tools/decode_panel_scene.py](../tools/decode_panel_scene.py); it uses only the Python standard library and emits JSON with world matrices, draw order and serialized uniform defaults.

### Input file SHA-256

| Source file | Bytes | SHA-256 |
|---|---:|---|
| id8_panel_basic/scene.pbx | 9,913 | 79599b1ef5dd6d9e12fd8fc191e0bd9ebba02c46bac66819bd3612392c2cbd52 |
| id8_panel_selectionbar/scene.pbx | 10,782 | 4cd79a456cb33882d9e162f82768e47d46fa871f17e17cf40cca49436ef0dcdd |
| id8_panel_functionbar/scene.pbx | 10,315 | f6d325113a3a2223c471abb8a8ddf4e5eb056fefd1fc5607d2ce1687156903d6 |
| id8_panel_basic/widget.pbw | 7,757 | 3057f5d948983f9e046dc1cc53a1ae1c25e7c5b2ae31d532e69447b10cd6977c |
| id8_panel_selectionbar/widget.pbw | 15,796 | 3a0d9475b65ebfe492dfb6d751b1b6dfb26ba1ce9c39b71e1fd5ba3ac7f3065f |
| id8_panel_functionbar/widget.pbw | 9,466 | 94a0316329ff98dd2e0aad550fbeb6ad90f15741ddc0ebce4d6e24e5736c0353 |


## 1. Render-order rule and exact mesh order

Ramses Composer documents mesh rendering order as Scene Graph top-to-bottom, depth-first: parents before their children, siblings in their listed order. Only MeshNodes participate in this render order. The three ordered lists below are therefore the PBX-derived mesh sequence to use when reproducing the source scene's ordinary mesh draw order.

Reference: [Ramses Composer conventions — Rendering order](https://ramses-composer.readthedocs.io/en/latest/basics/conventions/README.html#rendering-order).

### PanelBasic

1. `shadowselectionnaviShape`
2. `shadowSidesShape`
3. `shadowEarsShape`
4. `panelShape`
5. `trianglebotShape`
6. `triangletopShape`
7. `edgeRightLeftShape`

### SelectionBar

1. `shadowShape`
2. `selectionbarShape`
3. `selectionbarMenubarShape`
4. `triangleShape`
5. `triangleMenubarShape`
6. `edge_rightShape`
7. `shadow_edgeShape`

### Functionbar

1. `panelsShape`
2. `shadowearleftShape`
3. `shadowsecondlevelShape`
4. `shadowLeftShape`
5. `triangletopShape`
6. `trianglebotShape`
7. `edgesShape`

This is the scene-graph mesh order, not a complete GPU state description. It does not by itself establish depth test/write, blending equation, culling, render passes or whether the application changes visibility/material state before submission.

## 2. Serialized PBX material uniform defaults

These are the values serialized in the PBX material/mesh attachments. They are **material defaults**, not proof of the final runtime values after PBW graph links, applet inputs and V4 color registry resolution.

RGBA vectors are shown as normalized float32 values and, where all channels align to 8-bit steps, as equivalent byte RGBA.

### PanelBasic

| Mesh | Material | Uniform | Serialized default |
|---|---|---|---|
| shadowselectionnaviShape | mat_shadowselectionnavi | OffsetX / OffsetZ / opacity | 590 / 700 / 0 |
| shadowselectionnaviShape | mat_shadowselectionnavi | u_Color | (0, 0, 0, 1) = #000000FF |
| shadowSidesShape | mat_Shadow | OffsetX / OffsetZ / u_ShadowWidth / opacity | 590 / 700 / 110 / 0.7 |
| shadowSidesShape | mat_Shadow | u_right / u_left | 0 / 0 |
| shadowSidesShape | mat_Shadow | u_Color | (0, 0, 0, 1) = #000000FF |
| shadowEarsShape | mat_shadowmainmenu | u_SizeX / u_opacity / u_left / u_right | 590 / 1 / 1 / 1 |
| shadowEarsShape | mat_shadowmainmenu | u_color | (0, 0, 0, 1) = #000000FF |
| panelShape | mat_panel | u_SizeX / u_SizeZ | 590 / 700 |
| panelShape | mat_panel | u_ColorA | (0.0862745121, 0.1019607931, 0.1215686351, 1) = #161A1FFF |
| panelShape | mat_panel | u_ColorB | (0.1294117719, 0.1686274558, 0.2235294282, 1) = #212B39FF |
| panelShape | mat_panel | u_ColorC | (0.1058823615, 0.1372549087, 0.1803921610, 1) = #1B232EFF |
| panelShape | mat_panel | u_Opacity / u_ContainerActive / u_NavigationsTransparency | 1 / 1 / 0 |
| trianglebotShape | mat_panel_corner | u_SizeX / u_SizeZ / u_cutright / u_cutrightZ / u_CornerSizeZ | 323.05435 / 323.05435 / 643.10004 / 700 / 323.05435 |
| trianglebotShape | mat_panel_corner | u_Color | (0.0862745121, 0.1019607931, 0.1254902035, 1) = #161A20FF |
| trianglebotShape | mat_panel_corner | u_Color1 | (0.06274510175, 0.07450980693, 0.09019608051, 1) = #101317FF |
| trianglebotShape | mat_panel_corner | u_Opacity / u_NavigationsTransparency | 1 / 0 |
| triangletopShape | fx_panel_corner_bottom1SG | u_SizeX / u_SizeZ / u_cutright / u_cutrightZ / u_CornerSizeZ | 176.21146 / 176.21146 / 590 / 700 / 163.87666 |
| triangletopShape | fx_panel_corner_bottom1SG | u_Color | #161A20FF; u_Color1 | #101317FF |
| triangletopShape | fx_panel_corner_bottom1SG | u_Opacity / u_NavigationsTransparency | 1 / 0 |
| edgeRightLeftShape | mat_edge | u_SizeZ / u_SizeX / u_Opacity | 700 / 585 / 1 |
| edgeRightLeftShape | mat_edge | u_Color | (0.2313725650, 0.3058823645, 0.3921568990, 1) = #3B4E64FF |
| edgeRightLeftShape | mat_edge | u_Color1 | (0.1725490242, 0.1921568811, 0.2156862915, 1) = #2C3137FF |

### SelectionBar

| Mesh | Material | Uniform | Serialized default |
|---|---|---|---|
| shadowShape | WI_HwShader2SG | u_Opacity | 0.9 |
| shadowShape | WI_HwShader2SG | u_Color | #101317FF |
| selectionbarShape | mat_tile | u_SizeX / u_SizeZ / noiseSize | 286 / 960 / 0.586956501 |
| selectionbarShape | mat_tile | u_ColorA / B / C | #161A1FFF / #212B39FF / #1B232EFF |
| selectionbarShape | mat_tile | u_Opacity / u_NavigationTransparency / correctionSteps | 1 / 0 / 2.280999899 |
| selectionbarMenubarShape | fx_tileMenubarSG | u_SizeX / u_SizeZ / noiseSize | 286 / 960 / 0.586956501 |
| selectionbarMenubarShape | fx_tileMenubarSG | u_ColorA / B / C | #161A1FFF / #212B39FF / #1B232EFF |
| selectionbarMenubarShape | fx_tileMenubarSG | u_Opacity / u_NavigationTransparency / correctionSteps | 1 / 0 / 2.280999899 |
| triangleShape | mat_triangle | u_SizeX / u_SizeZ / u_cutright / u_CornerSizeZ | 406 / 406 / 286 / 366.753326 |
| triangleShape | mat_triangle | u_Color | #101317FF; u_Color2 | #161A20FF |
| triangleShape | mat_triangle | u_NavigationTransparency / u_Opacity | 0 / 0.86 |
| triangleMenubarShape | fx_triangleMenubarSG | u_SizeX / u_SizeZ / u_cutright / u_CornerSizeZ | 406 / 406 / 286 / 366.753326 |
| triangleMenubarShape | fx_triangleMenubarSG | u_Color | #101317FF; u_Color2 | #161A20FF |
| triangleMenubarShape | fx_triangleMenubarSG | u_NavigationTransparency / u_Opacity | 0 / 0.86 |
| edge_rightShape | mat_edge_right1 | u_SizeZ / u_Opacity | 960 / 1 |
| edge_rightShape | mat_edge_right1 | u_Color | (0.8117647767, 0.9058824182, 1, 1) = #CFE7FFFF |
| edge_rightShape | mat_edge_right1 | u_Color2 | #3B4E64FF; u_Color3 | #2C3137FF |
| shadow_edgeShape | mat_shadow_outer | u_SizeZ / u_Opacity | 960 / 0.7 |
| shadow_edgeShape | mat_shadow_outer | u_Color | (0, 0, 0, 1) = #000000FF |

### Functionbar

| Mesh | Material | Uniform | Serialized default |
|---|---|---|---|
| panelsShape | WI_HwShader6SG | u_sizeX1 / u_sizeX2 / u_sizeZ | 204.2553253 / 600 / 600 |
| panelsShape | WI_HwShader6SG | u_ContainerActive / u_opaSecPanel / u_opacity / u_NavigationsTransparency | 1 / 1 / 1 / 0 |
| panelsShape | WI_HwShader6SG | u_ColorA / B / C | #161A1FFF / #212B39FF / #1B232EFF |
| shadowearleftShape | mat_shadowmainmenu | u_opacity | 0 |
| shadowearleftShape | mat_shadowmainmenu | u_color | #000000FF |
| shadowsecondlevelShape | fx_ShadowLeft1SG | u_SizeZ / u_Opacity | 600 / 1 |
| shadowsecondlevelShape | fx_ShadowLeft1SG | u_Color1 | #000000FF |
| shadowLeftShape | WI_HwShader1SG | u_SizeZ / u_Opacity / u_NavigationTransparency | 600 / 1 / 0 |
| shadowLeftShape | WI_HwShader1SG | u_Color1 | #000000FF |
| triangletopShape | fx_panel_corner_bottom1SG | u_SizeX / u_SizeZ / u_cutright / u_cutrightZ / u_CornerSizeZ | 175 / 175 / 600 / 600 / 159.833344 |
| triangletopShape | fx_panel_corner_bottom1SG | u_Color | #161A20FF; u_Color1 | #101317FF |
| triangletopShape | fx_panel_corner_bottom1SG | u_Opacity / u_NavigationsTransparency | 1 / 1 |
| trianglebotShape | mat_panel_corner | u_SizeX / u_SizeZ / u_cutrightX / u_cutrightZ / u_CornerSizeZ | 320.25 / 320.25 / 656.175354 / 600 / 320.25 |
| trianglebotShape | mat_panel_corner | u_Color | #161A20FF; u_Color1 | #101317FF |
| trianglebotShape | mat_panel_corner | u_Opacity / u_NavigationTexture | 1 / 0 |
| edgesShape | WI_HwShader5SG | u_SizeZ / u_offsetX / u_Opacity / u_OpacitySecEdge | 600 / 204.2553253 / 1 / 1 |
| edgesShape | WI_HwShader5SG | u_Color | #3B4E64FF; u_Color1 | #2C3137FF |

## 3. Interpretation boundary: PBX defaults vs V4 registry outputs

The PBX defaults provide exact serialized fallback values for the scene's shader inputs. Several defaults happen to be 8-bit RGB multiples, so the byte colors above are exact conversions of the serialized float32 values, not screenshot sampling.

However, PBW graphs explicitly connect several of these same uniforms to `*_V4` tokens, faders or applet-level inputs. Once a graph link supplies a value, the PBX material default may no longer be the value rendered. Therefore:
- Use these values as exact scene-material defaults / fallback values.
- Keep the V4 token values unresolved until the actual registry PBC payloads are hydrated and decoded.
- Do not claim that a PBX default is the active color on a given screen or vehicle variant.

See [ID8 Panel V4 color-token resolution](../resources/oem-id8-panel-v4-colorregistry-resolution.md) for the exact token dependencies and missing registry LFS objects.

## 4. Remaining renderer evidence

Now confirmed:
- Exact scene-graph depth-first mesh order for all 21 panel meshes.
- Exact PBX material shader names and serialized uniform defaults for every mesh attachment.
- Scene-local transforms and derived world transforms using the RAMSES 27.0.140 convention.

Still unresolved:
- Actual V4 registry payload values and provider precedence.
- Final runtime graph values for every screen/applet state, including faders and visibility/opacity branches.
- Per-material texture sampler → bitmap TOC mapping and exact texture channel conversion.
- Depth/blend/cull state, render-pass boundaries, viewport/camera projection and screen-unit conversion.
- Pixel parity against a captured MGU22 display.

No CSS replacement geometry or guessed runtime color values are used in this report.
