# MGU22 application visual system: source-corpus reconciliation — 2026-12-03

## Purpose and source of truth

This checkpoint reconciles the 2026-12-02 filesystem-wide ID8 research with the focused 2026-12-03 surface extraction. Target: reusable visual architecture of running MGU22 applications. Start Menu and launcher tiles are excluded.

Primary roots:
- HMI shared widgets: `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/`
- HMI widget assets: `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widgetasset/`
- AssetDB icons: `MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8/assetDB/icons/`
- DIDUI widgets/registries: `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/didui/bmw/id8/widget/`
- Prior corpus reports: `MGU22_filesystem/research/`

The filesystem is partly represented by Git LFS pointers. A path/pointer proves source presence and metadata, not that payload bytes were hydrated and inspected.

## 1. Three different background/material systems — do not conflate them

### StageBackground: global application-stage illumination

Common HMI sources: `StageBackground.pbw`, `ImportStageBackground.pbw`, and the separately extracted `id8_Background_Stage` shader/mesh delivery.

Confirmed shader composition:
1. base gradient `u_ColorB` → `u_ColorA`;
2. background glow from `tex0` alpha, tinted by `u_ColorGlow`;
3. Home spot from `tex1` green/blue channels and alpha;
4. Player/List spot from `tex2` green channel and alpha;
5. Home versus Player/List composition via `u_home`;
6. dim overlay via `u_dim`;
7. opacity/fade.

The common PBW exposes AssetId, widget dimensions, StageSpotBrightness, StageVisible and StageType. The inspected real applet PBA string inventories do not expose concrete runtime uniforms. A common proxy/controller path named `stageBackgroundControl` exists and remains a priority runtime join.

**Browser status:** current CSS/radial lighting is provisional. The original StageBackground alpha mask is used only as a limited glow approximation; full OEM shader parity is not implemented.

### PanelBackground: app surfaces and chrome

Common HMI `PanelBackground.pbw` routes panel types to distinct deliveries:
- default/specialcharacters → `id8_panel_basic`
- popup → `id8_panel_popup`
- overlay → `id8_panel_widget_overlay_element`
- toolbelt and toolbelt_8_2 → separate deliveries
- statusbar → `id8_panel_statusbar`
- functionbar → `id8_panel_functionbar`
- selectionbar → `id8_panel_selectionbar`
- banner, welcome/goodbye and tiles → their own deliveries.

PanelBasic is an RGB mask material, not a finished visible bitmap: channels weight base/mid/highlight layers; separate noise perturbs the material; alpha/opacity/navigation transparency are shader-controlled. Geometry has independent body, corner, edge and shadow meshes. Corner visibility/minimum sizes depend on widget width/height and panel-type parameters.

SelectionBar, StatusBar, Toolbelt, Toolbelt 8.2, Functionbar, Popup and Overlay are distinct material/mesh families. Functionbar is not Toolbelt and neither should be replaced with Start Menu tile surfaces.

**Browser status:** source masks/noise/mesh inputs are extracted and some published under `web-preview/assets/id8-panels/`; exact browser shader rendering and runtime color uniforms remain incomplete. Functionbar package is confirmed in the hydrated delivery and has its own shader/mesh.

### ColorBackground: separate color-picker surface

Common HMI `ColorBackground.pbw` points to:
`id8/widgetasset/deliveries/colorbackground/id8_colorbackground/`.

Its scene contains `colorpickerShape` / `mat_colorcard`, effect `fx_colorcard`, bitmap `tex_colorcard_RUEKO_bitmap`. It is a scalable four-vertex quad with two UV sets: one samples the bitmap mask, the other drives a three-color segmented gradient. The shader blends Color1→Color2, then Color2→Color3 with nonlinear bias 0.30, then holds Color3. Bitmap red modulates alpha; opacity and scroll-area fade also affect final alpha. Geometry scales in X/Z.

Effect ID: `0x3912C434F2733F03FCDD76568B2E9F90`.
Bitmap ID: `0x285775ea3f30535503278816a3479cb1`.

**Critical correction:** ColorBackground is not the global StageBackground and not PanelBasic. It is a distinct color-picker/background asset. Its runtime palette and blend thresholds are unresolved. Do not use it as the Native Shell global background.

## 2. Real running-app composition

Cross-applet PBA evidence from Seat Settings and Equalizer confirms:
1. shared Titlebar area/proxy with `LT_Titlebar_Regular`;
2. applet content (table/list/graphic/controls);
3. optional SelectionBar with independent background and back-area components;
4. optional Controlbar/Functionbar with its own PanelBackground and first-/second-level lists.

PBW logic confirms titlebar redirection/focus through TitlebarSharedProxy; SelectionBar background/back-area proxies, cursor and static/dynamic render entrypoints; count-dependent button layout (including five-item branch); overrideable SelectionBar background; and Controlbar first/second-level lists plus small/large, checkbox, radiobutton and switch variants.

## 3. Icon system and state evidence

AssetDB icon classes are distinct: `class_default`, `class_menu_large`, `class_ID8_2_large`, `class_hud`, `class_status` and speller classes. `LT_IconClasses.pbw` declares Standard, Slider, Status, Checkbox, OnOffSwitch, Radiobutton, Inline, Large, App_Matrix, Nav_AdditionalInfo, Nav_ChargingType, ID8_2_Large and Dynamic classes.

### Compact/default Fan assets

Under `.../assetDB/icons/class_default/`:
- `icon_Fan`: 84×84 outline; common Icon PBW uses `eWidgetType_Icon` / `Icon_Default`.
- `icon_Fan_filled`: 84×84 filled; separate Image widget / `eParam_ImageId` contract.
- `icon_Fan_Small`: 84×84 canvas with smaller outline glyph.

The standard SelectionBar button's Icon child uses `LT_IconClass_Standard`. Its binary PBW does not expose a selected-icon/image-variant input. Parent SelectionBar owns cursor/focus/active-path state. Therefore outline/filled Fan pairing is a visual hypothesis, **not a confirmed OEM selected-state transition**. Selection may instead use tint/opacity/focus/cursor overlay or a runtime resource change not yet traced.

### Menu-large assets

`class_menu_large` contains 92 packages including Fan, Navigation, Settings, DriveSettings, LeftSeat, RearSeatView, RadioPresets, ShortMessages and MyModes. Decoded representatives use 114×114 colorful tile artwork and Image/`eParam_ImageId` contracts. Keep this family separate from compact standard sidebar icons.

### PBA FIDs

The corrected concatenated-record parser covers 411 PBAs, 1,832 records, 3,423 component instances and 7,655 child-widget instances without parser errors.

- FID `0x50000137`: 15 authored references in eight PBAs. Semantic anchors include climate `IconVentilation`, climate slider `IconRight`, and first climate SelectionBar `Icon`; also reused in seat, charging, My Modes and IPA contexts. It is a reused ventilation/fan-related input, not a climate-only ID.
- FID `0x5000002A`: 20 references in 14 PBAs across parking, device list, climate, My Modes, FESRUEKO and others; semantic icon unresolved.
- FID `0x50000911`: one authored climate SelectionBar icon reference.

PBA FIDs are not numerically equal to package-local 128-bit `wbitmaps.res.ids`. No global FID→AssetDB join is proven. Do not map `0x50000137` directly to `icon_Fan` or `icon_Fan_filled`.

### Other exact icon joins

Lighting default-class package IDs already confirmed:
- AmbientLight: `0xba82283c01950481c02c244aa5d3217f`
- InteriorLighting: `0xaf4246431faa9417502f3a6730f0b520`
- FlexLight: `0xb9d541d162a455b5affe4738af3f9e72`
- FlexLight_Small: `0xc8d4980ebddc320b8febbfebced348ca`
- FlexLight_Medium: `0xa7ed0990414cd98a1045bd55ca7ac96e`

These are exact package-local RES/IDS IDs, not PBA FIDs, and do not alone prove climate SelectionBar usage.

## 4. Other reusable controls and visual elements already decoded

The 2026-12-02 filesystem corpus already covers DirectTouchButton (composite icon/checkbox/switch, focus/pressed/enabled/opacity/segments), Checkbox (separate frame/checkmark), Radiobutton (separate layers), OnOffSwitch (two layouts and swipe-left/right signals), TouchFeedback (dedicated textures and pressed/visible states), Textflat/Text classes (clipping/fade), ColorSelection (wheel/brightness/saturation sliders), BasicList, BasicPopup, BasicToolbelt, ShadowArea and TouchAreaSeparators.

Prefer these OEM component models over generic CSS controls. Pixel-accurate implementation still requires per-delivery shader/scene and state joins.

## 5. Color and typography provenance

Keep namespaces separate:
- HMI `system_colorregistry.pbc`: generic system palette.
- DIDUI `colorregistry.ptc` plus Adaptive/Sport/Efficiency/etc.: separate DIDUI widget/theme registry.
- PTC registries are not proven providers for HMI SelectionBar external text/icon color.
- Functionbar/PanelBackground V4 shader keys need the correct registry variant and runtime binding.
- Climate tokens must not be generalized into global application surface colors.

TextClass imports parameterize font size/style, line height, baseline offset, max/min lines, alignment, cutting, opacity and scroll fade. BMW Type Next font metadata was inventoried, but the browser preview does not load proprietary font binaries.

## 6. Next investigations

1. Trace `ImportStageBackground`, `stageBackgroundControl`, provider/controller, StageType, asset IDs and exact runtime color inputs.
2. Join PanelBasic/Functionbar/SelectionBar shader uniforms to the correct HMI or DIDUI registry and real applet instance values.
3. Resolve PBA icon FIDs through a global resource registry/provider or compiled runtime package.
4. Inspect `LT_IconClass_Standard`, `Icon.pbw`, class providers, active-path/focus/cursor and external-color imports to determine SelectionBar selected appearance.
5. Expand the icon catalog across default/status/ID8_2_large classes with source path, RES/IDS ID, dimensions, format, preview, semantic role, applet consumer and evidence level.
6. Continue PBX/effect/mesh reconstruction for DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch and TouchFeedback.
7. Resolve TextClass numeric metrics and font family/weight/line-height/baseline in real applet contexts.

## Evidence discipline

Use four labels: **Confirmed** (exact payload/structured join), **Partially joined** (family/path/contract known, consumer or runtime value missing), **Hypothesis** (interpretation not bound), **Provisional implementation** (browser approximation).

A successful LFS pointer/path check is not payload inspection. A package-local 128-bit bitmap ID is not a PBA FID. A named token is not a resolved runtime color. A filled icon is not automatically a selected-state icon.

## Prior reports to continue, not repeat

- `id8-colorbackground-shader-and-token-audit-2026-12-02.md`
- `id8-text-color-classes-and-colorbackground-asset-2026-12-02.md`
- `id8-shared-control-primitives-and-assets-2026-12-02.md`
- `id8-fan-icon-resource-join-2026-12-02.md`
- `id8-fan-sidebar-asset-classification-2026-12-02.md`
- `id8-menu-large-icon-family-2026-12-02.md`
- `id8-lighting-icon-resource-joins-2026-12-02.md`
- `id8-selectionbar-pba-composition-and-state-boundary-2026-12-02.md`
- `id8-selectionbar-binary-pbw-audit-2026-12-02.md`
- `id8-pba-concatenated-record-parser-and-full-fid-consumer-trace-2026-12-02.md`
- `id8-stage-panel-shader-mesh-decode-2026-12-03.md`
- `id8-panelbackground-type-asset-joins-2026-12-03.md`
- `id8-shared-app-chrome-widget-contracts-2026-12-03.md`
- `id8-shared-widget-pbw-logic-joins-2026-12-03.md`
- `id8-functionbar-shader-pbw-color-joins-2026-12-03.md`
- `id8-application-pba-cross-check-2026-12-03.md`
