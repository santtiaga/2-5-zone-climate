# ID8 DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch and TouchFeedback — 2026-12-02

## Scope and evidence

This pass inspects the five base control PBWs and their common list-button wrappers in the recovered 653-PBW common library. It also checks the global asset path inventory to determine whether the referenced RAMSES visual payloads were actually included in the current artifact.

Inspected PBWs:
- `DirectTouchButton.pbw`
- `Checkbox.pbw`
- `Radiobutton.pbw`
- `OnOffSwitch.pbw`
- `TouchFeedback.pbw`
- `LT_Button_Checkbox.pbw`
- `LT_Button_Radiobutton.pbw`
- `LT_Button_OnOffSwitch.pbw`

Evidence level:
- PBW widget types, parameter names, explicit default values, composition children, signal names and symbolic asset paths are directly observed.
- Exact event dispatch semantics, rendering appearance, gesture thresholds and animation timing are not established by these base PBWs alone.

## 1. DirectTouchButton is a composite interaction host

Root widget type: `eWidgetType_DirectTouchButton_Basic`.

Its composition graph contains independently named children:
- `Icon`, using `LT_IconClass_Standard`;
- `Graphic`;
- `Checkbox`, using `LT_IconClass_Checkbox` and an `eWidgetType_Checkbox` child;
- `OnOffSwitch`, using `LT_IconClass_OnOffSwitch` and an `eWidgetType_OnOffSwitch` child;
- `Icon_BG`, an asset child referencing `deliveries/directtouch/id8_direct_touch_button`;
- `TouchFeedback`, using `eWidgetType_TouchFeedback`;
- `Shadow`, using `eWidgetType_ShadowArea`;
- `Icon_BG_RR_NoTouch`, a rectangle/background path used by the right-rear no-touch presentation.

The control exposes the following state/appearance inputs:
- `IsEnabled`, `IsFocused`, `Opacity`;
- `SizeX`, `SizeZ`;
- `eParam_BGVisible`;
- `Segments`, `SegmentsActive`;
- `Shadow`, `isToggleButton`, `ToggleButtonColor`;
- `CheckboxAlignment`, `ShowRRNoTouchIconBG`, `OverrideVisibility_NoTouch`.

It imports `ImportToggleButtonColorBindings`, `ImportTextClass_Color_Dtb_Icon` and `ImportTextClass_ColorAsExternal_Dtb_Icon`. The PBW also exposes list-entry interfaces/bindings.

This is strong evidence that DirectTouchButton is a reusable host for multiple content/control modes rather than a single bitmap button. The optional checkbox and switch are children of the same host; the toggle colour binding is a separate import. A faithful implementation should model these as composable layers/states rather than flattening them into one static image.

## 2. Checkbox and Radiobutton share a state contract but not artwork

### Checkbox

Root type: `eWidgetType_Checkbox`; asset child `checkbox` uses:
`deliveries/checkicon/id8_checkicon`.

Inputs:
- `Checked`;
- `ExternalColor`;
- `SizeX`, `SizeZ`;
- `IsEnabled`;
- `Opacity`;
- `ContainerActive`;
- scroll-area fade, direction and inverse-world-transformation inputs.

The widget exposes width/height through `eParam_WidgetWidth` and `eParam_WidgetHeight`. Its colour input is explicitly named `ExternalColor`, mapped through the widget colour parameter. This means checkbox colour can be supplied by the containing component rather than being entirely fixed in the checkbox asset.

### Radiobutton

Root type: `eWidgetType_Radiobutton`; asset child `radioButton` uses:
`deliveries/radiobutton/id8_radiobutton`.

It exposes the same high-level contract as Checkbox: Checked, ExternalColor, SizeX/Z, IsEnabled, Opacity, ContainerActive and scroll-area fade/direction/inverse-transform inputs. The separate asset path confirms that checkbox and radiobutton are distinct visual resources even though their interaction/state interfaces are closely aligned.

The PBW establishes a boolean selected-state interface but does not establish group exclusivity or radio-group policy. That policy belongs to the parent list/application logic and must not be inferred from the primitive alone.

## 3. OnOffSwitch is a gesture-aware stateful control

Root type: `eWidgetType_OnOffSwitch`.

Composition:
- `touch_area` as an `eWidgetType_Empty` interaction region;
- `onoffswitch` as an asset child referencing `deliveries/OnOffSwitch/id8_onoffswitch`.

Inputs and defaults recovered from the PBW:
- `Checked`: default false;
- `eParam_Enabled`: default true;
- `eParam_Focused`: default true in this base descriptor;
- `eParam_Opacity`: default 1.0;
- `Disabled`: animation/state input with a 200 ms value and 1.0 float endpoint in its nested animation data;
- `SizeX` / `SizeZ`: symbolic icon width/height tokens `Button_OnOffSwitch_Icon_Width` and `Button_OnOffSwitch_Icon_Height`, each with a small local integer default/scale value of 4;
- scroll-area fade/direction/inverse-transform inputs.

The layout includes separate icon and touch-area width/height tokens:
- `Button_OnOffSwitch_Icon_Width`;
- `Button_OnOffSwitch_Icon_Height`;
- `Button_OnOffSwitch_Touch_Width`;
- `Button_OnOffSwitch_Touch_Height`;
- `Button_OnOffSwitch_Widget_Width`;
- `Button_OnOffSwitch_Widget_Height`.

This distinction is important: the hit area is not necessarily the same size as the visible switch graphic.

The control publishes `SwipeLeft` and `SwipeRight` signal paths, backed by touch-input gesture state and drag-offset inputs. The PBW also exposes a separate `touch_area` child. This proves gesture support is part of the native switch contract, but the precise gesture threshold, direction-to-value mapping and timing still need the parent wrapper or runtime trace.

## 4. TouchFeedback is a reusable pressed-state visual layer

Root type: `eWidgetType_TouchFeedback`.

The asset reference is:
`deliveries/cursor/id8_Touch_Feedback`.

Inputs:
- `eParam_Pressed`;
- `eParam_Visible`;
- `SizeX` / `SizeZ`, mapped to widget width/height.

The visible state is driven from the pressed state in the base descriptor. It is not a standalone button: it is a visual feedback layer embedded by controls such as DirectTouchButton and other touch labels. Its geometry is supplied by the parent, allowing the same feedback primitive to be reused at different sizes.

The name/path suggests a shared cursor-family visual asset, but the actual effect appearance and animation must be inspected from the referenced scene/effect payload before documenting its shape or duration.

## 5. Parent list wrappers show how controls enter the UI

### LT_Button_Checkbox

The list wrapper is based on `LT_CheckBox_1Row`. It is a list-entry composition around the Checkbox primitive, not a second checkbox renderer.

### LT_Button_Radiobutton

The list wrapper is based on `LT_RadioButton_1Row`. It provides a separate parent-level radio-list entry composition.

### LT_Button_OnOffSwitch

The list wrapper combines:
- optional Icon using `LT_IconClass_Standard`;
- optional Graphic;
- external-colour text import;
- `OnOffSwitch` child;
- primary text class `LT_TextClass_List_Primary`;
- swipe-left/right signals;
- scroll-area content animation imports;
- click handling and button speedlock imports;
- list-entry bindings.

It exposes `Checked` and `Text` as parent-level selected/text inputs, plus max-lines and indentation. This wrapper shows how the primitive switch is integrated into a full row with text and optional icon/graphic, while keeping the switch gesture interface available to the row.

## 6. Asset availability audit: paths exist, payloads are not yet in this artifact

The full `id8/widgetasset-all-paths.txt` inventory confirms the following resource packages exist in the source tree:
- `deliveries/directtouch/id8_direct_touch_button`;
- `deliveries/checkicon/id8_checkicon`;
- `deliveries/radiobutton/id8_radiobutton`;
- `deliveries/OnOffSwitch/id8_onoffswitch`;
- `deliveries/cursor/id8_Touch_Feedback`;
- `deliveries/cursor/id8_cursor_menudock_cursorline`;
- `deliveries/panel/id8_panel_selectionbar`;
- `deliveries/speller/id8_speller_inputfield`.

However, the current extracted artifact includes only the global path inventory for these directories; their `scene.pbx`, `bitmaps.res`, `meshes.res` and `effects.res` payloads are not present under the corresponding package directories. Therefore no artwork pixels, mesh coordinates, material links or shader equations are claimed for these controls in this report.

The extraction workflow has now been expanded to pull and package these exact asset directories on its next run. This change is committed separately; the new workflow artifact must be checked before saying that their binary payloads have been recovered.

## 7. Implementation model supported by the evidence

A source-faithful component model should keep these layers distinct:

1. **Control state:** checked, enabled, focused, opacity, pressed and container-active.
2. **Visual asset:** checkbox/radio/switch/button artwork and external colour input.
3. **Hit region:** especially the independently sized OnOffSwitch touch area.
4. **Feedback:** TouchFeedback pressed/visible layer.
5. **Composition:** parent row/list wrapper, icon/graphic/text and list-entry bindings.
6. **Gesture/event contract:** SwipeLeft/SwipeRight signals and touch drag state.

Do not infer that every visual state is a separate bitmap. The base PBWs show parameter-driven state and shared imports; the actual scene/shader data is needed to decide which states are texture swaps, material parameters, geometry changes or animation tracks.

## Confidence boundaries

- **High confidence:** widget types, child composition, parameter names, explicit defaults noted above, symbolic asset paths, wrapper composition and signal names.
- **Medium confidence:** architectural interpretation of DirectTouchButton as a reusable control host and TouchFeedback as a parent-sized pressed-state layer.
- **Unresolved:** exact artwork, mesh geometry, shaders/materials, state-transition durations for Checkbox/Radiobutton/TouchFeedback, swipe thresholds/mapping and parent-level radio-group semantics.

## Next steps

1. Inspect the next workflow artifact and verify all eight selected widgetasset directories contain complete files and SHA-256 manifests.
2. Decode each `scene.pbx` and join mesh/effect IDs to `meshes.res`, `effects.res`, bitmap IDs and low-level texture hashes.
3. Export the original control bitmaps and create a contact sheet grouped by control/state.
4. Extract all OnOffSwitch animation tracks and identify whether Disabled/Checked/Focused are animated by material, mesh or texture changes.
5. Compare DirectTouchButton wrappers (Checkbox, Radiobutton, OnOffSwitch, segmented/toggle variants) to document which layers and signals are shared versus specialised.
