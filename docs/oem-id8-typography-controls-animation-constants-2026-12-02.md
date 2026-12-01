# ID8 shared typography, interaction controls and animation constants — 2026-12-02

## Scope

This pass targets the reusable text/icon classes, generic direct-touch controls and the global constant registry. The source is the successfully extracted package from workflow run 46757616093 (artifact 15546046770), especially `ivi/common/id8/widget/`.

## Typography and text-class contract

### Textflat is a widget family, not a font definition

`Textflat.pbw` exposes a content-preview text widget with:
- asset-backed background (`id8_textflat_contentpreview`);
- SizeX/SizeZ mapped to widget width/height;
- FadeoutLength and FadeoutOffset;
- Opacity.

It is a compact preview text surface. It does not by itself define font family, size or weight.

### ImportTextClass is the shared text interface

`ImportTextClass.pbw` defines a reusable text contract with:
- text content and text variant;
- max/min line counts;
- text alignment and cutting style;
- formatting and whitespace trimming;
- front offset and back-advance preservation;
- speed-lock behavior;
- cursor-line provider;
- clipping signal `isClipped`;
- external colour input and optional external-colour mode.

This establishes that truncation/cutting, line limits, alignment, formatting and clipping are first-class text-widget behavior, not merely drawing-time choices.

### Custom text-class bindings expose actual design tokens

`ImportCustomTextclass.pbw` imports the shared text interface and adds:
- `FontStyle`, `FontSize`, `LineHeight`, `BaseLineOffset`;
- `ShadowEnabled`;
- text colour and line-cursor/cut-fade adjustments.

The descriptor references shared constants `Global_FontSize_StandardSmall`, `Global_LineHeight_StandardSmall`, `Global_BaseLineOffset_StandardSmall` and `Global_LineCursorOffset_StandardSmall`. This is direct evidence that the typography system is tokenized and parameterized. The actual font family mapping and numeric font-size/line-height values are not in the imported interface descriptor and need to be joined to the text-class registry/font resources.

### Icon classes

`LT_IconClasses.pbw` defines `LT_IconClass_Standard` and `LT_IconClass_Regular`, with explicit `IconWidth` and `IconHeight` parameters. The standard class references `IconClass_Standard_Width` and `IconClass_Standard_Height`. Icon dimensions therefore belong to a reusable class contract, rather than being independently hard-coded in each app component.

`LT_TextClasses.pbw` exposes `eWidgetType_Text_WithIsCuttedTrigger`, `eWidgetType_Text` and an `IsCuttedChangeTrigger`. This is a class/trigger registry entry, not a complete list of all font styles. More text-class PBWs and font packages must be inventoried before declaring the typography catalogue complete.

## Direct-touch and selection controls

### DirectTouchButton

The generic `DirectTouchButton.pbw` supports:
- icon and graphic content;
- optional checkbox or on/off-switch selection type;
- Checked, IsEnabled, IsFocused and Opacity;
- background asset and background visibility;
- segments/active segments;
- shadow and blur pass;
- touch feedback and pressed state;
- checkbox alignment and a toggle-button color binding;
- list-entry interface/bindings.

It imports separate icon colour/text colour bindings and the TouchFeedback widget. The generic direct-touch button can therefore host multiple selection semantics; it is not synonymous with a simple momentary button.

### Checkbox and Radiobutton

These are separate widget types with parallel contracts:
- Checked;
- external colour;
- SizeX/SizeZ and widget width/height;
- IsEnabled and Opacity;
- ContainerActive and scroll-area fade/direction/inverse-transform parameters;
- their own asset IDs (`id8_checkicon` and `id8_radiobutton`).

Their separate descriptors and artwork paths should be preserved. The descriptors expose the checked/enabled states, but do not alone reveal the precise checked/unchecked visual frames; those require resolving the referenced asset packages.

### OnOffSwitch

The switch has Disabled, Checked, IsFocused, Enabled and Opacity inputs; width/height and icon-size constants; scroll-area parameters; a dedicated touch area; and swipe-left/swipe-right signals. This is a gesture-aware toggle, distinct from Checkbox and Radiobutton.

### TouchFeedback

The touch-feedback widget is a small explicit contract: Pressed, Visible, SizeX and SizeZ, with the shared cursor touch-feedback asset. It should be composed as a separate feedback layer, not baked into each button bitmap.

## Global constants registry decoded

`system_constants.pbconst` is a compact protobuf-like registry. The recovered entries include values and global names for:
- child sort ranks (Stage, Main, Splitscreen, PopUp, StatusBar, ToolBelt, FBM, Climate, MenuDock, Overlay, Curtain, BlitPass and FakeLayer);
- global shadow strength, offsets and blur kernel size;
- generic fade-in/fade-out timing;
- tablet/list/parallax/soft-scroll animation curve control points;
- soft-scroll duration for touch and ZBE;
- list-slot/content-preview/cursor fade-in start points;
- toolbelt and tablet animation-related constants;
- direct-touch text transparency and long-press visualization timing.

### Verified numeric examples

Values below are the raw registry values; milliseconds are inferred from the explicit `Duration`/animation naming, and normalized values are unitless unless otherwise specified.

| Constant | Value |
|---|---:|
| `ChildSortOrderRank_Stage` | 0 |
| `ChildSortOrderRank_Main` | 2 |
| `ChildSortOrderRank_StatusBar` | 9 |
| `ChildSortOrderRank_ToolBelt` | 11 |
| `ChildSortOrderRank_MenuDock` | 16 |
| `ChildSortOrderRank_Overlay` | 17 |
| `ChildSortOrderRank_Curtain` | 20 |
| `ChildSortOrderRank_BlitPass` | 100 |
| `ChildSortOrderRank_FakeLayer` | 1000 |
| `GlobalShadowStrength` | 2.0 |
| `GlobalShadowOffsetX` | -1.0 |
| `GlobalShadowOffsetZ` | 1.0 |
| `GlobalShadowBlurKernelSize` | 2.0 |
| `anim_fade_in` | 300 ms |
| `anim_fade_out` | 300 ms |
| `anim_fade_in_composition` | 900 ms |
| `TabletAnimation_Duration_SoftScrolling_Touch` | 500 ms |
| `TabletAnimation_Duration_SoftScrolling_ZBE` | 210 ms |
| `CameraControlAnimationDelay` | 5000 ms |
| `CameraControlAnimationDuration` | 1000 ms |
| `LonpPressVisualizationAnimationDuration` | 1700 ms |
| `LonpPressVisualizationDelay` | 0.15 (normalized) |

The two spelling anomalies `LonpPress...` are preserved as they appear in the source.

### Easing/control-point data

The registry stores curve points as pairs of float32 values, not just named presets. Examples:

- `TabletAnimation_AnimationCurve_Position_P1` = (0.07, 0.13)
- `TabletAnimation_AnimationCurve_Position_P2` = (0.23, 1.0)
- `Parallax_AnimationCurve_Position_P1` = (0.4, 0.0)
- `Parallax_AnimationCurve_Position_P2` = (0.6, 1.0)
- `TabletAnimation_AnimationCurve_SoftScrolling_P1` ≈ (0.59, 0.80)
- `TabletAnimation_AnimationCurve_SoftScrolling_P2` ≈ (0.65, 0.99)
- `ScrollAreaEnd_AnimationCurve_Position_P1` = (0.0, 0.57)
- `ScrollAreaEnd_AnimationCurve_Position_P2` ≈ (0.43, 1.0)

The names P1/P2 and paired float coordinates are consistent with cubic-bezier control points, but the consuming animation API and endpoint convention still need confirmation. Do not silently substitute CSS easing semantics until the runtime binding is verified.

### Layer ordering is explicit

The registry's child sort ranks establish a global depth-order vocabulary. For example, Stage=0, Main=2, StatusBar=9, ToolBelt=11, MenuDock=16, Overlay=17, Curtain=20, BlitPass=100 and FakeLayer=1000. These values are not screen coordinates; they are sort-order ranks and should be treated as compositing/order metadata.

## Practical design-system model update

The evidence now supports a more concrete ID8 design-system model:

1. **Typography tokens:** FontStyle, FontSize, LineHeight, BaseLineOffset, text colour, line count, alignment and cutting behavior.
2. **Icon tokens:** Standard/Regular icon classes and reusable dimensions.
3. **Control state contracts:** Enabled, Focused, Checked, Pressed, Visible, Opacity and ContainerActive are independent parameters.
4. **Gesture contracts:** switches and toolbelt expose swipe/pan/touch signals separately from visual state.
5. **Compositing tokens:** global child-sort ranks and shadow parameters.
6. **Motion tokens:** named durations, normalized start positions and paired curve points.

A faithful implementation should represent these as data-driven component contracts and shared token registries, rather than hardcoding one-off styling into individual screens.

## Remaining work

- Resolve the actual font resource files and map FontStyle identifiers to font families/weights.
- Inventory every `LT_TextClasses_*`, `LT_IconClass_*`, `ImportTextClass_*` and `ImportCustomTextclass_*` PBW variant.
- Join `Global_FontSize_StandardSmall` and other geometry/text tokens to all constants/variant registries and extract numeric values.
- Resolve checkbox/radio/switch/direct-touch asset IDs to source textures and material/shader wiring.
- Verify curve semantics and duration units against animation-player tracks and runtime behavior.
- Decode Selectionbar, Titlebar, Statusbar and MenuDock proxy composition as a connected shell graph.

## Reproducibility

Inspected files are from artifact 15546046770, workflow run 46757616093. The report is committed to `research/mgu22-resource-id-joins`; no main or application branch files were modified.
