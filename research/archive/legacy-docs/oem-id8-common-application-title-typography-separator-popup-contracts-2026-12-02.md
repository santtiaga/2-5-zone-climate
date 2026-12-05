# MGU22 shared application title, typography, separator and popup contracts — 2026-12-02

## Scope and evidence

This pass follows only internal application pages and their shared list/title/popup controls. Start Menu tiles, MenuDock, Toolbelt and launcher panels are excluded as visual-style evidence.

Sources inspected:
- 653-file common ID8 widget library, with direct recursive inspection of `LT_Titlebar`, titlebar variants, `ImportTextClass`, `ImportCustomTextclass`, `LT_Label_Popup_Header`, `LT_State_SmallPopup`, `BasicPopup`, `eWidgetType_Stripline`, `LT_StripLine_Regular`, `LT_State_ListTable` and related list widgets.
- 403 unique application PBA payloads, previously fingerprinted from 411 physical archive files.
- SeatBMW PBX scene, bitmap ID sidecar and the newly decoded texture/mipmap images.

The decoder is structural and preserves unknown protobuf fields. No undocumented protobuf field IDs are assigned semantic meanings.

## 1. Application titlebar is a shared page component

The regular application title widget is `LT_Titlebar_Regular` (from `LT_Titlebar.pbw`). It composes one `LT_TextClass_Title` child, exposes the text through `eParam_Text`, and uses separate horizontal and vertical text layouts.

Four independent titlebar spacing tokens are connected to the text layout:
- `Titlebar_HoriMargin_BorderToText`
- `Titlebar_HoriMargin_TextToBorder`
- `Titlebar_VertMargin_TopToText`
- `Titlebar_VertMargin_TextToBottom`

The PBA census contains 180 `LT_Titlebar_Regular` component instances across 403 unique PBA payloads. It occurs in 70/91 `LT_State_ListTable` pages, 28/39 `LT_State_Regular_ContentHidden` pages and 11/13 `LT_State_MediaPlayer` pages. It is also used by the Equalizer and SeatSettings parent PBAs. This gives direct evidence that the regular title treatment is shared across multiple application page archetypes rather than belonging only to one app.

Titlebar variants are compositions rather than unrelated typographic systems:
- `LT_Titlebar_Assistant` wraps `LT_Titlebar_Regular`, adds a graphic/assistant provider asset and applies independent graphic/text spacing and provider-size tokens.
- `LT_Titlebar_WithProviderLogo` also wraps the regular titlebar and adds graphic/text visibility switches, provider sizing, text maximum width and horizontal spacing.
- `LT_Titlebar_Provider` is a provider-logo-only layout, with its own border, top margin, width and height tokens.
- `LT_Titlebar_PinInput` independently uses the same `LT_TextClass_Title` and the regular titlebar edge-margin tokens.

Therefore, the normal app page title is the reusable baseline; provider/assistant/PinInput variants add or constrain a graphic/text region.

## 2. Text is a parameterized contract, not just a font-size choice

`ImportTextClass.pbw` defines a reusable text-class interface. In addition to text content, its public contract includes:
- `eParam_FontSize`, `eParam_FontStyle`, `eParam_LineHeight`, `eParam_BaseLineOffset`;
- `eParam_TextVariant`, `eParam_MaxLines`, `eParam_MinLines`;
- `eParam_TextAlignment`, `eParam_Opacity`;
- `eParam_CuttingStyle`, `eParam_Format`;
- scroll-area direction/fade/inverse-transform inputs;
- whitespace trimming, front offset, back advance and speedlock-aware cutting.

This is evidence that typography, layout, truncation and scrolling behaviour are exposed as separate parameters. A text class is therefore a semantic/behavioural widget contract, not simply a chosen point size.

`ImportCustomTextclass.pbw` gives a concrete text-class implementation example:
- It instantiates `eWidgetType_Text_WithIsCuttedTrigger`.
- Its small list-info style takes `Global_FontSize_StandardSmall`, `Global_LineHeight_StandardSmall`, `Global_BaseLineOffset_StandardSmall` and `Global_LineCursorOffset_StandardSmall` as separate token inputs.
- It exposes a dedicated color binding and supports externally supplied color.
- It includes a separate shadow child and scroll-label focus-reset wiring.
- The text's cut/clipped state is surfaced through the `IsCuttedTrigger` signal path.

The exact numeric font sizes, font family, line metrics and semantic meaning of the font-style enum are not resolved by these PBWs. The important supported conclusion is that BMW's app text system differentiates semantic text classes and passes their layout values through tokens.

## 3. Popup header and popup container are separate layers

`LT_Label_Popup_Header.pbw` is the popup header content:
- `TextPrimary` uses `LT_TextClass_List_Primary`;
- `TextSecondary` uses `LT_TextClass_List_Secondary`;
- primary and secondary text have separate visibility, min/max-line and empty-text handling;
- the header has an independent `eWidgetType_Stripline` child;
- `eParam_TouchSeparatorVisible` is a separate control from text visibility.

Thus a popup header is not a single title label: it supports a two-level text hierarchy and an optional visual separator.

`LT_State_SmallPopup.pbw` supplies the content state:
- separate `ListStatic` (`LT_List_Regular_Popup_WithoutScrollbar`) and `List` (`LT_List_Regular_Popup`) children;
- separate top/bottom dynamic fade tokens for the scrolling list;
- popup minimum and maximum height tokens;
- imports for `PopupGlowExtension` and popup cursor-offset handling.

Its parent `BasicPopup.pbw` supplies the overlay/panel interaction layer:
- background overlay visibility and content visibility are separate state inputs;
- popup positioning and panel size policy are separate;
- panel type is the `popup` variant and its corner-size input is tokenized as `Global_PopupOverlay_Panel_CornerSizeZ`;
- tablet focus, cursor shadow, content preferred size and left-arrow geometry are separate;
- background overlay, tablet, arrow, cursor, shadow, foreground/background dynamic render passes and tablet popup animations are imported separately.

The resulting model is a distinct popup container plus an inner header/list content composition. It should not be recreated as a normal list row that simply grows downwards. This conclusion applies to the observed SmallPopup/BasicPopup family; other overlay and dialog families have their own root widget types.

## 4. Standard list separator is an asset-backed widget

`LT_StripLine_Regular.pbw` is a compact app-facing wrapper around `eWidgetType_Stripline`. It sets:
- `eParam_TouchSeparatorVisible` default false;
- independent `List_StriplineTopMargin` and `List_StriplineBottomMargin` tokens.

The underlying `eWidgetType_Stripline.pbw`:
- instantiates `eWidgetType_StriplineAsset`;
- exposes direction, stripline width/height and widget-width/height inputs;
- uses `Global_StriplineHeight` and `Global_TouchAreaSeparatorMargin`;
- contains a separate `Asset_shadowPass` scene branch;
- has its own layout for the stripline asset and separate top/bottom margins.

This supports a specific distinction: the thin visual line between list entries is an asset/widget rendered separator with independent margin and height controls, not evidence for a generic one-pixel CSS border. The separate `TouchAreaSeparators.pbw` is a different widget type and should not be conflated with this regular list stripline.

## 5. Application page composition stays modular

The previously examined `LT_State_ListTable` has sibling regions for static header, list, map preview and right-aligned content preview, each with independent width/height constraints. The titlebar is a distinct component instance in its parent PBA. The application composition therefore has at least three independent levels:
1. page header/title;
2. list/content/preview regions;
3. row/header/separator components inside those regions.

The MediaPlayer and SeatSettings research shows specialized apps retain the same principle while substituting domain-specific children (media metadata/video or seat artwork/highlight zones).

## 6. SeatGrafix visual asset chain — exact node-to-texture joins

The SeatBMW `scene.pbx` gives direct node-to-shader-to-texture bindings. The seven independent highlight surfaces map as follows:

| Scene highlight node | Custom shader | Bitmap resource |
|---|---|---|
| `HL_Seat_OverShape` | `WI_HwShader61SG` | `WI_Texture2d46_bitmap` |
| `HL_SeatCushion_OverShape` | `WI_HwShader62SG` | `WI_Texture2d47_bitmap` |
| `HL_Backrest_OverShape` | `WI_HwShader63SG` | `WI_Texture2d48_bitmap` |
| `HL_BackrestWidth_OverShape` | `WI_HwShader64SG` | `WI_Texture2d49_bitmap` |
| `HL_Headrest_OverShape` | `WI_HwShader65SG` | `WI_Texture2d50_bitmap` |
| `HL_Lumbar_OverShape` | `WI_HwShader66SG` | `WI_Texture2d51_bitmap` |
| `HL_BackrestTilt_OverShape` | `WI_HwShader67SG` | `WI_Texture2d52_bitmap` |

The base seat image uses `__ALA___WITex_Seat_Rendering_bitmap`. Its alternate rendering texture is `__ALA___WITex_Seat_Rendering1_bitmap`. The two shadow resources are `WITex_Seat_Shadow_bitmap` and `WITex_Seat_Shadow1_bitmap`. The Rueko massage overlay uses its own `WI_HwShader69SG` node and the two `WI_Texture2d68_bitmap` / `WI_Texture2d69_bitmap` samplers.

The material resource `Mat_Seat_Shadow` uses `tex0` and multiplies sampled alpha by opacity. `Mat_Seat_Overlay_Seat` uses `tex0` and `tex1`, mixes the sampled RGBA values with a `blend` uniform, then applies opacity to alpha. This describes the two recovered shared material programs; it does not claim that the custom HW highlight shaders use those exact fragment equations.

All 13 SeatBMW bitmap payloads are now decoded as RGBA8 when mip levels are accounted for. Payload header length is per-record (49, 81 or 85 bytes), not fixed at 49. Nine images carry complete mip chains and four are single-level. The previous report's provisional “unknown pixel format” interpretation is superseded.

The reproducible decoder is `tools/decode_ramses_27_mipmap_bitmaps.py`, tested by `tests/test_ramses_27_mipmap_bitmaps.py`. The test is included in `.github/workflows/tests.yml`. The full texture manifest and all mip exports are preserved in the generated SeatGrafix mipmap archive supplied alongside this research.

## Findings suitable for an application reconstruction

- Use `LT_TextClass_Title` as the root page-title role; do not substitute an ordinary list-primary label.
- Model margins as four independent titlebar tokens. Do not assume symmetrical left/right or top/bottom values.
- Keep primary and secondary labels as separate semantic text classes with independent visibility and line-count constraints.
- Draw list separators as a reusable stripline widget/asset, with independent top/bottom margins.
- Treat dropdowns and small popups as separate overlay/page states with their own background, focus, cursor and height behaviour.
- For SeatSettings, use the exact seven highlight-to-bitmap joins rather than recreating highlights with generic solid polygons.

## Limits

No runtime HMI screenshot was used. Exact pixel values for the font classes and titlebar margins remain unresolved because this extracted common-widget PBW set exposes named token references but not their final resolved theme values. The `system_colorregistry.pbc` available here contains only a small base set of named colors and is not sufficient to infer the complete application palette. The custom `WI_HwShader61SG`–`WI_HwShader67SG` source programs are not present in the two decoded SeatBMW material programs. All unknowns remain explicitly open rather than guessed.
