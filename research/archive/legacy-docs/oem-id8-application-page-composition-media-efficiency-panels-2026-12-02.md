# MGU22 ID8: application page composition, MediaPlayer, Efficiency and panel contracts — 2026-12-02

## Scope

This pass continues the application-internal UI investigation. Start Menu tiles, launcher widgets, Toolbelt and MenuDock are not used as visual references. The evidence comes from the recovered common ID8 PBW library under `ivi/common/id8/widget/`. These are source-level widget descriptors; without the corresponding runtime scene and a live screenshot, they do not prove final pixels or exact screen placement.

## New application exemplars

### MediaPlayer: a composite player page, not a generic list screen

`LT_State_MediaPlayer.pbw` declares a `eWidgetType_PlayerBasic` root and distinct children/regions:
- `List` uses `LT_List_Regular`, with explicit vertical scroll-area fade extensions and begin/end fade controls.
- `MetaInfo` is a separate static area.
- `Video` is a separate `eWidgetType_VideoWidgetArea`, gated by `DisplayMode`.
- `SelectionBarBackgroundCustomProxy` uses `eWidgetType_SelectionBarBackgroundProxy` and can override the background panel based on player/list/video states.
- The page has explicit `DisplayMode`, `AutoScrollFocus`, navigation-transparency and left/right shift/arrow visibility state.
- Panel size is parameterized through `MediaPlayer_ListContentWidth`; panel visibility can be controlled by container activity.

Interpretation: the MediaPlayer page is a multi-region application composition with list, metadata and video alternatives, and a state-aware background-panel proxy. It is not simply a list placed on a generic tablet. The proxy/background relationship needs runtime/material tracing before visual claims about its appearance.

### Efficiency: a dedicated content table with three rating channels

`LT_Table_Efficiency.pbw` declares:
- Energy-flow primary and secondary text classes.
- A `Forecast` group implemented through `eWidgetType_EfficiencySlider`, with independent visibility, icon, text, rating and win/lose animation controls.
- Separate `Speed` and `Acceleration` groups, each with its own visibility, icon, text, rating and win/lose animation inputs.
- A VEM icon branch with its own visibility and X/Z position tokens.
- Explicit vertical composition branches for energy-flow text and sliders, plus named top/bottom margins, text-to-slider spacing, left/right margins, slider spacing and content width.

Interpretation: this is a structured application-specific dashboard/table, not a generic list row. It provides a third unrelated application example to compare with Equalizer and SeatSettings. The descriptor identifies semantic regions and layout token names, but not their resolved numeric values or final graphic treatment.

### SeatSettings state: application-level tablet composition

`LT_State_SeatSettings.pbw` wraps the previously inspected `LT_Table_SeatSettings` content in a tablet/cursor application state. It has separate static content and dynamic content entry points, a background overlay, arrow/cursor/shadow/foreground entry points, and seat-specific position imports. Headline text uses separate primary and secondary text classes with distinct layout tokens for upper/lower lines. This confirms that the seat artwork/table is embedded in a broader application page structure, rather than being a standalone illustration.

## Reusable page/panel contracts

### `PanelBackground.pbw` and `ImportPanels.pbw`

The common panel widget exposes:
- Panel asset child, opacity/composition/container-active state.
- Width/height and panel-width/height adjustment inputs.
- Selection panel, left/right corners and corner visibility/size.
- Separate right/left/ear/navigation shadow controls, shadow width and strength.
- Navigation transparency, second-level mode, edges-only mode and background opacity.
- A panel type selector and corner-size token.

`ImportPanels.pbw` wires a `PanelBackground` child and forwards panel visibility, opacity, container-active state, panel type, corner geometry, navigation transparency, shadow and edge/background parameters. It also exposes a panel render-pass/background entry point.

Interpretation: app panels are a reusable, parameterized component with more than a simple rounded rectangle. The descriptor supports separate shadow/corner/edge/navigation-transparency behavior. It does not establish that every application uses this exact panel or that its visible color/blur is fixed.

### Basic application tablet templates

`BasicWideTablet.pbw` is a compact wrapper for `eWidgetType_WideTabletBasic` / `eWidgetType_PlayerBasic`. It declares content-area width, panel size/visibility, tablet focus and function-list presence, and an `Entrypoint_ContentArea`. The no-panel and fullscreen variants expose more explicit background-static/dynamic, cursor, tablet-shadow, content-area and foreground entry points, plus imports for titlebar, stage background, touch area, render passes and animation.

Interpretation: the application page system is organized around named render/content entry points and template variants, not a single flat panel. A no-panel/fullscreen template exists, so panel treatment is contextual rather than universal.

### Popup panel

`BasicPositionPopup.pbw` delegates to a popup panel implementation and exposes panel size policy, panel type and corner-size token. `BasicPopup.pbw` additionally declares background overlay, content visibility, popup positioning, preferred content size, arrow placement/size, center/left/right placement offsets, tablet target position, cursor/shadow/content/foreground entry points and popup animation imports. The earlier `LT_State_Popup_Dropdown` inspection shows the dropdown list and dimmer as a separate popup state.

Interpretation: popup presentation is a separate overlay composition with positioning, background dimming and panel geometry, rather than merely expanding the originating row in place.

## Cross-application comparison so far

| Application/widget | Distinctive content contract | Reusable app-level structure |
|---|---|---|
| Equalizer | Nine slider channels, per-channel labels/offsets and focused-slider state | Table/layout branches and common text/layout tokens |
| SeatSettings | Driver/co-driver assets, seat focus and separate side-switch touch area | Tablet page, static/dynamic content, headline classes, overlay/cursor/shadow entry points |
| Efficiency | Energy-flow text plus Forecast/Speed/Acceleration rating-slider groups | Named vertical layout and spacing tokens |
| MediaPlayer | List, metadata and video regions with display-mode switching | Player-basic page, panel proxy, scroll fade and navigation state |

The repeated pattern is not one identical screen layout. It is a reusable application framework (page/template entry points, content areas, panel/overlay, cursor/shadow, text classes and layout tokens) combined with app-specific content composition.

## Evidence limits

- PBW field numbers are decoded structurally; undocumented numeric fields are not assigned speculative semantics.
- Names such as `MediaPlayer_ListContentWidth` and `Table_Efficiency_Content_Width` are token identifiers, not resolved measurements.
- The current recovered artifact includes common widget PBWs and selected control assets, but not all parent application packages or all scene/material payloads needed to resolve every child asset and render state.
- No live screenshot/runtime capture is included. This report must not be described as pixel-accurate reconstruction.

## Next research steps

1. Trace `LT_State_MediaPlayer` and `LT_Table_Efficiency` through their referenced scene/widget dependencies and resolve their actual asset/material bindings where present in the recovered package set.
2. Decode the panel/background asset and scene implementation; distinguish panel geometry, shadow, edge and navigation-transparency effects.
3. Follow `LT_Button_1Row`, `LT_Button_2Row` and `LT_List_Regular` imports to the shared text/icon/graphic composition and separator/scroll implementation.
4. Compare additional unrelated app pages (e.g. MyModes, VehicleStatus or another settings page) to determine which page contracts are truly global.
5. Record any newly resolved token values and image/mesh evidence separately from semantic PBW declarations.

## Source inventory

Primary files inspected:
- `LT_State_MediaPlayer.pbw`
- `LT_Table_Efficiency.pbw`
- `LT_State_SeatSettings.pbw`
- `PanelBackground.pbw`
- `ImportPanels.pbw`
- `BasicWideTablet.pbw`
- `BasicWideTablet_NoPanel.pbw`
- `BasicFullscreen.pbw`
- `BasicPositionPopup.pbw`
- `BasicPopup.pbw`
- `LT_State_ListTable.pbw`
- `LT_State_Popup_Dropdown.pbw`

All are from the recovered MGU22 ID8 common widget library, not from Start Menu tile resources.
