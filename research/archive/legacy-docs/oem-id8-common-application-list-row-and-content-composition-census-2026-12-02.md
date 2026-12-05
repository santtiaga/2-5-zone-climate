# MGU22 shared application list, row and content composition census — 2026-12-02

## Scope and method

This report measures common application widgets across the recovered applet PBA corpus. Start Menu and tile-style page roots are explicitly excluded from the app visual-style counts. The common PBW library itself does contain separate launcher/list variants; those are not used as evidence for application pages here.

The PBA corpus contains 403 unique payloads in the inspected `applet/all` tree and 61 distinct root-state types. Counts below are direct component-child instances in those PBAs, not estimated runtime frequencies or counts of simultaneously visible screens. The source protobuf reader preserves unknown field IDs and does not infer a complete private schema.

## 1. Component census: internal app pages are predominantly list + preview compositions

Selected direct component-instance counts (excluding `LT_State_Wide_Bar_Tiles` and `LT_State_Startmenu` roots where present):

| Component | Instances | Principal roots / notes |
|---|---:|---|
| `LT_Button_1Row` | 304 | 185 in ListTable, 70 in PopupSmall, 20 in Wide_List, 16 in Regular_ContentHidden |
| `LT_Button_1Row_1IconLeft` | 66 | 33 in ListTable, 18 in Regular_ContentHidden |
| `LT_Button_1Row_Dynamic` | 10 | 9 in Player_ListRight |
| `LT_Button_2Row` | 10 | all in Wide_List |
| `LT_Button_2Row_2Text` | 2 | one ListTable and one InfoOverlay |
| `LT_Button_OnOffSwitch` | 79 | 70 in ListTable |
| `LT_CheckBox_1Row` | 29 | 17 in ListTable, 11 in Regular_ContentHidden |
| `LT_RadioButton_1Row` | 17 | 11 in ListTable, 6 in PopupSmall |
| `LT_StripLine_Regular` | 107 | 70 in ListTable, 19 in PopupSmall |
| `LT_PreviewTable_Standard` | 121 | 103 in ListTable, 12 in Regular_ContentHidden |
| `LT_PreviewTable_SeatMassage` | 3 | three ListTable PBA instances |
| `LT_Titlebar_Regular` | 158 | 69 in ListTable, 28 in Regular_ContentHidden, 20 in Wide_List, 11 in MediaPlayer |
| `LT_Label_Header` | 34 | 28 in ListTable, 5 in Wide_List |
| `LT_Label_Popup_Header` | 40 | all 40 in PopupSmall |
| `LT_ValueList` | 21 | 16 in ListTable, 5 in Regular_ContentHidden |
| `LT_Button_Dropdown` | 7 | 3 in ListTable, 2 in Wide_List_SMS |

The common application layout is not a single generic row template: it is a set of semantic list entries combined with a reusable stripline, an optional content preview and a page title. The high count of standard previews (121) and regular separators (107) is consistent with the previously established ListTable architecture.

The census also distinguishes ordinary rows from domain-specific rows. The MediaPlayer family has 24 `LT_Button_MediaEntry_1Row` instances and 11 `LT_Button_MediaEntry_2Row` instances, while its 11 metadata tables are separate `LT_Table_Media_MetaInfo` children. These are specialized media components, not substitutes for generic settings rows.

## 2. One-row entry is the dominant generic application row

The `LT_Button_1Row.pbw` family includes several concrete specializations:

- Baseline row composes `LT_TextClass_List_Primary_Activated` and `LT_IconClass_Standard`. Icon and text visibility are separate, and the icon/text layout has distinct horizontal and vertical margin tokens.
- `LT_Button_1Row_1IconLeft` adds a conditional left icon and separate border-to-icon / border-to-text spacing. The layout has distinct icon and text vertical placement.
- `LT_Button_1Row_Dropdown` combines the row label with a dropdown value-list input and uses the dropdown-specific text-to-input-field margin.
- `LT_Button_1Row_Dynamic` exposes minimum and maximum line counts rather than assuming a fixed one-line height.
- `LT_Button_1Row_Centered` uses its own icon/text-centered layout.
- `eWidgetType_Button_1Row_FixedSize` introduces independent ButtonWidth and ButtonHeight inputs.
- `LT_Button_1Row_1IconLeft_WeatherWarning` supports externally supplied warning color.

The row widget also imports vertical-list content animation, click handling, list-entry bindings and speedlock handling. N-best speech decoration is a distinct optional path that can change the icon/text border margins. This means the visual row depends on both its semantic widget variant and interaction/focus state; reproducing it as a static label-plus-icon loses several real layout branches.

## 3. Two-row entries are semantic primary/secondary text compositions

The generic `LT_Button_2Row` composes:
- primary `LT_TextClass_List_Primary`;
- secondary `LT_TextClass_List_Secondary`;
- optional standard icon or AppMatrix icon variants;
- separate text-to-text vertical spacing and independent icon/text layouts;
- the same list-entry animation, click handling and external primary-text color interface.

Its direct use is much narrower in this PBA corpus than the one-row baseline: ten ordinary `LT_Button_2Row` instances appear in Wide_List pages, plus two `LT_Button_2Row_2Text` specializations. By contrast, the MediaPlayer has its own `MediaEntry_2Row` widget for media-specific content. The reconstruction should therefore not assume that every two-line row is the generic 2Row class.

## 4. Regular list is a vertical scroll-area widget with independent geometry and feedback

The app-facing `LT_List_Regular` wraps `eWidgetType_ScrollAreaVerticalWithScrollbar`. Its public contract separates:
- scrollbar offset and top-right / bottom-left offsets;
- content top and bottom margins;
- element spacing and raster;
- event-list mode and drag/drop state;
- scrollbar fade/opacity handling;
- overdrag/scroll offset handling and list-element cursor offset.

The internal layout references `Global_ButtonHeight_MinSize` and `List_StripLine_Height` through separate default and separator templates. The popup list variant adds independent top/bottom glow extensions. There is also a no-scrollbar variant for static list content.

This confirms that list geometry is not just repeated row height. The scroll area has its own viewport margins, raster, spacing, scrollbar position/opacity and end-of-scroll feedback.

## 5. Stripline is a separate list-entry widget and asset pass

`LT_StripLine_Regular.pbw` exposes `eParam_TouchSeparatorVisible` and separate top/bottom stripline margins. The underlying `eWidgetType_Stripline` instantiates an asset-backed stripline widget, with independent widget width/height, stripline width/height, direction, top/bottom margins and a separate shadow-pass branch.

The regular list references `eLayoutElementTemplate_Separator` and `List_StripLine_Height`. Thus the visual dividing line is a reusable HMI component with layout and shadow behaviour, not a generic border added by the list renderer.

The separate `TouchAreaSeparators` family is for interaction hit-area separation and should not be conflated with this regular visual line.

## 6. Page-level composition contract

The app root `LT_State_ListTable` exposes sibling page regions:
- optional static header;
- list area;
- preview map or right-aligned content preview;
- list width/height and preview min/max width/height constraints;
- independent list/content visibility and focus state.

The page title is instantiated separately in parent PBA components. Inside the list, individual row, switch, checkbox, radio button and stripline widgets remain distinct children. Content preview is another sibling page region and may itself contain specialized components such as SeatMassage or Media metadata.

A practical reconstruction model is therefore:
1. page root and independent title/header;
2. content split (list + optional preview);
3. scroll-area viewport and row/separator sequence;
4. row-specific semantic text/icon/interaction children.

## Reusable app UI reconstruction decisions

- Make `LT_Button_1Row` the base reusable settings row, with optional icon and a separate dynamic/centered/fixed-size variant rather than one universal layout.
- Keep primary and secondary text roles independent for two-row variants.
- Keep switches, checkboxes, radio buttons and value lists as dedicated controls, not ad-hoc row decorations.
- Use a scroll-area component with independent viewport margins, raster, spacing, scrollbar and overdrag state.
- Render list separators through the dedicated stripline widget and its asset/shadow pass.
- Treat content preview as a sibling page column/region, not as the last list item.

## Reproducibility

Common PBW source SHA-256:
- `LT_Button_1Row.pbw`: `2438cf2e055b5cee4a835ab8d93f456b10cce748a7ebe2661ecb6e5b461ea79b`
- `LT_Button_2Row.pbw`: `70137f3ca932a7d393e47a5117327fab9836f652ca035b95013dc89cc3528e2f`
- `LT_List_Regular.pbw`: `6af5af7a6646bc217b46683250424f67fd89ec7db6f40f811db3749288fa457d`
- `LT_State_ListTable.pbw`: `923afdfd7ff16aee1d72e9db567bbb1b07eed862f763632a0fc89ff581d54516`
- `LT_StripLine_Regular.pbw`: `3f19f522a0c9f04ef7389f9aee753c86bffe6dc60c5e23debbdd16fef509d1ac`
- `eWidgetType_Stripline.pbw`: `623eccbb7dee4c09ee5f4b7c6072fef8cc4c45754d627f874d85cefb8ff5882e`

No runtime screenshots were used. Counts represent serialized PBA component instances across the extracted corpus; they do not prove simultaneous availability or vehicle-feature configuration. Numeric token values and final rendered pixel dimensions still require resolving the corresponding runtime theme/variant registry values.
