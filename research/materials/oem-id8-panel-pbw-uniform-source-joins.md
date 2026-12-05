# OEM ID8 panel PBW uniform-source joins

The three panel widget PBWs are decoded in isolation below; their runtime parent selection and parameter binding context is documented in [OEM ID8 panel runtime parent bindings](oem-id8-panel-runtime-parent-bindings.md).

**Status:** exact PBW material-uniform source mapping recovered for all 21 target meshes. Every active GLSL uniform is covered by a PBW binding, a serialized PBX default or a renderer/system uniform.

**Source build:** RAMSES 27.0.140 / GitHash 30966. This report follows the static resource joins in the mesh → material → effect → sampler → bitmap report.

## Validation summary

| Delivery | Meshes joined PBX↔PBW | PBW uniform bindings | PBW graph node records | PBW parameters | Field-19 curves |
|---|---:|---:|---:|
| id8_panel_basic | 7 | 47 | 17 | 27 | 1 |
| id8_panel_selectionbar | 7 | 40 | 26 | 28 | 3 |
| id8_panel_functionbar | 7 | 43 | 24 | 22 | 1 |

**Total:** 21 meshes, 130 PBW uniform bindings, 67 serialized graph node records, 77 PBW parameter declarations and five field-19 custom curves. **Active unresolved shader uniforms: 0; unresolved graph-output references: 0.**

All 21 PBW mesh object paths match their PBX mesh-attachment paths exactly. Every PBW material binding name is present in the corresponding effect GLSL uniform declarations. All 130 PBW-bound inputs and the four PBX-only fallback inputs are referenced by the shader body; no mapped material input is a dead binding.

## Decoding method

1. Read each widget.pbw field 7 mesh object and its repeated field 4 parameter bindings. Binding field 1 identifies the shader uniform; field 2 contains its serialized source descriptor. The mesh path is matched byte-for-byte to the PBX attachment resource path.
2. Read PBX mesh attachment field 4 records to collect serialized material-default uniform names. These are fallback defaults, not active values when PBW links override them.
3. Join the PBX material effect name to the exact effect resource already resolved through effects.res.ids and the main TOC. Extract GLSL uniform and sampler declarations from the effect payload.
4. Compare shader declarations against PBW bindings, PBX defaults and renderer/system matrix/resolution uniforms. For otherwise-unmapped declarations, compare token occurrence count with declaration count. A declaration-only uniform has no shader-body reference and is recorded separately.
5. Decode each top-level PBW field 5 record as a graph-node output, raw node code/settings and recursively nested input descriptors. Inputs can be direct widget parameters, linked output references, float32 constants or nested node records. Node codes are preserved raw; operation semantics are not inferred from the numeric code alone.

The source descriptor identifiers below are the readable names contained in PBW field 2. They are exact serialized references, not evaluated expressions. The field-5 section now recovers nested node inputs and constants, while node-code semantics and runtime state-dependent values remain separate.

## id8_panel_basic

| Mesh | Effect | PBW uniform ← source descriptor identifiers | PBX-only fallback | Declaration-only uniforms |
|---|---|---|---|---|
| shadowselectionnaviShape | fx_shadowselectionnavi | u_Color ← Black_V4; opacity ← ShadowSelectionNavi, Opacity; OffsetX ← SizeX; OffsetZ ← SizeZ | — | — |
| shadowSidesShape | fx_Shadow | u_Color ← Black_V4; u_left ← ShadowLeft; u_right ← ShadowRight; opacity ← Opacity, ShadowStrength; u_ShadowWidth ← ShadowWidth; OffsetX ← SizeX; OffsetZ ← SizeZ | — | — |
| shadowEarsShape | fx_shadowmainmenu | u_color ← Black_V4; u_left ← ShadowEarLeft; u_right ← ShadowEarRight; u_SizeX ← SizeX; u_opacity ← shadowleft_u_opacity | — | — |
| panelShape | fx_panel | u_ColorA ← CONTENT_CID_SECONDARY_GREY_V4; u_ColorB ← CONTENT_CID_PRIMARY_GREY_V4; u_ColorC ← Content_Panel_P2_V4; u_ContainerActive ← ContainerActive; u_NavigationsTransparency ← NavigationTransparency; u_Opacity ← Opacity; u_SizeX ← SizeX; u_SizeZ ← SizeZ | — | — |
| trianglebotShape | fx_panel_corner_bottom | u_Color1 ← Content_Triangle_T1_V4; u_Color ← Content_Triangle_T2_V4; u_NavigationsTransparency ← NavigationTransparency; u_Opacity ← CornerLeft_OPA.output; u_cutrightZ ← SizeZ; u_cutright ← SizeX; u_SizeZ ← multDoubleLinear8.output; u_SizeX ← multDoubleLinear8.output; u_CornerSizeZ ← multDoubleLinear8.output | — | — |
| triangletopShape | fx_panel_corner_top | u_Color1 ← Content_Triangle_T1_V4; u_Color ← Content_Triangle_T2_V4; u_SizeZ ← CornerSizeZ; u_SizeX ← CornerSizeZ; u_NavigationsTransparency ← NavigationTransparency; u_Opacity ← CornerRight_OPA.output; u_cutright ← SizeX; u_cutrightZ ← SizeZ; u_CornerSizeZ ← CornerSizeZ | — | — |
| edgeRightLeftShape | fx_edge | u_Color1 ← Content_Panel_Edge_E1_V4; u_Color ← Content_Panel_Edge_E3_V4; u_Opacity ← Opacity; u_SizeX ← SizeX; u_SizeZ ← SizeZ | — | — |

### PBW field-5 graph node records (compact projection)

| Node output / token | Raw node code | Readable input references |
|---|---:|---|
| CONTENT_CID_SECONDARY_GREY_V4 | 35 | CONTENT_CID_SECONDARY_GREY |
| CONTENT_CID_PRIMARY_GREY_V4 | 35 | CONTENT_CID_PRIMARY_GREY |
| Content_Panel_P2_V4 | 35 | Content_Panel_P2 |
| Content_Triangle_T1_V4 | 35 | Content_Triangle_T1 |
| Content_Triangle_T2_V4 | 35 | Content_Triangle_T2 |
| Content_Panel_Edge_E1_V4 | 35 | Content_Panel_Edge_E1 |
| Content_Panel_Edge_E3_V4 | 35 | Content_Panel_Edge_E3 |
| Black_V4 | 35 | Black |
| VIS_CornerSize.output | 15 | CornerSizeZ |
| CornerLeft_OPA.output | 8 | Opacity, CornerLeft |
| CornerRight_OPA.output | 8 | Opacity, CornerRight |
| VIS_Opacity.output | 15 | Opacity |
| VIS_Shadow_GreaterThanSizeXZero.output | 15 | SizeX |
| VIS_SizeX.output | 15 | SizeX |
| VIS_Shadow_GreaterThanSizeZZero.output | 15 | SizeZ |
| VIS_SizeZ.output | 15 | SizeZ |
| multDoubleLinear8.output | 8 | CornerSizeZ |

## id8_panel_selectionbar

| Mesh | Effect | PBW uniform ← source descriptor identifiers | PBX-only fallback | Declaration-only uniforms |
|---|---|---|---|---|
| shadowShape | WI_HwShader2 | u_Color ← Content_Panel_Triangle_T1_V4; u_Opacity ← shadow_translateX, Opacity | — | u_SizeX, u_SizeZ |
| selectionbarShape | fx_tile | u_NavigationTransparency ← NavigationTransparency; u_ColorA ← ColorFader_Player.output; u_ColorC ← WI_ColorFader5.output; u_ColorB ← WI_ColorFader6.output; u_SizeX ← SizeX; u_SizeZ ← SizeZ; u_Opacity ← multDoubleLinear2.output, MenubarRight, MenubarLeft | correctionSteps, noiseSize | gamma |
| selectionbarMenubarShape | fx_tileMenubar | u_NavigationTransparency ← NavigationTransparency; u_ColorA ← ColorFader_Player.output; u_ColorC ← WI_ColorFader5.output; u_ColorB ← WI_ColorFader6.output; u_SizeX ← SizeX; u_SizeZ ← SizeZ; u_Opacity ← multDoubleLinear2.output | correctionSteps, noiseSize | — |
| triangleShape | fx_triangle | u_Color ← Content_Panel_Triangle_T1_V4; u_Color2 ← Content_Panel_Triangle_T2_V4; u_SizeZ ← CornerSizeZ; u_SizeX ← CornerSizeZ; u_NavigationTransparency ← NavigationTransparency; u_cutright ← SizeX; u_Opacity ← MenubarRight, MenubarLeft, multDoubleLinear2.output; u_CornerSizeZ ← multDoubleLinear5.output | — | — |
| triangleMenubarShape | fx_triangleMenubar | u_Color ← Content_Panel_Triangle_T1_V4; u_Color2 ← Content_Panel_Triangle_T2_V4; u_SizeX ← CornerSizeZ; u_SizeZ ← CornerSizeZ; u_NavigationTransparency ← NavigationTransparency; u_cutright ← SizeX; u_Opacity ← multDoubleLinear2.output; u_CornerSizeZ ← multDoubleLinear5.output | — | u_Menubar |
| edge_rightShape | fx_edge | u_Opacity ← Opacity; u_SizeZ ← SizeZ; u_Color2 ← Content_Panel_Edge_E3_V4, Content_Panel_SelectionBar_S1_V4, Player, Content_Panel_SelectionBar_S1_V4, Transparent, Content_Panel_SelectionBar_S1_V4, NavigationTransparency; u_Color3 ← Content_Panel_Edge_E1_V4, Content_Panel_SelectionBar_S3_V4, Player, Content_Panel_Edge_E1_V4, Transparent, Content_Panel_Edge_E1_V4, NavigationTransparency; u_Color ← Content_Panel_Edge_E2_V4, Content_Panel_SelectionBar_S2_V4, Player, Content_Panel_SelectionBar_S2_V4, Transparent, Content_Panel_SelectionBar_S2_V4, NavigationTransparency | — | — |
| shadow_edgeShape | fx_shadow_outer | u_Color ← Content_Global_Shadow_V4; u_Opacity ← shadow_outer_translateX; u_SizeZ ← SizeZ | — | — |

### Serialized PBW field-5 connections

| Source output / token | Raw target index | Target input names |
|---|---:|---|
| Content_Panel_P1_V4 | 35 | Content_Panel_P1 |
| Content_Panel_Edge_E2_V4 | 35 | Content_Panel_Edge_E2 |
| Content_Panel_Triangle_T1_V4 | 35 | Content_Panel_Triangle_T1 |
| Content_Panel_Edge_E1_V4 | 35 | Content_Panel_Edge_E1 |
| Content_Panel_P2_V4 | 35 | Content_Panel_P2 |
| Content_Global_Shadow_V4 | 35 | Content_Global_Shadow |
| Content_Panel_Widget_W3_V4 | 35 | Content_Panel_Widget_W3 |
| Content_Panel_Edge_E3_V4 | 35 | Content_Panel_Edge_E3 |
| Content_Panel_SelectionBar_S2_V4 | 35 | Content_Panel_SelectionBar_S2 |
| Content_Panel_SelectionBar_S3_V4 | 35 | Content_Panel_SelectionBar_S3 |
| Content_Panel_SelectionBar_S1_V4 | 35 | Content_Panel_SelectionBar_S1 |
| Content_Panel_Triangle_T2_V4 | 35 | Content_Panel_Triangle_T2 |
| Content_Panel_P3_V4 | 35 | Content_Panel_P3 |
| WI_NumberCompare29.output | 12 | MenubarRight |
| addDoubleLinear8.output | 6 | WI_NumberCompare29.output, MenubarLeft |
| NC_opa.output | 15 | Opacity |
| ColorFader_Player.output | 32 | Player |
| WI_ColorFader5.output | 32 | List |
| WI_ColorFader6.output | 32 | List |
| Translate_Menubar_Panel_Edge.output | 6 | MenubarLeft, SizeX |
| reverse2.outputX | 7 | SizeX |
| bool_Sizing.output | 4 | SizeZ, SizeX |
| WI_booleanOp10.output | 4 | Opacity, MenubarRight, bool_Sizing.output, CornerSizeZ |
| reverse1.outputX | 7 | SizeZ |
| multDoubleLinear2.output | 8 | selectionbar_translateX, Opacity |
| multDoubleLinear5.output | 8 | CornerSizeZ |

## id8_panel_functionbar

| Mesh | Effect | PBW uniform ← source descriptor identifiers | PBX-only fallback | Declaration-only uniforms |
|---|---|---|---|---|
| panelsShape | fx_panels | u_ColorA ← Content_Panel_P1_V4; u_ColorC ← Content_Panel_P2_V4; u_ColorB ← Content_Panel_P3_V4; u_ContainerActive ← ContainerActive; u_NavigationsTransparency ← NavigationTransparency; u_sizeX1 ← OffsetX; u_opacity ← Opacity; u_opaSecPanel ← SecondLevel; u_sizeX2 ← SizeX; u_sizeZ ← SizeZ | — | — |
| shadowearleftShape | fx_shadowmainmenu | u_color ← Content_Global_Shadow_V4; u_opacity ← shadowleft_u_opacity | — | — |
| shadowsecondlevelShape | fx_ShadowLeftSeconLevel | u_Color1 ← Content_Global_Shadow_V4; u_Opacity ← Opacity, SecondLevel, ShadowLeft_TransparencyControl_SecondLevel.outColorR; u_SizeZ ← SizeZ | — | — |
| shadowLeftShape | fx_ShadowLeftFirstLevel | u_Color1 ← Content_Global_Shadow_V4; u_NavigationTransparency ← NavigationTransparency; u_Opacity ← Opacity, ShadowLeft_TransparencyControl_Firstlevel.outColorR; u_SizeZ ← SizeZ | — | — |
| triangletopShape | fx_panel_corner_top | u_Color1 ← Content_Panel_Triangle_T1_V4; u_Color ← Content_Panel_Triangle_T2_V4; u_SizeX ← CornerSizeZ; u_SizeZ ← CornerSizeZ; u_NavigationsTransparency ← reverse4.outputX; u_Opacity ← Opacity, reverse4.outputX; u_cutright ← SizeX; u_cutrightZ ← SizeZ; u_CornerSizeZ ← CornerSizeZ | — | — |
| trianglebotShape | fx_panel_corner_bottom | u_Color1 ← Content_Panel_Triangle_T1_V4; u_Color ← Content_Panel_Triangle_T2_V4; u_NavigationTexture ← WI_NumberCompare11.output; u_Opacity ← CornerLeft_OPA.output; u_cutrightZ ← SizeZ; u_cutrightX ← SizeX; u_SizeZ ← multDoubleLinear8.output; u_SizeX ← multDoubleLinear8.output; u_CornerSizeZ ← multDoubleLinear8.output | — | u_NavigationOpacity, u_NavigationsTransparency, u_NavigationsTransparency2, u_cutright |
| edgesShape | WI_HwShader5 | u_Color1 ← Content_Panel_Edge_E1_V4; u_Color ← Content_Panel_Edge_E3_V4; u_offsetX ← OffsetX; u_Opacity ← Opacity; u_OpacitySecEdge ← SecondLevel; u_SizeZ ← SizeZ | — | — |

### Serialized PBW field-5 connections

| Source output / token | Raw target index | Target input names |
|---|---:|---|
| Content_Panel_P1_V4 | 35 | Content_Panel_P1 |
| Content_Panel_P2_V4 | 35 | Content_Panel_P2 |
| Content_Panel_P3_V4 | 35 | Content_Panel_P3 |
| Content_Panel_Triangle_T1_V4 | 35 | Content_Panel_Triangle_T1 |
| Content_Panel_Triangle_T2_V4 | 35 | Content_Panel_Triangle_T2 |
| Content_Panel_Edge_E1_V4 | 35 | Content_Panel_Edge_E1 |
| Content_Panel_Edge_E3_V4 | 35 | Content_Panel_Edge_E3 |
| Content_Global_Shadow_V4 | 35 | Content_Global_Shadow |
| WI_NumberCompare24.output | 15 | CornerSizeZ |
| WI_NumberCompare11.output | 15 | NavigationTransparency |
| multDoubleLinear22.output | 8 | NavigationTransparency, WI_NumberCompare11.output |
| reverse4.outputX | 7 | NavigationTransparency |
| WI_NumberCompare4.output | 15 | OffsetX |
| multDoubleLinear17.output | 8 | OffsetX |
| CornerLeft_OPA.output | 8 | Opacity |
| VIS_Opacity.output | 15 | Opacity |
| multDoubleLinear26.output | 8 | WI_NumberCompare4.output, SecondLevel |
| multDoubleLinear29.output | 8 | multDoubleLinear17.output, SecondLevel |
| ShadowLeft_TransparencyControl_Firstlevel.outColorR | 18 | multDoubleLinear26.output, ShadowLeft |
| ShadowLeft_TransparencyControl_SecondLevel.outColorR | 18 | multDoubleLinear26.output, ShadowLeft |
| VIS_Shadow_GreaterThanSizeXZero.output | 15 | SizeX |
| WI_NumberCompare1.output | 15 | SizeZ |
| WI_booleanOp22.output | 4 | WI_NumberCompare1.output, VIS_Opacity.output |
| multDoubleLinear8.output | 8 | CornerSizeZ |

## PBW field-5 record semantics and nested expressions

**Correction to the compact tables above:** field 5 is not a list of output-to-target edges. Each record is a graph-node definition: field 1 names the output, and the nested field-5 payload contains a raw node code/settings plus repeated input descriptors. The compact table keeps the output name, raw node code and readable references; it is not a target-node table.

The updated decoder recursively preserves:
- direct parameter references and their raw reference flags;
- alternate nested output references;
- float32 constants, including their exact decoded values;
- nested node records and their own input descriptors.

Examples confirmed directly from the serialized records:

| Graph output | Serialized input descriptor |
|---|---|
| PanelBasic multDoubleLinear8.output | CornerSizeZ; float32 1.8333333730697632 |
| SelectionBar multDoubleLinear2.output | nested reference selectionbar_translateX; direct parameter Opacity |
| SelectionBar multDoubleLinear5.output | float32 0.903333306312561; CornerSizeZ |
| SelectionBar reverse2.outputX | float32 1.0; nested add node using SizeX and float32 −3.0 |
| SelectionBar ColorFader_Player.output | nested color inputs from Content_Panel_P1_V4 and Content_Panel_Triangle_T1_V4; Player; gamma-related constants 2.2 and 1.0 |
| SelectionBar WI_ColorFader5.output | nested color inputs including Content_Panel_P2_V4 and Content_Panel_Widget_W3_V4; Player and List; gamma-related constants 2.2 and 1.0 |
| Functionbar multDoubleLinear17.output | OffsetX; float32 −1.0 |
| Functionbar reverse4.outputX | float32 1.0; NavigationTransparency |
| Functionbar multDoubleLinear8.output | CornerSizeZ; float32 1.8300000429153442 |
| Functionbar ShadowLeft_TransparencyControl_Firstlevel.outColorR | nested input from multDoubleLinear26.output; float32 0.0; float32 1.0; ShadowLeft |

The node names identify standard families such as multDoubleLinear, reverse, addDoubleLinear and ColorFader, but the report does not assign a runtime implementation to opaque node codes or evaluate state-dependent outputs. In particular, V4 token values and Player/List state still need their provider/runtime sources.

## Cross-check results

- PBX attachments contain 134 serialized uniform defaults across the 21 mesh instances.
- PBW contains 130 material-uniform bindings. All 130 names match uniforms declared by the linked effect GLSL.
- The 130 PBW bindings override 130 of the 134 PBX defaults. The remaining four PBX-only defaults are noiseSize and correctionSteps on both SelectionBar tile meshes (selectionbarShape and selectionbarMenubarShape). Their exact serialized values are recorded in the PBX material-default report: noiseSize = 0.586956501, correctionSteps = 2.280999899.
- There are zero active shader uniforms left without a PBW source, PBX default or renderer/system assignment. All 134 material inputs (130 PBW-bound + 4 PBX-only fallback inputs) are referenced by their shader body.
- Every graph-like output reference in the 130 PBW material source descriptors resolves to one of the 67 field-5 graph-node records; unresolved graph-output references: 0.
- Eight distinct uniform declarations are not referenced by the shader body and have no PBW/PBX binding: SelectionBar shadowShape (u_SizeX, u_SizeZ), SelectionBar selectionbarShape (gamma), SelectionBar triangleMenubarShape (u_Menubar), Functionbar trianglebotShape (u_NavigationOpacity, u_NavigationsTransparency, u_NavigationsTransparency2, u_cutright). These are declaration-only, not missing active values.
- u_MVPMatrix and u_resolution are renderer/system inputs rather than widget PBW material parameters.

## Evidence boundary

**Proven:** for all 21 meshes, PBW uniform binding names and their serialized source descriptors are attached to the exact PBX mesh path and material effect. PBW overrides versus PBX fallback defaults are identified. The complete active GLSL uniform surface is accounted for; no active uniform input is unexplained.

**Not yet evaluated:** source descriptor identifiers such as ColorFader_Player.output, CornerLeft_OPA.output, multDoubleLinear8.output, ShadowLeft_TransparencyControl_Firstlevel.outColorR and WI_NumberCompare11.output are graph dependencies. Their numeric/color outputs still depend on graph-node semantics, applet state and V4 registry values. The field-5 node records now preserve nested input trees and constants. Their raw numeric codes remain uninterpreted until the matching node schema is recovered.

The final composition still requires render-state recovery (blend/depth/cull and render passes), texture swizzle/color-space confirmation, camera/projection/viewport mapping and comparison to an OEM capture. This is a complete static input graph join, not yet a pixel-accurate render.

## Input hashes

| Delivery | scene.pbx SHA-256 | widget.pbw SHA-256 | effects.res SHA-256 |
|---|---|---|---|
| id8_panel_basic | 79599b1ef5dd6d9e12fd8fc191e0bd9ebba02c46bac66819bd3612392c2cbd52 | 3057f5d948983f9e046dc1cc53a1ae1c25e7c5b2ae31d532e69447b10cd6977c | 76dd5a1112178d5d5be194a27521632302c9211ef0a60c5f0b323c08d54106f6 |
| id8_panel_selectionbar | 4cd79a456cb33882d9e162f82768e47d46fa871f17e17cf40cca49436ef0dcdd | 3a0d9475b65ebfe492dfb6d751b1b6dfb26ba1ce9c39b71e1fd5ba3ac7f3065f | 03cf70b1827a5839a4c0eac2ff5fe7cb60649dd66f8e7c981db1cb673546affc |
| id8_panel_functionbar | f6d325113a3a2223c471abb8a8ddf4e5eb056fefd1fc5607d2ce1687156903d6 | 94a0316329ff98dd2e0aad550fbeb6ad90f15741ddc0ebce4d6e24e5736c0353 | 2c62b8ee1aab58a018470723368fe2019b049b5dcbb4dbca5732ca2f9c32175c |

## Reproducibility

Run the decoder from the repository root against the three extracted package directories:

    python3 research/tools/decode_panel_pbw_uniforms.py id8_panel_basic id8_panel_selectionbar id8_panel_functionbar --out research/resources/oem-id8-panel-pbw-uniform-source-map.json

The decoder imports research/tools/decode_panel_material_chain.py for shared protobuf and TOC helpers. It emits all nested field-5 node input trees, constants, widget defaults and field-19 custom curves, and exits non-zero if any PBX↔PBW mesh join, effect source, graph-output reference or active uniform coverage check fails.


## PBW widget defaults and field-19 custom curves

The decoder now also reads the top-level PBW parameter declarations and the separate field-19 custom parameter records.

**77 widget parameter declarations** were recovered across the three PBWs. The numeric defaults relevant to the panel geometry and state inputs are:

| Parameter | PanelBasic | SelectionBar | Functionbar |
|---|---:|---:|---:|
| Opacity | 1.0 | 1.0 | 1.0 |
| SizeX | 600.0 | 0.0 | 612.0 |
| SizeZ | 700.0 | 0.0 | 960.0 |
| CornerSizeZ | 300.0 | 10.0 | 300.0 |
| ContainerActive | 0.0 | 1.0 | 1.0 |
| Composition | 0.0 | — | 0.0 |
| NavigationTransparency | 0.0 | 0.0 | 0.0 |
| ShadowEarLeft | 0.0 | — | 1.0 |
| ShadowLeft | 0.0 | — | 1.0 |
| ShadowEarRight | 0.0 | — | — |
| ShadowRight | 0.0 | — | — |
| ShadowSelectionNavi | 0.0 | — | — |
| CornerLeft | 1.0 | — | — |
| CornerRight | 1.0 | — | — |
| ShadowWidth | 50.0 | — | — |
| ShadowStrength | 0.699999988079071 | — | — |
| Player | — | 0.0 | — |
| List | — | 0.0 | — |
| Transparent | — | 0.0 | — |
| Shadow | — | 0.0 | — |
| MenubarLeft | — | 0 | — |
| MenubarRight | — | 0 | — |
| OffsetX | — | — | 132.0 |
| SecondLevel | — | — | 0.0 |

These are serialized PBW defaults, not a claim that the live MGU runtime always uses these values. SelectionBar SizeX/SizeZ are zero in the PBW default record, so the actual widget dimensions must come from the parent/runtime context.

Five field-19 custom parameters were recovered:

| Delivery | Custom parameter | Expression/reference | Curve type code | Keyframe field-1 pairs |
|---|---|---|---:|---|
| PanelBasic | shadowleft_u_opacity | nested node code 8; inputs Opacity, SizeZ | 3 | [0, 0], [0, 370], [1, 700] |
| SelectionBar | shadow_outer_translateX | NavigationTransparency | 3 | [0.7, 0], [0.45, 1] |
| SelectionBar | shadow_translateX | Player | 3 | [0.9, 0], [0.7, 1] |
| SelectionBar | selectionbar_translateX | Transparent | 3 | [1, 0], [0.5, 1] |
| Functionbar | shadowleft_u_opacity | nested node code 8; nested inputs Opacity, ShadowEarLeft, then SizeZ | 3 | [0, 0], [0, 370], [1, 700] |

Each field-19 curve point also contains two further float32 component pairs (fields 2 and 3); the decoder preserves all of them. The first pair is shown above as a compact index, not assigned an input/output axis or tangent interpretation. Curve interpolation/extrapolation semantics remain to be confirmed.

### Standard arithmetic nodes at PBW defaults

The following values can be evaluated from the explicitly named standard node families and serialized PBW defaults:

| Node output | Expression from PBW inputs | PBW-default result |
|---|---|---:|
| PanelBasic multDoubleLinear8.output | 300 × 1.8333333730697632 | 550.0 |
| SelectionBar multDoubleLinear5.output | 10 × 0.903333306312561 | 9.033332824707031 |
| Functionbar multDoubleLinear8.output | 300 × 1.8300000429153442 | 549.0 |
| Functionbar multDoubleLinear17.output | 132 × −1 | −132.0 |
| Functionbar reverse4.outputX | 1 − NavigationTransparency (0) | 1.0 |

These are graph-level values at the serialized PBW defaults, not screen coordinates or final rendered pixel positions. State-dependent ColorFader, NumberCompare, visibility and shadow-control outputs are not numerically evaluated here.
