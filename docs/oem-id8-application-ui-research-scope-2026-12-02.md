# MGU22 application UI research scope — 2026-12-02

## Scope correction

The reconstruction target is the **visual system inside applications**, not the Start Menu / launcher experience. Start Menu tiles, the tablet launcher, Toolbelt, MenuDock and their card-focused visual language are out of scope as design references for app screens. Existing extraction results for those resources remain in the repository as evidence, but must not be used to define application-page styling.

Climate is a useful source of OEM graphics, shaders and component examples. It is not the scope boundary and must not be assumed to represent every app screen.

## Target surface

Research the application-level MGU22 UI as a reusable design system:

1. **Application page composition** — page headers, content regions, background/surface hierarchy, separators, margins, columns, row heights, scrolling and page-to-page transitions.
2. **Settings and list rows** — one-/two-row entries, primary/secondary labels, value labels, trailing controls, icons, selection and focus states.
3. **Interactive controls** — DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, Slider/SliderBar, Dropdown, ValueList, InputField and colour selectors.
4. **Typography** — role-based text classes, font styles, sizes, line heights, baselines, truncation, alignment and semantic colours.
5. **Application navigation** — in-app tabs, selection bars, title/header patterns, back navigation, popups and overlays where they belong to an app rather than the launcher.
6. **Visual resources** — original icon textures, panel/background assets, control meshes, masks, materials, effects and shaders.
7. **Interaction and motion** — focus/pressed/checked/disabled/selected states, scroll feedback, slider response, popup transitions, easing and durations.

## Evidence already present in the extracted filesystem inventory

The recovered ivi/widget-all-paths.txt is not limited to launcher widgets. It lists a broad application widget library, including:

- Generic row/list families: LT_Button_1Row, LT_Button_2Row, LT_Button_ValueList, LT_Button_Dropdown, LT_Button_InputField, LT_List_Regular, LT_State_ListTable.
- Settings/control families: LT_Button_Checkbox, LT_Button_Radiobutton, LT_Button_OnOffSwitch, LT_Slider, LT_SliderBar, LT_Slider_ColorSelection, LT_Button_SeatSetting.
- App/page families: LT_State_SeatSettings, LT_Table_SeatSettings, LT_State_ClimateMenu_8_2, LT_Table_Climate_8_2_Automatic, LT_Table_Climate_8_2_Manual, LT_Table_Equalizer, LT_Table_Efficiency, LT_Table_EnergyFlow, LT_Table_Browser, LT_Table_AlexaPlayer, LT_Table_MediaPlayer.
- In-app overlays and selection: LT_State_Popup_Dropdown, LT_State_Popup_Selectionbar, LT_State_SmallPopup, LT_State_ColorPopup, LT_State_PositionPopup, LT_State_Overlay_Info.

This inventory is a path census, not proof that all corresponding PBW payloads are currently present in the decoded artifact. The next extraction pass must explicitly select app-level widgets and their dependencies rather than expanding launcher packages.

## Existing reusable evidence

The research branch already contains useful app-component evidence:
- PBW contracts for DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch and TouchFeedback.
- Text classes and role-specific icon classes.
- Native control scene/material/mesh topology and 20 decoded texture inputs across the selected control packages.
- Climate production PBA/PBW chains and original climate graphics/shaders as a detailed app case study.
- Shared typography, animation and colour registry findings.

These findings are reusable only at the level supported by their source contracts. Launcher-only tile and tablet compositions must remain separately classified.

## Next research sequence

1. Recover and inspect generic app page/list/table PBWs: LT_State_ListTable, LT_Table_*, LT_List_Regular, LT_Button_1Row, LT_Button_2Row, LT_Button_ValueList, LT_Button_Dropdown.
2. Recover settings-page exemplars, starting with LT_State_SeatSettings / LT_Table_SeatSettings and the non-climate LT_Table_Equalizer or LT_Table_Efficiency.
3. Trace each app-level PBW through imports, composition nodes, animation tracks and referenced assets. Record which properties are common and which are app-specific.
4. Compare the same generic row/control across at least two applications to distinguish the global app design system from local screen styling.
5. Decode the relevant panel/background and control assets only after their parent app-level PBWs identify the actual references.

## Interpretation rules

- Do not infer the app-page design language from Start Menu tiles or launcher panels.
- Do not call a generic widget contract a complete screen reconstruction.
- Distinguish shared component defaults, app-authored overrides and runtime values.
- Treat path inventories as evidence of presence/reference only; verify payload bytes and hashes before claiming recovery.
- Preserve exact source names and unknowns. Do not invent numeric dimensions, font metrics or animation semantics.
