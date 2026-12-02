# MGU22 application UI shell — implementation checkpoint

**Branch:** `work/mgu22-native-climate-shell`  
**Scope:** application-window interface patterns, reusable app widgets and their interaction states.  
**Explicitly out of scope:** Start Menu, Tiles and launcher presentation.

## Scope correction

The climate PBA is a source of OEM graphics, meshes and shader examples, but it is not the global template for all ID8 applications. The workbench therefore treats climate as one asset family and uses the cross-application PBW census to define the component catalogue.

The new browser workbench is isolated at `web-preview/mgu22-app-ui-shell.html`. It does not replace the existing climate preview or change the MGU app entry point. Shared project-side primitives live in `web-preview/mgu22-ui-components.js`; they are not claimed to be BMW runtime classes.

## Recovered application component families

| Source component / state | Recovered composition or imports | How it is represented in the workbench |
|---|---|---|
| `LT_State_ListTable` | list/table, static area, external scene, touch separator, filter bar, stripline, navigation button types | List rows, selection, filter/search, detail pane |
| `LT_State_SeatSettings` | seat table, seat button, general seat area | Seat settings list and detail state |
| `LT_State_PlayerLiveCar` | PlayerBasic, StaticArea, Vehicle_Content, SelectionBarBackgroundProxy | Media/player layout probe |
| `LT_Table_Equalizer` | Equalizer, Internal_Textclass_Equalizer, Asset | Equalizer control layout probe |
| `LT_Table_Efficiency` | EfficiencySlider, Asset, JourneyInfo | Journey metrics and value slider |
| `LT_Table_MyModes` | Asset, Progressbar_Continuous | Mode list and continuous progress element |
| `LT_Button_Dropdown` | InputFieldDropdown, Internal_DropDown_InInputField, ValueList | Native-style select/dropdown placeholder |
| `LT_Slider` | slider bar and standard left/right buttons | Slider interaction probe |

These are component-family observations from the decoded PBW inventory. The workbench does not claim that its current CSS geometry is OEM pixel geometry.

## Application shell structure

The first implementation pass uses a deliberately small app-window frame:

1. **Application header:** app identity and horizontal in-app navigation. This is application navigation, not Start Menu navigation.
2. **Page heading:** one page title with a quiet component/category label.
3. **Content workspace:** primary list/table or application-specific content, with a secondary detail/control area where useful.
4. **Reusable row/control states:** default, selected/focused, active, disabled and value display.
5. **Status/evidence footer:** states that the workbench is simulated and disconnected from vehicle commands.

The layout is an engineering scaffold for comparing component families. It is not a claim that every BMW applet uses the same two-column composition.

## Shared component layer

`web-preview/mgu22-ui-components.js` now provides a small reusable layer for:

- application tab navigation, including left/right, Home and End keyboard navigation;
- selectable list rows with selected/disabled ARIA state and arrow-key navigation;
- range controls with synchronized value labels;
- list search filtering;
- escaped HTML render helpers for list rows and detail rows.

The primitives bind to semantic data attributes/classes in the preview and do not depend on vehicle APIs. Their purpose is to keep interaction behavior consistent while visual resources are progressively replaced. Unit coverage is in `tests/mgu22_ui_components.test.js` and is included in the branch test workflow.

## Visual evidence and limits

- The current charcoal/graphite palette and orange focus accent are project-authored provisional tokens. They are **not** established OEM UITheme/Hmicolor values.
- The global rendering research identified separate UITheme, Hmicolor, ColorRegistryUpdateService, HmiContext2 and HmiMenuSettings service families. Their exact contracts and responsibilities are not yet decoded; do not hardcode assumptions about their ownership of theme or navigation state.
- The cross-application inventory confirms reusable list, seat, player, equalizer, efficiency, mode, dropdown and slider component families.
- The exact OEM font, font weights, icon bitmaps, text classes, list animation curves, focus transitions and global window chrome remain unresolved.
- Text/glyph marks in the workbench are placeholders. They must not be mistaken for recovered BMW icon artwork.
- Climate table bitmap/mesh/shader resources remain valid OEM graphic references, but they must be used only where their source identity and visual role match. They are not generic application icons.
- No values in the workbench are read from the vehicle. No vehicle command or signal binding is implemented.

## Next safe implementation steps

1. Continue consolidating component behavior and accessibility states in the shared project-side layer, keeping it distinct from recovered OEM classes.
2. Join the common application PBW imports to RES/IDS/PBX/attributes/PBVAR/PBC/PBCONST resources. Prioritize text classes and list animation imports when data-analysis access returns.
3. Resolve the generic icon widget families against exact bitmap IDs and state variants; do not draw replacement icons from semantic names.
4. Decode titlebar, list/table, dropdown, slider and focus/selection resource graphs from unrelated application families.
5. Recover theme/font service contracts and actual app text classes before treating the project palette or typography as OEM.
6. Replace the workbench placeholders with source-backed assets only after exact resource joins and state bindings are confirmed.

## Safety boundary

This pass adds a standalone browser workbench and documentation only. It does not modify `main.js`, `app.json`, the existing working climate UI, signal bindings, diagnostics or vehicle write paths.
