# Complete shared ID8 widget library and global OAP shell analysis — 2026-12-02

## Scope and artifact provenance

The temporary workflow `.github/workflows/temporary-mgu22-global-id8-extract.yml` completed successfully:

- workflow run: [46757616093](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46757616093)
- artifact: `mgu22-global-id8`, artifact ID `15546046770`
- artifact ZIP: 13,639,855 bytes (about 13.0 MiB)
- workflow head: `f6e1d73a1ffc083301e3f0991224e420654ac0e6`
- extracted nested package: `mgu22-global-id8.zip`
- package manifest: 4,353 file entries
- `ivi/widget-all-paths.txt`: 659 entries
- `ivi/common/id8/widget/`: **653 PBW files**
- `id8/` subtree plus common library: **1,861 PBW files** in the extracted package

The previous 16-PBW common-widget count was only the first selected subset. It is superseded by this complete directory-level count. The 1,208 PBW figure previously reported for `id8/` remains a separate subtree count; adding the 653 common-library PBWs gives 1,861 in this artifact.

The downloaded artifact was unpacked and inspected locally. This report does not claim that every PBW has a complete semantic schema; the existing recursive protobuf-wire parser identifies strings and structure, but nested field semantics still require targeted decoding.

## Library composition

A filename-prefix census of the 653 common PBWs found:

| Family | Count |
|---|---:|
| `LT_State_*` | 86 |
| `LT_Table_*` | 78 |
| `LT_Button_*` | 124 |
| `LT_Label_*` | 40 |
| `LT_Tile_*` | 13 |
| `LT_StartmenuWidget_*` | 18 |
| `LT_List_*` | 7 |
| `LT_PreviewTable_*` | 24 |
| `LT_Slider*` | 9 |
| `LT_Titlebar*` | 6 |
| `LT_Bar_*` | 5 |
| `LT_TouchLabel_*` | 7 |
| `Import*` | 76 |
| `Basic*` | 18 |

These are filename families, not mutually exclusive semantic categories. The library also contains generic widgets, shared proxies, scene helpers and specialist application widgets. The 653 files should be treated as a reusable HMI component catalogue rather than a climate-specific asset set.

## Global shell and OAP application composition

The recovered `oap/ID8/application.xml` and `uiDescription.json` are now readable payloads, not merely LFS pointers.

Observed structure:

- XML root contains **9 containers**: 7 state containers, 1 logical container and 1 overlay container.
- The containers contain **17 layout groups** and **22 components**.
- Component types in this sample: 9 labels, 7 titles, 4 buttons, 1 bookmark and 1 preview.
- JSON declares `schemaVersion: 1.3.0` and repeats the same 9 container IDs with semantic names, component names, typed properties and row data.

This is a concrete XML/JSON pairing contract: XML carries container type, widget assignment, layout-group composition and component placement; JSON enriches the same IDs with semantic names, localized `StringId` references, typed rows/properties and component metadata.

The OAP file is the main-app update/release-notes UI sample, not the complete installed-app catalogue. Its widget references include `LT_State_Wide_List`, `LT_State_Overlay_Info`, `LT_State_Wide_Bar_Tiles`, `LT_State_ListTable`, `LT_ScrollLabel`, `LT_Tile_Label`, `LT_Label_Overlay_Waiting` and `LT_PreviewTable_Standard`. Do not generalize its nine containers to every ID8 app.

### Architectural implication

The app/screen composition is data-driven and layered:

1. OAP container/state chooses a shared state widget.
2. Layout groups define named regions such as Titlebar, List, Bar and ContentPreview.
3. Components are placed in those groups and joined by stable numeric IDs to JSON metadata.
4. PBW widgets supply reusable layout, behavior, focus, touch, animation and rendering contracts.
5. Imported PBW modules and shared resources supply lower-level behavior and visuals.

This provides a practical route to reconstructing native-looking screens: resolve the OAP state/layout graph first, then recursively resolve each widget's PBW imports, child composition, asset references and effect wiring.

## Shared HMI component contracts observed

### Start menu and widget tiles

The complete library contains `BasicStartmenuWidget`, `BasicStartmenuWidgetTitle`, `BasicStartmenuWidgetConfigOverlay`, `BasicTile`, `BasicToolbelt`, `StartmenuWidget_Pebble` and 18 `LT_StartmenuWidget_*` variants.

The `BasicStartmenuWidget` descriptor identifies a panel-based start-menu widget with a panel asset and composition. The specialised `LT_StartmenuWidget_*` variants expose application content through a common `eWidgetType_BasicStartmenuWidget` interface and shared `MenuWidgetBindings` / `ImportStartMenuWidgetBindings` imports. The variants include clock, media, telephony, My Modes, navigation map/position/roadbook/traffic, news, weather, snapshot, quick-lock and related tiles.

The `BasicTile` PBW has a structured composition (root field 7) and explicit asset, graphic, visibility, content, background and interaction-related parameter records. This is a key reusable primitive for studying tile geometry, artwork layering and touch/selection states. Exact nested field semantics and numeric geometry still need extraction.

### Toolbelt and menu navigation

The library includes `BasicToolbelt`, `LT_State_Toolbelt`, `LT_State_Toolbelt_8_2`, `LT_List_Toolbelt`, `LT_Button_ToolbeltShortcut`, `LT_Button_ToolbeltSystem`, `LT_Button_ToolbeltRecommendation`, `LT_Button_Toolbelt_8_2_*` and MenuDock families.

The state descriptors expose a distinct toolbelt state machine and composition, with focus/selection, visibility and animation-related inputs. The presence of separate legacy and `8_2` state/widget variants is evidence that versioned HMI composition is intentional; they must not be collapsed into one assumed universal layout.

### Input and focus controls

Recovered generic controls include:

- `DirectTouchButton`, `TileDirectTouchButton`
- `Checkbox`, `Radiobutton`, `OnOffSwitch`
- `Inputfield` and keyboard/key-background families
- `TouchFeedback`, `TouchAreaSeparators`, cursor and gesture-overlay helpers
- `ScrollBar`, `ScrollAreas`, `Progressbar`, `Slider`

The PBW descriptors contain dedicated focus, enabled/visible, pressed/checked, cursor, touch-intersection, scroll-direction/fade and child-focus interfaces. These are separate runtime states, not merely alternate static images. `DirectTouchButton` also carries a composition and imports; `Checkbox` and `Radiobutton` are distinct widget types with similar but separate contracts.

### Text, values and notification surfaces

The common library contains `Textflat`, `ValueList`, `LT_ValueList`, `LT_TextClasses`, `LT_IconClasses`, `NotificationElement`, `ErrorWidget` and `Tooltip`.

`NotificationElement` is a structured widget with child composition and additional value/animation records. `ErrorWidget` is currently only a 32-byte PBW descriptor with an external source-path reference; it is not enough to reconstruct its appearance. `Textflat` and `ValueList` provide distinct generic text/value interfaces. Text-class and icon-class registries should be decoded before inventing font sizes, weights or icon tint rules.

### Global shell surfaces

The full library also contains the previously decoded `StageBackground`, `PanelBackground`, `ShadowGraphic`, `TitlebarSharedProxy`, `StatusbarAreaSharedProxy`, `GraphicFrame`, `BasicFullscreen`, `BasicOverlay` and `BasicPopup`.

The architecture separates stage/background composition, panel surfaces, shadow artwork, title/status region proxies, overlay/popup composition and individual controls. This reinforces the earlier finding that the global shell is assembled from independently parameterized reusable layers.

## What this changes in the research model

The global ID8 HMI should now be modelled as four connected layers:

- **OAP application graph:** containers, states, layout groups, component IDs and semantic JSON metadata.
- **Shared widget library:** state/table/button/label/tile/list/slider and shell PBWs.
- **Visual resource graph:** assetDB, widgetasset, image/icon IDs, textures, meshes, materials, effects and shaders.
- **Runtime state and interaction:** focus, touch, visibility, opacity, selection, scrolling, animation and data bindings.

Climate remains a valuable visual specimen and source of control artwork, but its climate-specific service logic is not the organizing principle for this work.

## Evidence boundaries

Established:
- successful workflow and artifact identity;
- exact 653-PBW common-library count and 1,861 total PBWs in the extracted package;
- OAP XML/JSON structure, matching IDs and component/layout composition;
- presence and names of global widget families;
- representative parameter/import/composition strings decoded from key PBWs.

Not yet established:
- full protobuf schema and semantic interpretation of every nested field;
- exact global spacing, font metrics, colour values and all widget geometry;
- full navigation transition graph across all apps;
- complete assetDB/widgetasset joins for every shared PBW;
- live runtime binding and event sequence for every control;
- whether every file in the source filesystem inventory is represented in this selected artifact.

## Next investigations

1. Build a machine-readable inventory for all 653 PBWs: widget type, descriptor ID, root fields, imports, child names, parameter names, composition nodes, animation/effect references and source path.
2. Decode `BasicTile`, `BasicStartmenuWidget`, `BasicToolbelt`, `LT_State_Startmenu`, `LT_State_Toolbelt_8_2` and MenuDock as connected composition graphs.
3. Trace titlebar/statusbar proxy contracts into OAP state/container composition and shared slot bindings.
4. Decode `LT_TextClasses`, `LT_IconClasses`, `LT_Button_1Row`, `LT_Button_2Row`, `LT_Label` and the input widgets to recover the shared typography/control system.
5. Join shared PBW asset references to assetDB/widgetasset packages, then extract representative tile backgrounds, panel surfaces, separators, focus glows and control icons.
6. Recover animation/player and effect/material submessages for focus transitions, menu movement, tile scaling, opacity and background blur.
7. Update the provisional app design tokens only when values are directly supported by the OEM resources.

## Reproducibility

The artifact is available from workflow run 46757616093 for seven days from its creation. The extraction workflow and report are committed on `research/mgu22-resource-id-joins`; no files on `main` or the working application branch were modified.
