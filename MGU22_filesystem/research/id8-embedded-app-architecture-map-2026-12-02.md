# MGU22 / ID8 — embedded-app architecture map, pass 01 (2026-12-02)

## Scope

Target: reusable HMI architecture inside embedded applications, using these applets as representative specimens:

- rear/zone climate: `car_climate`
- seat and comfort settings: `car_seat`
- vehicle settings: `car_settings`
- My Modes / driving modes: `car_mymodes2`
- interior and exterior lighting: `car_interiorlight`, `car_exteriorlight`
- vehicle status / vehicle settings: `car_vehicle`, `car_livecar`

Start Menu tiles and launcher composition are out of scope. Shared components are in scope even when their first discovered consumer is another applet; record their original provenance and do not assume they are universally used until consumers are joined.

## Source-tree verification

The Git tree for the uploaded `ivi_fs` filesystem was enumerated recursively from the research branch:

- Tree entries: **12,682**
- Applet-related paths: **748**
- HMI applet descriptors are under `rootfs/usr/lib/hmi/applet/`.
- Shared ID8 widget definitions are under `rootfs/usr/share/hmi/data/ro/common/id8/widget/`.
- Applet-specific PBA resources are under `rootfs/usr/share/hmi/data/ro/applet/<applet>/`.

Important limitation: the Git tree contains Git LFS pointers for many binary PBW/PBA/font/resource files. The pointer metadata confirms source path, payload SHA-256 and payload size, but does not expose the binary payload to the GitHub text fetch endpoint. Do not treat the 127–130 byte pointer-file size as the actual OEM resource size. Binary payload retrieval/decode is a separate step.

## Applet specimen map

The following applet descriptors are present in the filesystem tree:

| Applet | Descriptor | PBA family evidence / candidate focus |
|---|---|---|
| Climate | `rootfs/usr/lib/hmi/applet/car_climate.xml` | `car_climate/`: main player, settings, driver/passenger preferences, bar, fan-speed overlay, recirculation and disabled-action overlays |
| Seats | `rootfs/usr/lib/hmi/applet/car_seat.xml` | `car_seat/`: seat main/list, driver/co-driver, massage, memory-position and comfort-adjustment screens |
| Vehicle settings | `rootfs/usr/lib/hmi/applet/car_settings.xml` | `car_settings/`: main, time/date, units, language, passenger airbag, rear-seat reminder, reset and confirmation popups |
| My Modes | `rootfs/usr/lib/hmi/applet/car_mymodes2.xml` | `car_mymodes2/`: My Modes player, settings, art-mode detail/artwork, cinema, efficient, expressive, relax, silent and sport assets/states |
| Interior lighting | `rootfs/usr/lib/hmi/applet/car_interiorlight.xml` | `car_interiorlight/`: interior light and spotlight screens |
| Exterior lighting | `rootfs/usr/lib/hmi/applet/car_exteriorlight.xml` | `car_exteriorlight/`: exterior-light screen |
| Vehicle | `rootfs/usr/lib/hmi/applet/car_vehicle.xml` | `car_vehicle/`: vehicle screen; cross-check with live-car vehicle-status PBA |
| Live vehicle | `rootfs/usr/lib/hmi/applet/car_livecar.xml` | vehicle status and preview/widget assets |

These are confirmed filesystem paths and names, not yet a complete screen-flow reconstruction. PBA internals and applet XML must be decoded to establish exact state transitions, data bindings and component composition.

## Shared navigation / chrome candidates

All paths below are under `rootfs/usr/share/hmi/data/ro/common/id8/widget/`.

| Family | Confirmed reusable definitions | Current interpretation / next validation |
|---|---|---|
| Titlebar | `LT_Titlebar.pbw`, `LT_Titlebar_Assistant.pbw`, `LT_Titlebar_PinInput.pbw`, `LT_Titlebar_Provider.pbw`, `LT_Titlebar_Speller.pbw`, `LT_Titlebar_WithProviderLogo.pbw`; `ImportTitlebarSlot.pbw`, `ImportTitlebarOverwrite.pbw`; `TitlebarSharedProxy.pbw` | Titlebar is a family with specialized variants and a shared proxy/slot model. Determine slot contract, title/subtitle/graphic arrangements, and which embedded applets consume each variant. |
| Statusbar | `LT_State_Statusbar.pbw`, `LT_TouchLabel_Statusbar_Info.pbw`, `LT_TouchLabel_Statusbar_Time.pbw`, `StatusbarAreaSharedProxy.pbw` | Statusbar has state and touch-label subcomponents plus an area proxy. Need confirm app-level ownership vs global chrome. |
| Selectionbar | `LT_State_SelectionBar.pbw`, `LT_State_Popup_Selectionbar.pbw`, `LT_Button_SelectionBar.pbw`, `LT_List_SelectionBar.pbw`, `ImportAnimationClass_Tablet_SelectionBar.pbw`, `SelectionbarBackAreaSharedProxy.pbw`, `SelectionbarBackgroundSharedProxy.pbw` | Selectionbar includes list/button/state/background/back-area pieces and an animation-class import. Trace actual applet use, entry count, selected state and open/close motion. |
| Toolbelt | `BasicToolbelt.pbw`, `LT_State_Toolbelt.pbw`, `LT_State_Toolbelt_8_2.pbw`, `LT_List_Toolbelt.pbw`, `LT_Button_ToolbeltRecommendation.pbw`, `LT_Button_ToolbeltShortcut.pbw`, `LT_Button_ToolbeltSystem.pbw`, `LT_Button_Toolbelt_8_2_Shortcut.pbw`, `LT_Button_Toolbelt_8_2_System.pbw` | Toolbelt family is present in shared widgets, but its global/launcher relationship must be separated from embedded-app content. Do not import launcher-specific layout into app screens by assumption. |
| Other shared proxies | `ClimateBarBackgroundSharedProxy.pbw`, eventline shared proxies | Potential examples of shared background and timeline ownership. Include only where a target applet references them. |

Related applet-level PBA files exist for global chrome, including `hmicorestatusbar.pba` and `hmicoretoolbelt.pba` under `applet/hmistartmenu/`. Their location is provenance only; this study does not bring Start Menu layout into scope.

## Interaction component candidates

Shared definitions confirmed in the filesystem:

- Direct touch: `DirectTouchButton.pbw`, `TileDirectTouchButton.pbw`
- Checkbox: `Checkbox.pbw`, `LT_Button_Checkbox.pbw`, `LT_Button_Checkbox_DTB.pbw`, `LT_Button_Checkbox_MultipleRow.pbw`
- Radio: `Radiobutton.pbw`, `LT_Button_Radiobutton.pbw`, `LT_Button_Radiobutton_2Row.pbw`, `LT_Button_RadioButton_UserManagement.pbw`, `eWidgetType_WiViRadiobutton.pbw`
- Switch: `OnOffSwitch.pbw`, `LT_Button_OnOffSwitch.pbw`, `LT_Button_ClimateMenu_OnOffSwitch.pbw`
- Touch feedback: `TouchFeedback.pbw`

High-value specimens for broad app reuse:
- `LT_Button_Checkbox_DTB.pbw` — likely bridges checkbox behavior with direct-touch button composition; validate rather than infer from name.
- `LT_Button_Radiobutton_2Row.pbw` — two-row label variant candidate.
- `LT_Button_OnOffSwitch.pbw` — general switch candidate; compare with climate-specific switch.
- `TouchFeedback.pbw` — common interaction feedback primitive.
- `DirectTouchButton.pbw` — base direct-touch control candidate.

## Typography and text system candidates

Confirmed shared resources:
- `Textflat.pbw`
- `LT_TextClasses.pbw`
- `LT_Label_2Row_Icon_Textflat.pbw`
- `ImportTextClass.pbw` (display-specific variant also exists under `display_3to1/widget/`)

Font files present in HMI common font directory include:
- `BMWTA_RG_MS.otf`
- `BMWTA_LG_MS.otf`
- `BMWTA_BDCN_MS.otf`
- `BMWTA_RGCN_MS.otf`
- `BMWTNA_RG.otf`, `BMWTNA_LG.otf`, `BMWTNA_MDCN.otf`, `BMWTNA_RGCN.otf`
- `BMW_TA_RG.otf`, `BMW_TA_LG.otf`, `BMW_TA_BDCN.otf`, `BMW_TA_RGCN.otf`, `BMW_TA_RGDN.otf`
- `BMW_TA_JP_Rg.otf`, `BMW_TA_KR_Rg.otf`, `BMW_TA_TC_Rg.otf`
- `HYQiHeiBMW-55S.otf`

The same families are also present in DIDUI/GuidingUI common directories. This confirms multiple BMW typography resources exist, but does not yet identify which font/class is used by each ID8 text role. Next step: decode Textflat/TextClasses PBWs and inspect font metadata (family, weight, glyph coverage) from the actual LFS payloads.

## Animation system candidates

Shared animation-class imports found:
- `ImportAnimationClass_ScrollAreaContent.pbw`
- `ImportAnimationClass_ScrollAreaContent_ScrollEndAnimation.pbw`
- `ImportAnimationClass_Tablet_Controlbar.pbw`
- `ImportAnimationClass_Tablet_List.pbw`
- `ImportAnimationClass_Tablet_PopupOverlay.pbw`
- `ImportAnimationClass_Tablet_SelectionBar.pbw`
- `ImportCursorLongPressAnimation.pbw`
- `ImportProjectedModeFadingAnimation.pbw`
- `ImportTabletAnimationStandard.pbw`

Shared shader resources also include `ImageAnimation_vertex.glsl`, `ImageAnimation_fragment.glsl`, and `ImageAnimationBlend_fragment.glsl` in the HMI common shader directory.

This proves named animation imports and rendering shader support exist in the source tree. It does **not** establish exact durations, easing curves, keyframes, triggers or interpolation. Those values must be extracted from PBW/PBA/PBX and joined to runtime state transitions.

## Graphics, color and material resource candidates

The filesystem tree confirms:
- shared ID8 widget assets and per-widget resource directories with `wbitmaps.res`, `effects.res`, `meshes.res`, corresponding `.ids` / `.attributes`, and `scene.pbx` in multiple families;
- color registries such as `colorregistry.ptc`, `colorregistry_Adaptive.ptc`, `colorregistry_Efficiency.ptc`, `colorregistry_Joy.ptc`, `colorregistry_MPA.ptc`, `colorregistry_Relax.ptc`, `colorregistry_Silent.ptc`, and `colorregistry_Sport.ptc`;
- color configuration applet resources and widget families including `ColorBackground.pbw`, `ColorConfigurationPreview.pbw`, `ColorSelection.pbw`, `LT_Button_Labeled_ColorCard.pbw`, `LT_Matrix_ColorSelection.pbw`, `LT_Slider_ColorSelection.pbw`, `LT_Slider_Horizontal_ColorAdjustment.pbw`, and color-selector widget assets.

High-value candidates:
- `colorregistry_*.ptc` — potential source of semantic color roles and mode-specific palettes.
- `ColorConfigurationPreview.pbw` and color-selector widget assets — direct relevance to ambient-light settings and preview composition.
- `meshes.res.attributes` + `scene.pbx` + `effects.res` — likely necessary for reconstructing 3D/materialized controls rather than flattening them to bitmaps.

## Initial candidate inventory (not yet visually inspected)

| Candidate | Relevance | Confidence | Evidence |
|---|---|---|---|
| `LT_Titlebar` family + `TitlebarSharedProxy` | high-value | high | Exact common-widget paths; family variants and proxy exist |
| `LT_State_Statusbar` + statusbar touch labels/proxy | candidate | high | Exact common-widget paths; applet ownership still unresolved |
| `LT_State_SelectionBar` + button/list/background proxies | high-value | high | Exact common-widget paths and animation import |
| `BasicToolbelt` and toolbelt state/list/button families | candidate | high | Exact paths; launcher/global scope requires filtering |
| DirectTouchButton / Checkbox / Radiobutton / OnOffSwitch / TouchFeedback | high-value | high | Exact common-widget paths |
| Textflat / LT_TextClasses / BMW font families | high-value | high | Exact common-widget and font paths |
| Tablet / scroll / popup / selectionbar animation imports | high-value | high | Exact named animation PBWs and shader paths |
| colorregistry mode variants | high-value | high | Exact PTC resource paths for multiple modes |
| ColorConfigurationPreview / color-selector 3D assets | high-value | high | Exact PBW/widgetasset/RES/PBX paths |

## Next technical pass

1. Obtain actual LFS payloads for representative PBW/PBA/PBX/RES files; pointer metadata alone is insufficient for decoding.
2. Decode applet XML/PBA screen graph for the six target applet families and extract referenced common widgets.
3. Build a consumer map: `Applet PBA → PBW → shared proxy/class → resource ID → RES/IDS/PBX/attributes`.
4. Decode Textflat/TextClasses and inspect font metadata; build a typography role table.
5. Decode animation imports and state machines; record duration, delay, easing, keyframes, triggers and interruption behavior only when present in payload.
6. Extract and render OEM graphics into contact sheets, with source path/resource ID and state pairing.
7. Update the cumulative asset/component inventory and README after each pass.

## Evidence policy

- `confirmed-path`: exact path exists in the enumerated filesystem tree.
- `confirmed-payload-metadata`: LFS pointer exposes payload SHA-256 and size.
- `decoded`: binary payload has been fetched and parsed.
- `visually-verified`: rendered source asset/component has been inspected.
- `inferred`: likely semantic role based on names or references, not yet validated.

Do not upgrade a candidate to decoded or visually verified without the corresponding payload and inspection.


## Access update (pass 02, 2026-12-02)

The Library copy of `mgu22-id8-all-applet-pbas.zip` was found and materialized successfully (18,929,169 bytes). Its nested `mgu22-global-id8.zip` (20,538,228 bytes; 6,406 entries) provides actual common ID8 PBW payloads and decoded widget-delivery bitmap/mesh manifests. Therefore, the LFS pointer limitation described above does **not** block continued decoding of the shared ID8 PBW/control corpus. It still applies to the full 4.8 GB extracted `ivi_fs` tree and applet-specific PBA/font files that have no separately materialized source archive.

The first decoded component families and exact evidence are recorded in [shared control primitives and assets](id8-shared-control-primitives-and-assets-2026-12-02.md) and [navigation and proxy architecture](id8-navigation-and-proxy-architecture-2026-12-02.md).


## Applet registration IDs recovered from XML descriptors (pass 05)

A 102-entry descriptor-recovery archive was materialized and checked (ZIP integrity passed). The descriptors register applet/plugin bundles and variant clients; they do not contain the screen PBA graph. Confirmed IDs:

| Embedded app | Applet ID | Descriptor |
|---|---:|---|
| Vehicle settings | `0x00000201` | `car_settings.xml` |
| Exterior lighting | `0x00000202` | `car_exteriorlight.xml` |
| Climate | `0x00000205` | `car_climate.xml` |
| Seats | `0x00000209` | `car_seat.xml` |
| Live vehicle | `0x0000020b` | `car_livecar.xml` |
| Vehicle | `0x0000020d` | `car_vehicle.xml` |
| Interior lighting | `0x0000020f` | `car_interiorlight.xml` |
| My Modes 2 | `0x00000219` | `car_mymodes2.xml` |

Each descriptor includes plugin/service and `IApplet` registrations; several also include `IHmiAppVariantClient` and `IAppletPublish` entries. These are useful stable applet identifiers for joining runtime traces and applet-specific resources, but they are not screen IDs or resource IDs.
