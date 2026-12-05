# ID8 text-class imports, color registry and ambient color-background asset — 2026-12-02

## Scope and method

This pass inspected the nested `mgu22-global-id8.zip` corpus from `mgu22-id8-all-applet-pbas.zip`, concentrating on shared text-class import widgets, color-related common PBWs, the system color registry, and the color-background widget asset delivery.

Method: protobuf-wire printable-string reconnaissance over PBW/PBC/PBX/RES payloads. This establishes names, wiring references, resource IDs, and component contracts. It does not by itself decode the full protobuf schema, resolve runtime parameter values, or establish final rendered colors.

## Text classes: import indirection and runtime parameters

### `ImportTextClass.pbw`

The common import exposes a broad text contract through `ListEntryInterface` and `ImportTextClass_Bindings`:

- Text content and variant: `eParam_Text`, `eParam_TextVariant`
- Font: `eParam_FontSize`, `eParam_FontStyle`
- Line metrics: `eParam_LineHeight`, `eParam_BaseLineOffset`
- Layout/format: `eParam_MaxLines`, `eParam_MinLines`, `eParam_TextAlignment`, `eParam_Format`, `eParam_TrimSpace`
- Clipping/scroll behavior: `eParam_CuttingStyle`, `eParam_ScrollAreaDirection`, `eParam_ScrollAreaFadeParameters`, `eParam_ScrollAreaInverseWorldTransformation`
- Other controls: `eParam_Opacity`, `eParam_SkipFrontOffset`, `eParam_KeepBackAdvance`, `eParam_CuttingSpeedlockEnabled`, `eParam_CursorLineProvider`

This supports treating text as a parameterized rendering component rather than styling arbitrary strings with CSS alone.

### `ImportCustomTextclass.pbw`

Custom text-class variants include:
- `ImportTextClass_List_InfoR`
- `ImportTextClass_Color_List_InfoR`
- `ImportTextClass_ColorAsExternal_Dtb_Icon`
- `ImportTextClass_Color_Dtb_Icon`

The file wires explicit text/color classes and standard-small metrics:
- `TextClass_Color_List_Info`
- `TextClassColor_Dtb_Icon`
- `Global_FontSize_StandardSmall`
- `Global_LineHeight_StandardSmall`
- `Global_BaseLineOffset_StandardSmall`
- `Global_LineCursorOffset_StandardSmall`

Important limitation: these are references to shared classes/parameters, not their resolved numeric font sizes, font family, RGB values, or baseline metrics. The inspected global archive contains no obvious standalone font directory or fully resolved font registry.

### `LT_TextClasses.pbw`

This compact wrapper declares text widget variants `eWidgetType_Text_WithIsCuttedTrigger` and `eWidgetType_ColorText_WithIsCuttedTrigger`, backed by text/color-text child types and an `IsCuttedChangeTrigger`. This is consistent with clipping-aware text rendering and confirms that clipping state can be surfaced as a trigger.

## System color registry

`ivi/common/id8/widget/system_colorregistry.pbc` contains the following named entries:

- `COLOR_BLACK`
- `COLOR_BLACK_TRANSLUCENT`
- `COLOR_BLUE`
- `COLOR_GREEN`
- `COLOR_RED`
- `COLOR_WHITE`
- `COLOR_YELLOW`
- `COLOR_GRAY25`
- `COLOR_GRAY50`
- `COLOR_GRAY75`

These names are directly observed in the PBC string table. Their actual numeric color values were not decoded in this pass; do not assume conventional RGB values from the names.

## Ambient-light palette binding map: exact key families

The two ambient-light PBWs have different channel models and different content namespaces.

### Selectable ColorCard: 3 channels

`LT_Button_Labeled_ColorCard.pbw` binds each of `Color1`, `Color2`, and `Color3` independently to:

- Standard sets `ColorSet01`–`ColorSet15` → `Content_AmbientLight_Set1..15_C1/C2/C3`
- `ColorSet16` → `Content_AmbientLight_SetMSport_C1/C2/C3`
- `ColorSetMTrack` → `Content_AmbientLight_SetMTrack_C1/C2/C3`
- `ColorSetRueko01`–`ColorSetRueko11` → `Content_AmbientLight_RUEKO_Set1..11_C1/C2/C3`
- `ColorSetMyMode` → `Content_AmbientLight_ColorTag_SetMyMode_C1/C2/C3`

The card separately exposes `Checked` and `Opacity`. Its asset path remains `deliveries/ColorCard/id8_ColorCard`; that exact delivery was not found in either checked archive.

### Ambient preview: 4 channels

`LT_PreviewTable_AmbientLight.pbw` independently binds `Color1`–`Color4` to:

- Standard sets `ColorSet01`–`ColorSet15` → `Content_AmbientLight_Preview_Set1..15_C1/C2/C3/C4`
- `ColorSetRueko01`–`ColorSetRueko11` → `Content_AmbientLight_RUEKO_Preview_Set1..11_C1/C2/C3/C4`
- MyMode → `Content_AmbientLight_Preview_SetMyMode_C1/C2/C3/C4`

Additional preview parameters include background/accent brightness minimums, `ReducedWhileDriving`, opacity/final opacity, `Scale`, and independent `TextflatVisible` / `TextVisible` flags.

The 3-channel card and 4-channel preview are therefore structurally distinct. The exact visual meaning of preview channel 4 and resolved color values still need provider/runtime or schema-aware confirmation.

## Newly identified ColorBackground delivery (not the missing ColorCard/preview)

The common `ColorBackground.pbw` points to an asset widget at:

`id8/widgetasset/deliveries/colorbackground/id8_colorbackground`

Unlike the ColorCard and AmbientColorPreview paths, this delivery is present in the global archive and contains:
- `widget.pbw`
- `scene.pbx`
- `meshes.res` and `meshes.res.attributes`
- `effects.res` and `effects.res.ids`
- `bitmaps.res` and `bitmaps.res.ids`

The asset widget exposes uniforms/parameters:
- `u_Color1`, `u_Color2`, `u_Color3`
- `u_Opacity`
- `u_SizeX`, `u_SizeZ`
- `u_ScrollAreaDirection`, `u_ScrollAreaFadeParameters`, `u_ScrollAreaInverseWorldTransformation`

Its scene names a mesh/material pair `colorpickerShape` / `mat_colorcard`, wired to effect `fx_colorcard`. The effect references shader sources `shaders/fx_colorcard.vert` and `shaders/fx_colorcard.frag`, and bitmap `tex_colorcard_RUEKO_bitmap`.

Exact resource joins from the delivery's ID files:
- Effect `fx_colorcard`: `0x3912C434F2733F03FCDD76568B2E9F90`
- Bitmap `tex_colorcard_RUEKO_bitmap`: `0x285775ea3f30535503278816a3479cb1`

The scene also contains blend-boundary uniforms such as `u_blendAAStart`, `u_blendABEnd`, `u_blendBCStart`, `u_blendBCEnd`, `u_blendCDStart`, and `u_blendCDEnd`. Their numerical runtime values are not resolved here.

This establishes that a reusable three-color gradient/color-picker background shader asset exists in the checked corpus. It does **not** establish that it is the missing `ColorCard` or `AmbientColorPreview` delivery; those remain separate unresolved asset paths.

## Other reusable color-selection components

`ColorSelection.pbw` exposes a wheel plus horizontal/vertical color sliders:
- `ColorWheel`
- `ColorSlider_Brightness`
- `ColorSlider_Saturation`
- Horizontal slider operation `Value`
- Vertical slider operation `Saturation`
- `MinValue`, `MaxValue`, `Value`, `ColorValue`
- Focus IDs and controller-input/edit-mode triggers

`ColorConfigurationPreview.pbw` is a separate 2×3 color preview grid. Its six swatches are named `Color1_1`–`Color2_3`, with labels `Base`, `Spec`, `Refl`, `Base2`, `Spec2`, and `Refl2`; rows have independent active flags. This is a useful clue for the general ID8 preview vocabulary, but it is not the ambient-light preview.

## Reconstruction guidance

1. Preserve text-class indirection and pass text/font/line metrics as component parameters; do not collapse everything into one CSS label style.
2. Keep clipping/fade behavior in the text component contract.
3. Treat the system color registry names as semantic tokens until actual values are decoded.
4. Implement ambient ColorCard as a 3-channel selectable palette and AmbientPreview as a 4-channel render surface.
5. The ColorBackground shader can be reconstructed independently as a three-color gradient surface with opacity, size, and scroll-fade uniforms.
6. Do not substitute the ColorBackground asset for the missing ColorCard or AmbientColorPreview deliveries.
7. Keep unresolved dimensions, RGB values, font metrics, and blend thresholds explicitly marked as unknown.

## Evidence confidence

- **Directly observed:** PBW/PBC/PBX/RES paths, widget/type names, text/font parameter names, semantic color tokens, palette key-to-content-name mappings, shader/material/uniform names, and the two resource IDs.
- **Strong structural interpretation:** text class import indirection; 3-channel ColorCard vs 4-channel AmbientPreview; ColorBackground as a reusable gradient/colorpicker surface.
- **Not yet established:** resolved font family/size/line metrics, numeric system colors, palette RGB values, ColorBackground blend thresholds, and missing ColorCard/AmbientPreview delivery payloads.
