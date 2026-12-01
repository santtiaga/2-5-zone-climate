# MGU22 ID8: MyModes and VehicleStatus application content patterns — 2026-12-02

## Scope and evidence

This pass inspects two more app-oriented common PBWs from `ivi/common/id8/widget/`: `LT_Table_MyModes.pbw` and `LT_Button_VehicleStatus.pbw`. They are used to test whether the app framework discovered in MediaPlayer, Efficiency, Equalizer and SeatSettings also supports materially different content patterns. Start Menu/launcher elements remain out of scope as visual references.

## MyModes: rich content panel with progress/time controls

`LT_Table_MyModes` is not a standard list row. Its descriptor contains:
- A primary graphic asset child with AssetId/visibility inputs.
- A title text class (`LT_TextClass_Highlight_Text`) and a separate description text class (`LT_TextClass_List_Info_White`).
- Independent additional-content and overlay visibility.
- A round preview icon class, plus a separate flat/dim asset branch.
- Left and right time text fields using a remaining-time text class.
- A continuous progress bar child with progress, buffer, reflection and editable-progress inputs.
- Explicit touch-margin and top/bottom/left/right margin parameters.
- Separate render-pass/layout branches for graphic, flat overlay text and content preview.
- Named layout tokens for left/top margins, progress-bar dimensions/position, interaction-content position, time-text width/position and remaining-time line height.

Interpretation: MyModes uses a media/content-preview style composition with artwork, text hierarchy, time metadata and a progress indicator. It broadens the design-system inventory beyond settings rows and tables. The descriptor does not resolve the actual AssetId or establish exact rendered colors, font sizes or dimensions.

## VehicleStatus: reusable two-line list row with icon counter

`LT_Button_VehicleStatus` is a compact list-entry component with:
- Separate primary and secondary text classes (`LT_TextClass_List_Primary`, `LT_TextClass_List_Secondary`).
- Independent secondary-text visibility and min/max line constraints.
- An icon child implemented as `eWidgetType_IconWithCounter`, with count and external-color controls.
- A separate optional graphic child.
- Explicit icon color switching and an external-color input.
- Horizontal and vertical margin tokens for icon-to-border, text-to-border, text-to-bottom, icon-to-bottom, graphic-to-text and text-to-text spacing.
- A vertical result layout and list-entry interface/bindings.
- Vertical scroll-area content animation import.

Interpretation: the two-line row contract is semantic and compositional: text, icon-with-counter and optional graphic are independently controlled, and its layout is tokenized. This provides a concrete app-list row exemplar that is distinct from the very compact generic 1Row/2Row wrapper PBWs. It does not prove that every app row uses this specialized VehicleStatus variant.

## Updated cross-app design-system model

The app examples now show several reusable content families:
1. **List/table pages:** ListTable with optional header and sibling preview region; VehicleStatus rows with primary/secondary text, icon counters and optional graphics.
2. **Control/settings pages:** Equalizer channels and SeatSettings seat assets/focus/touch regions.
3. **Application dashboards:** Efficiency's energy-flow and three rating-slider groups.
4. **Media/content pages:** MediaPlayer's list/metadata/video regions and MyModes' artwork/title/description/time/progress composition.
5. **Overlays/popups:** dedicated popup page states, background dimmer and independently positioned panel/content.

The consistent system is therefore a set of shared text classes, list-entry interfaces, geometry tokens, render/content entry points, panel/overlay and interaction-state contracts. The content arrangement itself is application-specific; a single universal page layout should not be assumed.

## Limits

- PBW descriptors establish component names, child relationships and declared inputs, not final pixel appearance.
- Token identifiers are not resolved values.
- No parent application runtime capture or complete AssetId-to-artwork join was available in this pass.
- The generic `LT_Button_1Row` and `LT_Button_2Row` wrappers remain too compact to infer their full rendering independently; VehicleStatus is evidence for one specialized list-row composition, not a substitute for tracing those imports.

## Next steps

1. Trace the `LT_Button_VehicleStatus` text/icon/graphic child classes and resolve the icon-counter asset and color-switch behavior.
2. Follow MyModes' AssetId and GraphicRenderPass references into actual scene/asset payloads.
3. Inspect the remaining shared 1Row/2Row and regular-list imports to distinguish the base row implementation from specialized variants.
4. Continue comparing unrelated app pages and record which layout contracts recur versus which are app-specific.

## Source files

- `LT_Table_MyModes.pbw`
- `LT_Button_VehicleStatus.pbw`
- `LT_State_ListTable.pbw`
- `LT_Button_1Row.pbw`
- `LT_Button_2Row.pbw`
