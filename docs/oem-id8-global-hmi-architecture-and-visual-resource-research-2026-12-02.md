# BMW ID8 global HMI architecture and visual-resource research — 2026-12-02

## Research scope correction

The climate applet is one reference implementation for visual resources (graphics, icons, backgrounds, control artwork and effects), not the boundary of this reverse-engineering project. The primary target is the **shared BMW MGU22 / iDrive 8 HMI system**: its global composition, reusable widgets, navigation, panels, status areas, interaction/focus states, animation/effects, typography, colour registries, iconography and application integration.

Climate-specific code remains useful where it exposes reusable controls or provides a known example of asset-to-widget binding. Climate-specific service logic is a separate, lower-priority track and must not dominate the overall investigation.

## Repository evidence inspected

The research branch contains the full extracted MGU22 filesystem workspace, including:
- ID8 widget asset database under `swfk_0000a6b1_007_023_004/rootfs/id8/assetDB`;
- ID8 widget assets under `.../rootfs/id8/widgetasset`;
- shared ID8 PBW widget library under `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget`;
- global OAP ID8 application description files under `oap_fs/rootfs/usr/lib/oap-mainapp/rhmiData/uiDescriptions/ID8/`.

The global ID8 description directory contains:
- `application.xml`
- `uiDescription.json`

These should be treated as the starting point for the global application/navigation/screen architecture, not as climate resources.

## First shared-widget inventory

The common ID8 widget directory includes a broad reusable UI component library. Names observed in the directory listing include:

### Application shell and composition
- `BasicFullscreen.pbw`
- `BasicOverlay.pbw`
- `BasicOverlayTouch.pbw`
- `BasicPopup.pbw`
- `BasicPositionPopup.pbw`
- `BasicPositionWidget.pbw`
- `BasicStartmenuWidget.pbw`
- `BasicTile.pbw`
- `BasicWideTablet.pbw`
- `DrawerFlap.pbw`
- `PanelBackground.pbw`
- `StageBackground.pbw`
- `StageCurtain` widget type
- `BasicToolbelt.pbw`

### Global navigation and shared regions
- `TitlebarSharedProxy.pbw`
- `StatusbarAreaSharedProxy.pbw`
- `SelectionbarBackgroundSharedProxy.pbw`
- `SelectionbarBackAreaSharedProxy.pbw`
- `LT_Titlebar_Provider.pbw`
- `LT_Titlebar_Speller.pbw`
- `LT_TouchLabel_Statusbar_Info.pbw`
- `LT_TouchLabel_Statusbar_Time.pbw`

### Input, focus and interaction
- `BasicButtonRound.pbw`
- `DirectTouchButton.pbw`
- `OnOffSwitch.pbw`
- `Checkbox.pbw`
- `Radiobutton.pbw`
- `TouchFeedback.pbw`
- `TouchAreaSeparators.pbw`
- `eWidgetType_IconTouchButton.pbw`
- `eWidgetType_MaskImage.pbw`
- `eWidgetType_Button_CTA.pbw`
- `eWidgetType_Button_SeatSetting.pbw`

### Visual primitives and data presentation
- `GraphicFrame.pbw`
- `ShadowArea.pbw`
- `ShadowGraphic.pbw`
- `ColorBackground.pbw`
- `Textflat.pbw`
- `ValueList.pbw`
- `Progressbar.pbw`
- `ScrollBar.pbw`
- `Tooltip.pbw`
- `NotificationElement.pbw`
- `ErrorWidget.pbw`

### System-wide resources
- `system_colorregistry.pbw`
- `system_constants.pbconst`
- `variantregistry_ext.pbvar`
- `variantregistry_ext_car.pbvar`
- `VEHICLE_CARPAINT_colorregistry.pbc`

This inventory is based on repository directory entries. It identifies promising source artifacts but does not yet decode their internals or prove the exact runtime composition of a particular vehicle build.

## First global assetDB/widgetasset inventory

The ID8 asset database has separate top-level domains including:
- `00_Baukasten`
- `02_Media`
- `03_Communication`
- `04_Navigation`
- `05_LiveCar`
- `06_Apps`
- `EEW`
- `high`
- `icons`
- `tile_background_dummy`

The widgetasset tree includes reusable and app-specific visual packages such as:
- `cursor`, `cursor_superstack_widget`, `widget_cursor`;
- `blur_superstack_background`, `blur_superstack_panel`;
- `tiles_background`, `stage_superstack`;
- `media_widget_background`, `news_superstack_widget_background`, `traffic_widget_background`;
- `WeatherBackground` and variants;
- `seat_overlay`, `seatcomfort_content`;
- `clock`, `textflat`, `balanceFaderBackground`;
- climate-related packages including `climate_slider_round_button` and delivery assets.

This strongly suggests the visual system is distributed across shared PBW components, assetDB content, widgetasset packages and global OAP UI descriptions. Do not treat any single climate PBA/PBW as a complete source for the ID8 visual language.

## Existing project design notes: status and correction

The repository already has `docs/mgu22-ui-design-system.md`, which records a provisional app-level visual language (dark graphite, quiet hierarchy, restrained separators, functional colour). It explicitly distinguishes an inspired implementation from a pixel-exact OEM reconstruction. Keep that document as the app design specification, but do not use its provisional tokens as proof of BMW's actual OEM values until they are extracted from the global ID8 resources.

The existing climate-specific resource-index, PBW logic-node and round-slider findings remain valuable technical methods and a visual case study. They are not a substitute for inspecting shared navigation, title/status bars, overlays, panels, focus/selection, touch feedback, icon assets, typography and app shell.

## Updated research workstreams

1. **Global application architecture:** parse `application.xml` and `uiDescription.json`; map app/page/screen hierarchy, navigation, global regions, lifecycle, orientation/resolution and resource references.
2. **Shared PBW library:** inventory all PBWs by reusable role; parse scene hierarchy, node types, variants, conditions, inputs, outputs, shared proxies and dependencies.
3. **Global visual resources:** inspect assetDB icon classes, illustration categories, tile backgrounds, masks, fonts, material/texture assets and naming/ID sidecars.
4. **Visual rendering pipeline:** identify how PBW/PBX scenes reference bitmap/effect/shader resources, how layers blend, and how focus/pressed/disabled/selected states are rendered.
5. **Design tokens and typography:** recover actual colour registries, font families/weights/sizes, opacity, spacing, radii, separator widths and standard control geometry from OEM resources.
6. **Application composition:** correlate global UI descriptions, common widgets, app-specific PBA/PBW files and runtime loader/provider data to reconstruct how screens are assembled.
7. **Climate as a visual case study:** use climate controls only to validate shared widget patterns and provide known examples of icon, background, slider and state rendering.
8. **Service logic as a separate track:** continue protocol/provider reverse engineering where it is necessary to understand data-driven states, but do not let it displace the global HMI/visual research.

## Immediate next steps

- Recover and parse `application.xml` and `uiDescription.json` from the OAP ID8 directory.
- Create a complete path/size/hash inventory of shared ID8 PBWs, PB constants, colour registries, variant registries, assetDB and widgetasset packages.
- Select a small representative set for detailed disassembly: `BasicFullscreen`, `BasicOverlay`, `PanelBackground`, `TitlebarSharedProxy`, `StatusbarAreaSharedProxy`, `BasicButtonRound`, `OnOffSwitch`, `TouchFeedback`, `GraphicFrame`, `ShadowGraphic`, plus representative icon and background assets.
- Recover the global screen shell and visual-state conventions before drawing conclusions from individual apps.
- Record every pass in a dated report and update the research README. Keep all work on `research/mgu22-resource-id-joins`; do not modify the working app or `main` without a separate explicit request.

## Research summary

The project scope is now explicitly global ID8 HMI reverse engineering. A first filesystem inventory already shows a substantial shared component library for the app shell, overlays, panels, title/status bars, buttons, switches, touch feedback, shadows, text and colour/variant registries. The next decisive source is the global OAP ID8 application description, followed by systematic PBW and assetDB extraction. Climate remains a valuable visual specimen, not the research boundary.


## Global asset extraction workflow update

The existing temporary MGU22 asset workflow was expanded in commit `5cf9dd3` so its next manual run also hydrates a representative shared-ID8 set, rather than only climate-specific assets:
- global shell PBWs: `BasicFullscreen`, `BasicOverlay`, `BasicPopup`, `PanelBackground`, `StageBackground`;
- shared title/status region proxies;
- reusable buttons, switches, touch feedback, graphic frame and shadow graphic;
- system colour registry, constants and variant registries;
- default icon assetDB class and representative blur, tile-background and cursor widgetasset packages;
- complete Git path inventories for the shared widget, assetDB and widgetasset trees.

The global OAP `application.xml` and `uiDescription.json` remain part of the extraction. This workflow update is committed but not yet executed; no new decoded asset contents are claimed until its Actions artifact is available.
