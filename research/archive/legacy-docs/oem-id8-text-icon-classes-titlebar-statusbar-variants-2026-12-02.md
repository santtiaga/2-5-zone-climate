# ID8 text/icon classes and contextual Titlebar/Statusbar variants — 2026-12-02

## Scope

Follow-up to the navigation shell pass. This report catalogues shared typography/icon class abstractions and several contextual Titlebar/Statusbar widgets in the recovered 653-PBW common library. Evidence is based on PBW type names, import/composition tokens, parameter bindings and asset references. It does not claim that the corresponding font files, numeric metrics or all visual payloads were included in the extraction artifact.

## 1. Icon classes are semantic size/layout profiles

`LT_IconClasses.pbw` defines a family of named icon-class wrappers, most of which inherit or compose `LT_IconClass_Regular`. The recovered names are:

- `LT_IconClass_Standard`
- `LT_IconClass_Regular`
- `LT_IconClass_Slider`
- `LT_IconClass_Status`
- `LT_IconClass_Checkbox`
- `LT_IconClass_OnOffSwitch`
- `LT_IconClass_Radiobutton`
- `LT_IconClass_Inline`
- `LT_IconClass_Large`
- `LT_IconClass_Speller_Round`
- `LT_IconClass_Speller_Round_Preview`
- `LT_IconClass_Speller_Keyboard`
- `LT_IconClass_Speller_Input`
- `LT_IconClass_Following_Icon_Box`
- `LT_IconClass_App_Matrix`
- `LT_IconClass_Nav_AdditionalInfo`
- `LT_IconClass_Nav_ChargingType`
- `LT_IconClass_ID8_2_Large`
- `LT_IconClass_Speedlock`
- `LT_IconClass_Dynamic`

Each named profile binds `IconWidth` and `IconHeight` to a matching symbolic dimension token. The Dynamic class uses Standard width/height tokens as defaults but also exposes direct icon-size behaviour. The Speedlock profile additionally references preferred-size override and line-height inputs, and has margins around the icon. The base class contains graphic/asset and checked-state wiring, external colour, shadow and layout bindings.

This shows that icon sizing is not a single universal constant: it is selected by semantic role (status, slider, checkbox, switch, navigation, speller, app matrix, etc.). Numeric dimensions remain unresolved because the referenced global dimension tokens are not defined in the extracted PBW itself.

## 2. Text classes expose clipping as a first-class signal

`LT_TextClasses.pbw` declares two related widget contracts:
- `eWidgetType_Text_WithIsCuttedTrigger` wrapping `eWidgetType_Text`;
- `eWidgetType_ColorText_WithIsCuttedTrigger` wrapping `eWidgetType_ColorText`.

Both expose an `IsCuttedChangeTrigger`. This is a useful architectural detail: text truncation/clipping is observable by the parent widget as a state change, rather than being only a rendering-side visual effect.

`ImportTextClass.pbw` exposes the general text interface:
- content and variant: `Text`, `TextVariant`;
- line constraints: `MaxLines`, `MinLines`;
- layout: `TextAlignment`;
- truncation: `CuttingStyle`, `TrimSpace`, `SkipFrontOffset`, `KeepBackAdvance`;
- formatting and input: `Format`, `CuttingSpeedlockEnabled`, `CursorLineProvider`;
- style inputs: `FontSize`, `FontStyle`, `LineHeight`, `BaseLineOffset`;
- scrolling/clipping: scroll-area direction/fade/inverse-world-transform and an `isClipped` signal.

The interface also exposes the corresponding bindings for opacity and these style/layout values. This supports a reusable text-class layer where app widgets provide content and constraints while the shared class controls typography and truncation behaviour.

`ImportCustomTextclass.pbw` contains a concrete small-list-info style: it uses a `Text_WithIsCuttedTrigger`, a colour class, line-cursor offset and cut-fade end adjustment. It binds the four StandardSmall tokens (`Global_FontSize_StandardSmall`, `Global_LineHeight_StandardSmall`, `Global_BaseLineOffset_StandardSmall`, `Global_LineCursorOffset_StandardSmall`). It also contains a separate touchable-text/input subwidget path and enabled/focused/active colour-state variants for a Dtb icon text class.

Important boundary: these StandardSmall tokens are references, not numeric definitions. They do not appear in the extracted `system_constants.pbconst`; no actual font family, font weight, font size or line-height number can be stated from this evidence.

## 3. Titlebar has multiple specialised compositions

The common library contains distinct Titlebar variants rather than one monolithic title widget.

### Assistant
`LT_Titlebar_Assistant.pbw` extends the regular titlebar with a graphic asset, a dedicated graphic/text layout and geometry tokens for provider width/height, graphic-to-border vertical margin, left margin and horizontal spacing. The graphic is independently visible.

### Provider
`LT_Titlebar_Provider.pbw` is a provider-logo composition. It exposes a `ProviderLogo` asset and visibility, with separate provider width/height and top/border margins.

### Text plus provider logo
`LT_Titlebar_WithProviderLogo.pbw` extends the regular titlebar with independent text and graphic visibility, a provider graphic size, text maximum width, horizontal spacing and a dedicated titlebar layout. This is a responsive two-content composition, not simply a logo baked into the title image.

### PIN input
`LT_Titlebar_PinInput.pbw` composes a title label, PIN text field, PIN background, caret and insertion-caret import. It exposes input focus IDs, caret animation, empty-state, text-widget size, input-field horizontal/vertical size and multiple geometry tokens. Its background asset resolves symbolically to `deliveries/speller/id8_speller_inputfield`. The asset payload itself is not in this extracted artifact.

### Speller
`LT_Titlebar_Speller.pbw` is a much richer input-oriented titlebar. It combines title text, left/right input text fields, proposal text, caret, result title, arrow, input-field/proposal backgrounds and backspace/clear touch buttons. It has explicit input-modality/focus state, field visibility, preferred-width scripts and tokens for button/input dimensions, spacing, caret, result title and input-field margins. The component is a composite input surface with titlebar placement, not a simple heading.

## 4. Statusbar information element is a stateful composite

`LT_TouchLabel_Statusbar_Info.pbw` composes:
- a notification counter (`NotificationElement`);
- icon with `LT_IconClass_Status`;
- optional `GraphicFrame` graphic;
- primary text with `LT_TextClass_Status`;
- optional small text with `LT_TextClass_Status_Time_Format`;
- `TouchFeedback`.

The content parts have separate visibility bindings: notification, icon, graphic, text and small text. A `ShowAsProjectedMode` input participates in the visibility/selection logic. The layout has separate notification-size, notification, icon/graphic, text and small-text regions. Geometry uses status icon dimensions, graphic width/height, text horizontal margins, vertical spacing and maximum text width. This makes the statusbar info item a data-driven multi-content component whose layout can adapt to which content is present.

`LT_TouchLabel_Statusbar_Time.pbw` composes time and optional period text with distinct time/period text classes, touch feedback, a time size policy, LHD/menu-left input and its own horizontal/vertical margins. This is a separate time widget, not part of the generic info item.

## 5. Design-system implications

The source supports several reusable ID8 HMI rules:
1. **Semantic classes over raw dimensions:** icon classes and text classes encode role-specific sizing/layout contracts.
2. **Content visibility is compositional:** titlebar logo/text, status icon/graphic/text/small-text and notification counter can be independently present.
3. **Truncation is observable:** clipping/cutting has explicit trigger/signal paths that parents can consume.
4. **Input widgets reuse titlebar space:** PIN and speller variants reuse the titlebar region but add focus IDs, caret, input modality and touch controls.
5. **Typography is tokenised:** text widgets reference FontStyle/FontSize/LineHeight/BaseLineOffset rather than embedding obvious literal metrics in every widget.
6. **Icon geometry is role-specific:** status, slider, checkbox, switch, navigation, app-matrix and speller classes use separate width/height token families.

## Confidence and gaps

- **High confidence:** class names, widget types, parameters, imports, independent visibility/focus states, symbolic asset paths and layout dependencies explicitly present in the PBWs.
- **Medium confidence:** inferred design intent of each specialised variant based on its composition graph and token names.
- **Unresolved:** actual font files/families/weights, numeric font and icon dimensions, global text/geometry token values, exact colour channel order and the actual PIN inputfield asset pixels.

## Next steps

1. Recover the general font/typography registry or asset package that defines StandardSmall and other global text metrics.
2. Extract all icon-class dimension tokens from the complete registry set and build a role-to-size table.
3. Retrieve the referenced provider, speller and statusbar graphic assets and compare their original textures/materials.
4. Trace the titlebar variant selection conditions from app state/proxy inputs and determine which applications instantiate each variant.
5. Add a machine-readable text/icon class catalogue to the research tooling, with unresolved tokens kept explicit rather than guessed.
