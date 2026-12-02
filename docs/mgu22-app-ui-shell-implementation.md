# MGU22 application UI shell — implementation checkpoint

**Branch:** `work/mgu22-native-climate-shell`  
**Scope:** application-window interface patterns, reusable app widgets and their interaction states.  
**Explicitly out of scope:** Start Menu, Tiles and launcher presentation.

## Scope correction

The climate PBA is a source of OEM graphics, meshes and shader examples, but it is not the global template for all ID8 applications. The workbench therefore treats climate as one asset family and uses the cross-application PBW census to define the component catalogue.

The new browser workbench is isolated at `web-preview/mgu22-app-ui-shell.html`. It does not replace the existing climate preview or change the MGU app entry point. Shared project-side primitives live in `web-preview/mgu22-ui-components.js`; theme tokens and asset provenance are isolated in `web-preview/mgu22-ui-theme.js`; reusable pictograms and visual states live in `web-preview/mgu22-ui-graphics.js`. These modules are project-side helpers, not BMW runtime code.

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

The primitives bind to semantic data attributes/classes in the preview and do not depend on vehicle APIs. Their purpose is to keep interaction behavior consistent while visual resources are progressively replaced. Unit coverage is in `tests/mgu22_ui_components.test.js`, `tests/mgu22_ui_graphics.test.js` and `tests/mgu22_ui_widgets.test.js`, and is included in the branch test workflow.

## Theme and asset registry

`web-preview/mgu22-ui-theme.js` separates visual tokens and asset identities from the screen markup:

- `provisionalTheme` contains the current workbench palette, spacing, radius and typography tokens. Every value is explicitly tagged `project-provisional`; none is presented as a decoded OEM UITheme/Hmicolor value.
- `apply()` maps semantic token names to CSS custom properties and marks the document with theme ID/evidence attributes.
- `assets` is a provenance-aware placeholder registry. Placeholder glyphs/artwork are explicitly `project-placeholder` / `not-oem`.
- `validateOEMAsset()` requires both a resource ID and source package before an asset can be accepted as OEM-backed. The shared catalogue additionally requires an evidence reference and asset kind. This is a validation guardrail, not proof that any resource has already been resolved.

The preview loads the theme registry before the shared interaction module. This makes future OEM resource joins replaceable without rewriting application screens.

## Graphics primitives and preview publishing

`web-preview/mgu22-ui-assets.js` is the canonical asset catalogue. It assigns each asset a stable ID, semantic role, provenance, confidence, source package/resource ID/evidence reference (null until resolved), supported states, scaling mode and replacement rule. `web-preview/mgu22-ui-graphics.js` renders generic line pictograms from that catalogue. Every SVG carries asset ID, provenance and confidence attributes; every current icon is explicitly `project-placeholder` / `not-oem`.

`web-preview/mgu22-ui-graphics.css` contains reusable icon-state and surface primitives. `web-preview/mgu22-ui-widgets.js` adds reusable templates for application list rows, value rows, seat controls, equalizer bands and media transport; `mgu22-ui-widgets.css` provides their provisional presentation. The canonical `mgu22-native-shell.html` now instantiates the list/table, seat, equalizer and media transport regions through these templates. Seat selection and media play/pause are local preview interactions only. The templates are based on the recovered component families (`LT_State_ListTable`, `LT_State_SeatSettings`, `LT_Table_Equalizer`, `LT_State_PlayerLiveCar`) but do not claim OEM pixel geometry or exact runtime behavior. All text is HTML-escaped, disabled/selected states are semantic, and these widgets are disconnected from vehicle signals and commands. The theme registry consumes the same canonical catalogue, preventing the theme and renderer from silently drifting into separate icon inventories. OEM acceptance requires a resource ID, source package, evidence reference and asset kind; a semantic label alone is insufficient.

The visual layer now exposes semantic tokens and reusable states for hover, selected, disabled and keyboard focus, stronger separators, inset surfaces and panel elevation. These are styling primitives for the project preview; their numeric values remain provisional.

The canonical published preview path is `web-preview/mgu22-native-shell.html`. It now mirrors the application UI workbench, so the existing GitHub Pages URL `/mgu22-native-shell.html` points to the app-screen study rather than the earlier climate-only mock. The separate `mgu22-app-ui-shell.html` remains available for development.



### Additional OEM source-resource index

A directory inventory of the checked-in MGU22 filesystem tree found:

- Shared fonts under `/usr/share/didui/common/font`, including `BMWTNA_RG.otf` (336,464 bytes) and `BMWTNA_LG.otf` (330,200 bytes). The repository stores both as Git LFS pointers; their font tables/glyph coverage have not been inspected in this pass.
- ID8 color registries under `/usr/share/didui/bmw/id8/widget`, including `colorregistry.ptc`, `colorregistry_Adaptive.ptc` and `colorregistry_Sport.ptc`. These are also Git LFS pointers; no token values are inferred from filenames.
- The inspected `id8/widgetasset` subtree contains only `guiding` assets. The inspected `common/widgetasset` subtree contains `offscreenbufferHUD`, `scene_camera_crane` and `scene_remote`. These are not generic application icon packs and are not substituted into settings/media/seat UI.

The five source files are indexed in `MGU22AssetCatalog.sourceResources` with exact path, LFS object SHA-256 and byte size. They are marked `oem-lfs-pointer` / `indexed-only-payload-not-inspected`, separate from renderable assets. They must not be used as live font or theme inputs until their LFS payloads are available and decoded. This keeps the current provisional palette and font fallback honest while preserving exact source identities for the next resource pass.

## Visual evidence and limits

- The current charcoal/graphite palette and orange focus accent are project-authored provisional tokens. They are **not** established OEM UITheme/Hmicolor values.
- The global rendering research identified separate UITheme, Hmicolor, ColorRegistryUpdateService, HmiContext2 and HmiMenuSettings service families. Their exact contracts and responsibilities are not yet decoded; do not hardcode assumptions about their ownership of theme or navigation state.
- The cross-application inventory confirms reusable list, seat, player, equalizer, efficiency, mode, dropdown and slider component families.
- The exact OEM font, font weights, icon bitmaps, text classes, list animation curves, focus transitions and global window chrome remain unresolved.
- Text/glyph marks in the workbench are placeholders. They must not be mistaken for recovered BMW icon artwork.
- Climate table bitmap/mesh/shader resources remain valid OEM graphic references, but they must be used only where their source identity and visual role match. They are not generic application icons.
- No values in the workbench are read from the vehicle. No vehicle command or signal binding is implemented.

## Next safe implementation steps

1. Replace generic icon placeholders with resource-backed OEM assets only after resolving resource IDs and source packages.
2. Replace the provisional token set with source-backed theme values only after UITheme/Hmicolor contracts are decoded; keep evidence metadata attached to each token set.
3. Continue consolidating component behavior and accessibility states in the shared project-side layer, keeping it distinct from recovered OEM classes.
4. Join the common application PBW imports to RES/IDS/PBX/attributes/PBVAR/PBC/PBCONST resources. Prioritize text classes and list animation imports when data-analysis access returns.
5. Resolve the generic icon widget families against exact bitmap IDs and state variants; do not draw replacement icons from semantic names.
6. Decode titlebar, list/table, dropdown, slider and focus/selection resource graphs from unrelated application families.
7. Recover theme/font service contracts and actual app text classes before treating the project palette or typography as OEM.
8. Replace the workbench placeholders with source-backed assets only after exact resource joins and state bindings are confirmed.
9. Keep the canonical asset catalogue synchronized with every new icon/artwork; tests enforce one metadata record per rendered icon.
10. Add OEM entries alongside placeholders first, compare their variants/states, then switch the UI mapping only after visual validation.\n11. Promote the widget templates from demo use into the app workbench one component family at a time; compare the PBW structure and state transitions before treating a template as a native-equivalent component.

## Safety boundary

This pass adds a standalone browser workbench and documentation only. It does not modify `main.js`, `app.json`, the existing working climate UI, signal bindings, diagnostics or vehicle write paths.
