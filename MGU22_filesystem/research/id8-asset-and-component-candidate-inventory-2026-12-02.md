# ID8 asset and component candidate inventory — 2026-12-02

## Purpose

During all further MGU22 / ID8 interface research, maintain a discoverable inventory of every icon, graphic, widget, visual element, and interaction pattern that could be useful for reconstructing the target application UI. Do not limit the inventory to assets already selected for the climate interface: record potentially reusable assets across applets, then classify their relevance.

## What to record

### Icons and graphics

Record all potentially useful icon/graphic assets, including:
- navigation and section icons;
- outline, filled, active, inactive, disabled, focused, pressed, selected, warning, and error variants;
- climate, seat, steering wheel, audio, vehicle, settings, connectivity, phone, media, navigation, and generic system symbols;
- small status glyphs, badges, counters, arrows, chevrons, separators, and affordances;
- preview graphics, illustrations, thumbnails, backgrounds, masks, and decorative layers;
- day/night or theme variants, left/right variants, market variants, and color variants.

For each asset, capture as many fields as are available:
- canonical asset name and any aliases;
- source archive and exact filesystem/repository path;
- source package/applet and owning directory;
- resource ID/hash and matching IDS/PBX/RES references;
- file type, dimensions, color depth, alpha/transparency, and file size;
- visual preview or contact-sheet location;
- observed state/variant and its paired variants;
- likely semantic meaning and possible UI role;
- applet/widget references that consume it;
- whether the asset is directly extracted OEM content, transformed derivative, or inferred match;
- relevance: `candidate`, `high-value`, `used`, `rejected`;
- confidence and evidence.

### UI elements and reusable components

Record potentially reusable:
- buttons, icon buttons, segmented controls, toggles, switches, sliders, rotary/round controls;
- labels, text classes, title bars, subtitles, value displays, badges, counters;
- lists, list rows, tables, preview tables, cards, drawers, tabs, selectors;
- overlays, dialogs, popups, tooltips, notifications, progress/loading elements;
- separators, dividers, backgrounds, surfaces, gradients, shadows, borders, corner treatments;
- touch feedback, focus indicators, selection states, disabled states, transitions, and animation assets.

For each component, capture:
- widget/component name and family;
- exact PBW/PBA source path and source applet;
- parent/child composition and named slots;
- referenced classes, parameters, bindings, asset IDs, and delivery paths;
- geometry/layout parameters, spacing, dimensions, alignment, and visibility rules;
- all observed visual/interaction states;
- screenshot/preview reference where available;
- whether behavior is directly encoded, inferred from references, or only hypothesized;
- relevance and confidence.

## Relevance labels

- `high-value`: strongly reusable for the native-style application shell or target app.
- `candidate`: potentially useful; semantics or usage still need validation.
- `used`: selected and incorporated into a prototype.
- `rejected`: inspected but unsuitable, with reason recorded.

Never silently discard a plausible asset. If it is not useful, mark it `rejected` and record why. If a family has many variants, inventory the family and record each variant/path rather than keeping only the preferred one.

## Evidence and provenance rules

1. Preserve exact OEM source paths and source archive names.
2. Keep extracted OEM assets separate from generated placeholders, recolors, crops, and reconstructed graphics.
3. Do not label an asset OEM based only on a suggestive filename.
4. Distinguish observed facts from semantic guesses; include a confidence field.
5. Link icon variants by visual comparison and resource references, not filename alone.
6. Where possible, join widget references to RES/IDS/PBX and delivery assets.
7. Generate contact sheets grouped by semantic family and state; retain an index mapping each thumbnail to its original path and resource ID.
8. Record assets that may help the broader ID8 application style even if they are not climate-specific.

## Suggested machine-readable schema

Use CSV or JSONL inventories with stable columns/keys:

```text
id,kind,family,name,variant,semantic_role,relevance,confidence,
source_archive,source_path,applet,widget,resource_id,resource_hash,
file_type,width,height,alpha,theme,paired_variant,preview_path,
references,notes,evidence_type
```

For components, add:
```text
pbw_path,parent_widget,child_widgets,classes,parameters,bindings,
asset_ids,layout_parameters,states,interaction,preview_path
```

## Operating rule for every subsequent research pass

Every pass must:
1. extract and register newly found candidate icons and UI elements;
2. enrich existing entries with resource joins, dimensions, variants, and applet usage;
3. create or update contact sheets when visual comparison helps;
4. mark assets/components as high-value, candidate, used, or rejected;
5. update the research summary and README index;
6. keep the production `main` branch and `work/mgu22-native-climate-shell` untouched unless explicitly requested.

This inventory is intended to be cumulative. Avoid one-off findings that remain only in chat.


## Decoded shared-control candidates (2026-12-02 pass 02)

The following candidates have moved beyond filename-only discovery. Their PBW payload strings and/or decoded RES bitmap manifests were inspected in `mgu22-id8-all-applet-pbas.zip`; see [shared control primitives and assets](id8-shared-control-primitives-and-assets-2026-12-02.md) for exact evidence and source paths.

| Candidate family | Relevance | Evidence state | Reusable findings |
|---|---|---|---|
| DirectTouchButton | high-value | decoded PBW + bitmap manifest | Composite Icon/Checkbox/OnOffSwitch, focus/pressed/enabled/opacity/segment/toggle state; 1/2/3-segment and shadow/highlight textures |
| Checkbox | high-value | decoded PBW + bitmap manifest | Separate 36×36 frame and 33×33 checkmark layers; Checked/Enabled/Opacity/ContainerActive; ExternalColor |
| Radiobutton | high-value | decoded PBW + bitmap manifest | Separate 35×35 outer/frame layers; Checked/Enabled/Opacity/ContainerActive |
| OnOffSwitch | high-value | decoded PBW + bitmap manifest | 64×64 body textures, Checked/Disabled/Focused, Layout1/Layout2, SwipeLeft/SwipeRight signals |
| TouchFeedback | high-value | decoded PBW + bitmap manifest | Pressed/Visible primitive and two 512×512 RGBA textures |
| Selectionbar panel | high-value | decoded bitmap manifest | Noise tile, mask, edge, outer shadow, tile and 325×480 main texture; mesh/material join pending |
| Textflat | candidate | decoded PBW strings | ContentPreview/Textflat/TextflatNavi variants; FadeoutLength/FadeoutOffset/Opacity and scroll fade parameters |
| LT_Titlebar regular | high-value | decoded PBW strings | LT_TextClass_Title, eParam_Text, four margin parameters, horizontal layout, ListEntryInterface/Bindings |
| Selectionbar animation import | high-value | decoded PBW strings | Position animation, menu/closed widths, fade-in/out, animation value and curve control points P1/P2; numeric defaults pending |

**Important interpretation note:** decoded bitmap previews for some control deliveries are packed/material textures rather than final UI color swatches. Preserve raw RGBA/RGB data and material metadata; do not infer final colors or replace with flat CSS shapes before resolving PBX/effects/material bindings.


## Navigation/proxy architecture candidates (2026-12-02 pass 03)

See [navigation and proxy architecture](id8-navigation-and-proxy-architecture-2026-12-02.md) for decoded PBW evidence.

| Candidate | Relevance | Evidence state | Reusable findings |
|---|---|---|---|
| TitlebarSharedProxy + ImportTitlebarSlot | high-value | decoded | Proxy redirection, shared titlebar area, focus/stack/visibility/animation state forwarding and content slot |
| LT_State_Statusbar + StatusbarAreaSharedProxy | candidate | decoded | Stateful status panel, time, status-area redirection, preferred-size scripts, shadow/render passes, projected-mode layout |
| LT_State_SelectionBar + selectionbar shared proxies | high-value | decoded | List, background panel, back area, arrow, cursor, foreground/background entrypoints, active-path and left/right shift state |
| BasicToolbelt + LT_State_Toolbelt | candidate / global chrome only | decoded | Drawer flap, drag area, pan offsets, open/close state, duration/animation parameters, Recommendations/System/Shortcuts categories; not assumed for embedded apps |


## Embedded climate screen candidates (2026-12-02 pass 04)

See [climate applet screen composition](id8-climate-applet-screen-composition-2026-12-02.md). These are direct references from applet-specific PBA payloads, not filename-only guesses.

| Candidate | Relevance | Evidence state | Reusable findings |
|---|---|---|---|
| LT_State_ListTable | high-value | referenced by second- and third-row climate PBA | Shared settings list/table shell |
| LT_CheckBox_1Row / LT_CheckBox_2Row | high-value | PBA references | One-/two-row checkbox variants |
| LT_ValueList | high-value | PBA references | Header/value/type/icon/indentation slots |
| LT_Slider_LeftJustified_Fill_Steps | high-value | PBA references | Stepped fill slider family |
| LT_Slider_Center_Fill_Segmented_Climate | candidate | PBA reference | Centered segmented climate slider |
| LT_Button_EditRoll_Value | candidate | PBA references | Editable value/roll control |
| LT_StripLine_Regular | candidate | PBA reference | Structural separator |
| LT_Table_Climate_8_2_Automatic / Manual | high-value | main-player PBA references | Separate automatic and manual climate compositions |
| LT_Button_Climate_8_2_Manual_* | high-value | main-player PBA references | Manual control-button family for seat/ventilation/demister zones |
| LT_Slider_Climate_8_2_Manual_Left/Right/Center | high-value | main-player PBA references | Three manual slider placements/variants |


## Embedded-app and spatial-light OEM components (2026-12-02 passes 06–07)

| Candidate | Relevance | Evidence state | Reusable properties / dependencies |
|---|---|---|---|
| LT_State_ListTable in vehicle settings | high-value | confirmed PBA consumer | Same list-table grammar as rear climate; 1-row/2-row buttons, checkbox, preview and titlebar |
| LT_Tile_3DTB | high-value | PBA consumers + PBW decoded | BasicTile with up to 3 independently configured DirectTouchButton subwidgets, mask/fullscreen graphic and shadow passes |
| LT_Tile_MyModes | high-value | PBA consumer + PBW decoded | Header/Subhead typography, title/active text, Masterline, icon/artwork and nested DTB |
| LT_Button_Labeled_ColorCard | high-value | PBA consumer + PBW decoded | ColorCard asset, label, selected/checked/opacity state, 3 color channels, ambient palette sets |
| LT_PreviewTable_AmbientLight | high-value | PBA consumer + PBW decoded | AmbientColorPreview asset, Color1–4, background/accent brightness, scale/opacity and ReducedWhileDriving |
| LT_PreviewTable_Flexlight | high-value | PBA consumer + PBW decoded | Flexlight preview with size/temperature/brightness/reflection |
| LT_Table_InteriorLight | high-value | PBA consumer + PBW decoded | Vehicle graphic asset, render pass and geometry tied to Global_ClimateAreaHeight |
| LT_Button_Spotlight | high-value | PBA consumer + PBW decoded | Round spatial button, state/icon/color and E2/E3 row/side/tier position mapping |
| LT_Tile_Slider | high-value | PBA consumer + PBW decoded | Vertical tile slider with optional icon actions, increase/decrease controls, value/filling/focus states |
| LT_Tile_MyModes fullscreen artwork pattern | high-value | 50 PBAs surveyed | Separate fullscreen-with-bar artwork state and mode-specific tables/artwork assets |
| LT_State_Wide_Bar_Tiles | high-value | cross-applet PBA evidence | Shared wide-bar tile shell used by My Modes, interior and exterior lighting |


## Fan icon default/filled resource pair (2026-12-02 pass 09)

See [ID8 fan icon resource discovery and variant join](id8-fan-icon-resource-join-2026-12-02.md). Exact OEM AssetDB directories have been located in the full extracted filesystem:

| Candidate family | Relevance | Evidence state | Reusable finding |
|---|---|---|---|
| `icon_Fan` | high-value | exact source path + RES/IDS/PBW LFS pointers | Default/outline fan icon candidate |
| `icon_Fan_filled` | high-value | exact source path + RES/IDS/PBW LFS pointers | Filled-state counterpart candidate |
| `icon_Fan_Small` | candidate | exact source path + RES/IDS/PBW LFS pointers | Separate small-size family; dimensions/consumer still pending |

Source root: `MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8/assetDB/icons/class_default/`.

The source files and LFS SHA-256 values are recorded in the dedicated report. The regular and filled names establish a plausible pair, but do not yet prove selected-state semantics. Bitmap decoding, visual comparison, class binding and applet consumer lookup remain pending.


### Fan icon decode update — pass 09

The selective LFS extraction and RAMSES 27 decoder now confirm the following original bitmaps:

| Resource | Semantic ID | Canvas / format | Visual classification |
|---|---|---|---|
| `icon_Fan_V01.png` | `0xf08c872a9b341c7db2d134e3881aa81c` | 84×84, format 2, 2 Bpp | Outline fan |
| `icon_Fan_filled_V01.png` | `0xc45ceebfd0bafbec826366307f2886bf` | 84×84, format 5, RGBA8 | Filled fan |
| `icon_Fan_Small_V01.png` | `0x740c04ced5e50a226df6bbc50c3fd464` | 84×84, format 5, RGBA8 | Smaller outline glyph |

Format 2 is retained as raw two-channel data; LA is used only for the preview reconstruction pending formal enum confirmation. PBW strings show the outline uses `eWidgetType_Icon` / `Icon_Default`, while filled and small use `eWidgetType_Image` / `eParam_ImageId`. See the dedicated report for source hashes and evidence boundaries.


### Common icon framework and fan consumer scan — pass 09 follow-up

The same selective LFS audit decoded the shared `Icon.pbw`, `LT_IconClasses.pbw` and `widgetasset/icon/icon.pbw` definitions. The class family includes Standard, Slider, Status, Checkbox, OnOffSwitch, Radiobutton, Inline, Large, App_Matrix, Nav_AdditionalInfo, Nav_ChargingType, ID8_2_Large and Dynamic. This is a high-value shared UI contract for matching OEM icon dimensions and widget behavior.

A semantic-string scan across recovered applet PBAs found no direct `icon_Fan*` references. This remains a negative string-level result only; indirect ID/class/resource joins are still required. See the [fan icon report](id8-fan-icon-resource-join-2026-12-02.md) for the common-widget observations and audit artifact.


### Separate menu-large icon class discovered — pass 10

The original `assetDB/icons/` root contains separate presentation-class directories, including `class_default`, `class_menu_large`, `class_ID8_2_large`, `class_hud`, `class_status` and speller classes. `class_menu_large` contains 92 packages and includes dedicated assets for Fan, Navigation, Settings, DriveSettings, LeftSeat, RearSeatView, RadioPresets, ShortMessages and MyModes.

This is a distinct family from the standard 84×84 fan icon and should not be substituted into compact side navigation without verifying the actual consumer. See [ID8 menu-large icon family and class separation](id8-menu-large-icon-family-2026-12-02.md).


### Actual applet composition targets located — pass 10 follow-up

The filesystem exposes `car_climate` (27 PBA files), `car_seat` (12), `car_settings` (15) and `hmicommonapplet` (10). High-priority files include `st_car_climate_2023_sb_haxn.pba` (sidebar candidate), `st_car_climate_2023_main_player_haxn.pba`, `hmicorefunctionbar.pba` and `hmicoremenu.pba`. Exact LFS hashes and payload sizes are recorded in [ID8 climate applet and shared navigation resource trace](id8-climate-applet-navigation-resource-trace-2026-12-02.md).

The repository already has `tools/inspect_mgu_pba_instances.py`, which can extract component/child widget structure, parameter mappings, authored overrides and candidate resource FIDs. The next join should be PBA structure → resource FID → RES/IDS → icon class, rather than raw filename grep.


### Climate PBA resource-FID audit — pass 11

The temporary Actions audit successfully parsed all seven target PBA payloads (four climate applet PBAs and three shared HMI PBAs). The climate main-player PBA explicitly sets `LT_Table_Climate_8_2_Manual.IconVentilation = 0x50000137` and `IconWindscreenDemister = 0x50000931`; the same ventilation FID is present in the climate selection-bar PBA. The shared `LT_State_Controlbar` maps each button's `Icon` as caller-provided data, confirming that the common function bar itself does not hardcode a specific icon.

This is the first direct PBA-level resource-FID evidence for the fan/ventilation path. The global FID → icon package join is still unresolved, so do not yet assert that `0x50000137` is the package-level ID for `icon_Fan_filled` or use that assumption to assign inactive/selected states. See [climate PBA resource-FID audit](id8-climate-pba-resource-fid-audit-2026-12-02.md).



### Fan/sidebar asset classification — pass 12

The available audit payload was re-opened and the three standard fan packages plus nine `class_menu_large` packages were inspected at bitmap and PBW level. The standard `icon_Fan` outline uses the `eWidgetType_Icon` / `Icon_Default` contract; `icon_Fan_filled` is an image widget using `eParam_ImageId`; `icon_Fan_Small` is a third, separate image package. All are 84×84. The nine menu-large assets are 114×114 image widgets with colorful square artwork and should be treated as large menu artwork, not compact sidebar glyphs absent a consumer trace.

PBA FID `0x50000137` recurs as the climate ventilation icon input and as the first selection-bar icon candidate. This supports a fan/ventilation semantic, but does not prove a direct join to the `icon_Fan_filled` package. The currently available artifact has no SQLite databases or global FID index; the FID-to-package and selected-state joins remain open. See [fan/sidebar asset classification](id8-fan-sidebar-asset-classification-2026-12-02.md).


## Climate selectionbar composition and icon FID candidates (2026-12-02 pass 13)

See [Selectionbar PBA composition and state boundary](id8-selectionbar-pba-composition-and-state-boundary-2026-12-02.md).

| Candidate | Relevance | Evidence state | Reusable findings |
|---|---|---|---|
| LT_State_SelectionBar / LT_List_SelectionBar | high-value | parsed climate PBA + decoded shared PBW | Four-entry climate navigation list, cursor/active-path and left/right shift architecture |
| LT_Button_SelectionBar | high-value | parsed climate PBA + decoded shared PBW | Child Text/Icon inputs; primary selectionbar text class; horizontal content layout; icon margins depend on visible-element count |
| Climate selectionbar icon FIDs | candidate | authored PBA overrides | Four icon FID candidates: 0x50000137, 0x50000911, 0x5000002A, 0x5000002A; global package joins pending |
| Climate selectionbar text FIDs | candidate | authored PBA overrides | Three entries have one Text FID each; fourth has three Text FID overrides whose state/meaning is unresolved |
| LT_State_Controlbar / LT_Button_Controlbar | candidate / global chrome | parsed shared PBA | Separate functionbar with Mode and SecondLevelActive root inputs; caller supplies Icon, Text and SelectionType |

**State boundary:** the climate PBA does not author a per-entry Selected/Focused/Pressed or alternate icon override. Do not mark the icon_Fan / icon_Fan_filled transition as confirmed until the shared button state contract and runtime caller are traced.


## Selectionbar binary PBW audit — pass 14

See [Selectionbar binary PBW audit](id8-selectionbar-binary-pbw-audit-2026-12-02.md). Exact binary payloads were extracted from the existing `mgu22-id8-all-applet-pbas.zip` Library archive and decoded recursively.

| Component | Relevance | Evidence state | Reusable findings |
|---|---|---|---|
| `LT_Button_SelectionBar` | high-value | exact binary PBW | `Icon` child uses `LT_IconClass_Standard`; `Graphic` maps from `Icon`; text uses `LT_TextClass_Selectionbar_Primary`; horizontal content layout and named margins |
| `LT_Button_SelectionBar_OnOffSwitch` | candidate / special case | exact binary PBW | Separate `OnOffSwitch` child; `Checked` maps to `eParam_Selected`; do not generalize this to regular icon buttons |
| `LT_List_SelectionBar` | high-value | exact binary PBW | Visible-element-count-dependent top margins, spacing and element heights for 1–5 entries |
| `LT_State_SelectionBar` | high-value | exact binary PBW | Parent composes list, shared background, back area, arrow, cursor, shadow and render entrypoints; exposes active path, leaf, focus and shift state |

**State boundary update:** the regular icon-button PBW does not declare `eParam_Selected`, a second selected-icon slot or an alternate icon input. The OnOffSwitch variant does declare the Selected mapping. `LT_IconClass_Regular` separately exposes `Checked`, `UseExternalColor` and `ExternalColor`, but the button PBW does not wire its Selected parameter to Checked. Its color imports suggest a possible shared label/glyph tint path, but the provider implementation is not in the recovered PBW set. Thus the regular fan outline/filled pair remains a visual hypothesis, not a confirmed native selected-state transition. See the binary PBW audit for hashes and field-level evidence.


## Selectionbar color and cross-applet FID audit — pass 15

See [Selectionbar color and cross-applet FID audit](id8-selectionbar-color-and-cross-applet-fid-audit-2026-12-02.md).

| Candidate / mechanism | Relevance | Evidence state | Reusable finding |
|---|---|---|---|
| Selectionbar primary color import | high-value | full-archive string scan | Same `ImportTextClass_ColorAsExternal_Selectionbar_Primary` and `ImportTextClass_Color_Selectionbar_Primary` imports occur in both `LT_Button_SelectionBar` and `LT_Button_MenuBar`; provider implementation absent |
| Generic external text color | high-value | decoded `ImportTextClass.pbw` | Explicit `ExternalColor` / `UseExternalColor` inputs; does not itself resolve the Selectionbar provider |
| System color registry | candidate | decoded PBC strings | Generic ten-color token set only; no Selectionbar semantic palette token found |
| FID `0x50000137` | candidate | all-archive PBA byte scan | Reappears in 8 PBA files, including seat, charging, My Modes, IPA and dummy HMI; component/parameter contexts still need parsing |
| FID `0x5000002A` | candidate | all-archive PBA byte scan | Reappears in 14 PBA files across parking, device list, My Modes, personalization, Alexa, MPP and other applets |
| FID `0x50000911` | candidate | all-archive PBA byte scan | Only climate Selectionbar PBA occurrence found in this archive |

**Caution:** raw four-byte matches are not semantic joins. They are candidate PBA locations; do not assume every match is an icon field or map these values directly to AssetDB packages. The full report records the scan scope, filenames and evidence boundary.


## Cross-applet FID distribution and system palette — pass 16

See [cross-applet resource-FID distribution and system palette audit](id8-cross-applet-resource-fid-distribution-and-system-palette-audit-2026-12-02.md).

| Candidate / mechanism | Relevance | Evidence state | Updated finding |
|---|---|---|---|
| `0x50000137` | candidate / high-value ventilation anchor | full 6,406-entry archive; exact PBA byte scan | 15 occurrences across 8 PBAs; climate main-player authored override anchors it to `IconVentilation`, but non-climate semantics remain unassigned |
| `0x5000002A` | candidate | full archive; exact PBA byte scan | 20 occurrences across 14 PBAs spanning parking, device list, climate, My Modes, FESRUEKO, personalization, Alexa and MPP |
| `0x50000911` | candidate | full archive; exact PBA byte scan | One occurrence, in the climate Selectionbar PBA |
| `system_colorregistry.pbc` | candidate / shared UI palette | decoded 253-byte PBC | Ten generic serialized color values; not a Selectionbar-specific state palette, and runtime channel order remains to be verified |

**Evidence boundary:** numeric PBA byte recurrence is not a semantic resource join. Preserve the component/parameter context and join to AssetDB/RES/IDS before assigning an icon name or using a state variant.


## PBA concatenated-record parser and complete FID consumer trace — pass 17

See [PBA concatenated-record parser correction and full FID consumer trace](id8-pba-concatenated-record-parser-and-full-fid-consumer-trace-2026-12-02.md).

| Candidate / mechanism | Relevance | Evidence state | Updated finding |
|---|---|---|---|
| PBA record parser | high-value research tooling | full corpus parse | 411 PBA files contain 1,832 concatenated top-level records; 160 files have multiple records. Parser now handles all records and legacy protobuf groups |
| Corpus coverage | high-value | structural parse | 3,423 component instances and 7,655 child widgets across the 1,832 records; zero parse errors in this archive |
| `0x50000137` | candidate / high-value ventilation anchor | full-record authored override trace | All 15 references across 8 PBAs are now mapped to component/child/parameter contexts. Explicit climate anchor: `IconVentilation`; reused in controlbar, 3D tile, IPA list and slider icon slots |
| `0x5000002A` | candidate | full-record authored override trace | All 20 references across 14 PBAs are mapped to icon-bearing widget slots spanning parking, device list, climate, My Modes, FESRUEKO, IPA, personalization, Alexa and MPP |
| `0x50000911` | candidate | full-record authored override trace | One reference, climate Selectionbar `LT_Button_SelectionBar.Icon` |
| FID → AssetDB join | unresolved | cross-format scan | No direct numeric match in the archive's RES/IDS/PBW/PBC/PBX payloads; package-local bitmap hashes use a different namespace |

**Parser correction:** earlier analysis inspected only the first top-level field-1 record in each PBA and did not support protobuf groups. The updated tool iterates all records and handles group wire types. Exact consumer paths and the corrected evidence boundary are in the pass 17 report.


### Full-corpus SelectionBar state evidence — pass 17 follow-up

The corrected parser found 72 `LT_Button_SelectionBar` instances in 31 PBA files. Across their authored overrides there are 78 `Text` values and 49 `Icon` values, with zero `Selected`, `SelectedIcon`, `ActiveIcon` or state-specific icon parameters. This broadens the no-icon-swap evidence beyond the climate applet. The shared PBW also has no regular-button Selected→Checked mapping or alternate icon slot. Active appearance is therefore more likely supplied by parent navigation/focus/cursor state and/or the shared color/style path. Exact runtime tint/focus behavior remains unproven; do not implement a global outline/filled swap as native behavior yet.


## Extracted ivi_fs AssetDB coverage and LFS boundary — pass 18 (2026-12-02)

See [extracted-filesystem AssetDB coverage and LFS boundary](id8-extracted-filesystem-assetdb-coverage-and-lfs-boundary-2026-12-02.md).

The committed `ivi_fs` tree contains 12,682 entries, including 905 PBWs, 403 PBAs, 47 PBXs, 104 RES files, 72 IDS files and two PBC files. These binary entries are represented by Git LFS pointer blobs (typically 127–133 bytes) in the GitHub tree; path presence is verifiable, but the payload tables are not readable through the repository contents API.

The visible `common/id8/assetDB` subtree has 121 entries and is a limited package slice: EEW contains ten named icon packages (BatteryStatus, Colored, ContactReplacementInitials, Favorite, NetworkStatus, NorthindicatorDirection/Perspective, QQAddFav, TrafficInfo, twoIconStack) plus other widget packages; a separate `icon_dummy` package is present. The generic `icon_Fan`, `icon_Fan_filled` and `icon_Fan_Small` packages are absent from this particular `ivi_fs` AssetDB subtree and remain sourced to the separately recovered package archive/source root. Do not merge these source slices or treat their counts as one corpus.

**Join consequence:** the current committed `ivi_fs` LFS pointers cannot close the 32-bit PBA FID → package-local 128-bit bitmap ID mapping. The SelectionBar state conclusion remains unchanged: no authored alternate/selected icon parameter was found across 72 regular SelectionBar instances.


## Color-registry subsystem inventory and SelectionBar provider boundary — pass 19 (2026-12-02)

See [color-registry subsystems and SelectionBar provider boundary](id8-color-registry-subsystems-and-selectionbar-provider-boundary-2026-12-02.md).

The committed `ivi_fs` tree separates HMI widget registries (`system_colorregistry.pbc`, `VEHICLE_CARPAINT_colorregistry.pbc`) from DIDUI theme/mode registries (`colorregistry.ptc`, `colorregistry_Adaptive.ptc`, `colorregistry_Artmode_01.ptc`, `colorregistry_Efficiency.ptc`, `colorregistry_Joy.ptc`, `colorregistry_MPA.ptc`, `colorregistry_Relax.ptc`, `colorregistry_Silent.ptc`, `colorregistry_Sport.ptc`). Similar PTC registry roots exist under `bmwm`, `rr` and `guidingui`. Do not assume the DIDUI PTC family provides the HMI SelectionBar color import.

Additional leads: HMI/DIDUI/GuidingUI `common/webserver/colorRegistry` resource trees and package metadata for `libde.bmw.infotainment.colorregistryupdateservice.stub.someip3`. These paths establish the presence of a color-registry web resource and update-service stub, not their API or relationship to HMI text classes. Native SelectionBar/MenuBar PBWs and ImportTextClass are independently present under `hmi/data/ro/common/id8/widget`; the concrete Selectionbar-primary provider remains unresolved.
