# ID8 embedded apps: vehicle settings, My Modes and interior lighting — pass 06 (2026-12-02)

## Source and method

Source archive: `mgu22-id8-all-applet-pbas.zip`, outer ZIP contains `mgu22-global-id8.zip` (6,406 entries). The nested archive was scanned for applet PBA files and each selected PBA was inspected for printable protobuf payload strings. This pass is a component-reference survey, not a full semantic protobuf/PBA graph decode. Component names and parameter identifiers are direct observations; visual geometry, runtime behavior and exact resource joins remain to be verified.

Target applets and PBA counts:
- `car_settings`: 15 PBA files under `applet/all/car_settings/`
- `car_mymodes2`: 50 PBA files under `applet/all/car_mymodes2/`
- `car_interiorlight`: 2 PBA files under `applet/all/car_interiorlight/`
- `car_exteriorlight`: 1 PBA file under `applet/all/car_exteriorlight/`
- `car_vehicle`: 2 PBA files under `applet/all/car_vehicle/`

## 1. Vehicle settings — ListTable as a general embedded-app pattern

Representative screens:
- `car_settings_main.pba` (2,581 bytes)
- `car_settings_timedatehaxn.pba` (12,872 bytes)
- `car_settings_unitshaxn.pba` (2,441 bytes)
- additional reset, language, showroom, passenger-airbag, deep-sleep, child-presence and provisioning screens.

### Main settings screen

Observed composition:
- root: `LT_State_ListTable` + `List`
- row families: `LT_Button_1Row`, `LT_Button_2Row_2Text`
- checkbox: `LT_CheckBox_1Row`
- header: `LT_Label_Header`
- previews: `LT_PreviewTable_Standard`
- title: `Titlebar` + `LT_Titlebar_Regular`

Observed row properties include repeated `Text`, `TextSecondary`, `Icon`, `IconVisible`, `MaxLines`, and `SpeedlockForClick` fields. Preview rows expose `Graphic`, `VehicleGraphic`, `ContentPreview` and `SpeedlockTextType`.

Interpretation: vehicle settings use the same ListTable/titlebar composition family seen in rear-climate settings. The row widgets are configurable data-driven templates with optional icons, secondary text, speedlock behavior and preview graphics. This is evidence for a shared settings-app grammar, not a one-off climate implementation.

### Time/date and units

Time/date PBA additionally references:
- `LT_Button_OnOffSwitch`
- `LT_Button_ValueList_DTS`
- `LT_Button_EditRoll_Value`
- `LT_Button_Radiobutton_2Row`
- `LT_ValueList`
- `LT_StartmenuWidget_Clock`
- `LT_State_Regular_ContentHidden`

Units PBA is a repeated `LT_ValueList` composition with `Header`, `Value`, `Type`, `Icon`, and `Indentation` slots.

Other settings screens add:
- `LT_RadioButton_1Row` (language selection)
- `LT_Button_RadioButtton_MultiRow` (deep-sleep selection; spelling preserved as observed in the PBA string)
- `LT_Button_Selection` (passenger airbag)
- `LT_PreviewTable_QRCode` and `LT_Label_InfoOverlay` (China-specific settings/info overlay)
- `LT_State_PopupSmall`, `LT_State_Wide_List`, `LT_State_Overlay_Info`.

## 2. My Modes — tile-based settings and full-screen artwork are distinct compositions

Surveyed 50 PBAs. Representative screens:
- `st_car_mymodes2_mymodesplayer_haxn.pba` (10,321 bytes)
- `st_car_mymodes2_settings_sport_haxn.pba` (10,797 bytes)
- `st_car_mymodes2_settings_relax_haxn.pba` (6,598 bytes)
- `st_car_mymodes2_settings_efficient_haxn.pba` (5,180 bytes)
- `st_car_mymodes2_settings_cinema_haxn.pba` (1,787 bytes)
- multiple `artwork_*` PBA files and Moments screens.

### Main player

Observed:
- root: `LT_State_Wide_Bar_Tiles`
- tile family: `LT_Tile_MyModes`
- title/content fields: `TextTitle`, `ColorTitle`, `TextActive`
- artwork: `Graphic`, `IsFullscreenGraphic`
- nested DirectTouchButton contract: `DTBTextPrimary`, `DTBTextSecondary`, `DTBIcon`, `DTBIconTextflat`, `DTBSelectionType`, `DTBChecked`, `DTBIsValueList`, `DTBEnabled`, `DTBVisible`, `DTBFID`
- interaction restrictions: `SpeedlockForClick`, `SpeedlockForDTBClick`, `SpeedlockTextType`, `DrivingRelevant`.

Interpretation: My Modes tiles are not merely static artwork cards. The PBA exposes a nested DirectTouchButton control contract for each tile, including selected/checked state, icon, text, enabled/visible and function ID. This is a strong bridge between the tile visual system and the previously decoded DirectTouchButton primitive.

### Mode settings

Sport/Relax/Efficient/Cinema settings use:
- `LT_State_Wide_Bar_Tiles`
- `LT_Tile_Label`
- primary/secondary/tertiary text slots
- header icon slots: `HeaderIconFront`, `HeaderIconBack`, `HeaderIconBelow`
- `Graphic`, `ProvideFullscreenGraphic`, `TileLabelType`
- `SpeedlockForClick`, `SpeedlockForDTBClick`, `SpeedlockTextType`, `DrivingRelevant2`
- mode-dependent controls: `OnOffSwitch`, `Valuelist`
- popups: `LT_State_PopupSmall`, `LT_State_Popup_Dropdown`, `LT_Button_Radiobutton`, `LT_Label_Popup_Header`.

Artwork pages use a separate pattern:
- `LT_State_Fullscreen_WithBar`
- `LT_Table_MyModes`
- optional `LT_Button_MyMode`
- dedicated per-mode artwork PBA files (Original, Sport, Relax, Efficient, Cinema, Silent, Expressive and Dynamic Art variants).

Selectionbar subpages are separate PBAs using `LT_State_SelectionBar` and `LT_Button_SelectionBar`. Moments screens add Controlbar/SuperStack and overlay states.

Interpretation: My Modes has at least three distinguishable screen grammars: (1) wide bar + interactive tiles for choosing/configuring modes, (2) fullscreen artwork with bar for mode ambience, and (3) selectionbar/popup/overlay flows for sub-settings and interruptions. Do not model all of these as one generic tile grid.

## 3. Interior lighting — tile launcher plus spatial spotlight editor

PBA files:
- `interiorlighthaxn.pba` (20,443 bytes)
- `interiorlightspotlighthaxn.pba` (13,889 bytes)

### Interior-light main page

Observed composition:
- root: `LT_State_Wide_Bar_Tiles`
- title: `Titlebar` + `LT_Titlebar_Regular`
- main tile: `LT_Tile_3DTB`
- tile fields: HeaderTextPrimary/Secondary, HeaderType, HeaderIconFront/Back/Below, Graphic, ProvideFullscreenGraphic, TileDTBType
- three nested DirectTouchButton slots: `DTB1*`, `DTB2*`, `DTB3*`
- each slot exposes TextPrimary/Secondary, Icon, IconTextflat, SelectionType, Checked, IsValueList, Enabled, Visible, FID and ToggleButtonColor
- additional families: `LT_Button_Labeled_ColorCard`, `LT_Button_OnOffSwitch`, `LT_ValueList`, `LT_PreviewTable_AmbientLight`, `LT_PreviewTable_Standard`, `LT_Tile_Slider`, `LT_StripLine_Regular`, `LT_State_PopupSmall`.

Interpretation: the interior-light home page uses a wide-bar tile shell and a 3D tile template with up to three nested touch actions. Color selection is represented by a dedicated Labeled_ColorCard family and ambient-light preview table, rather than a generic list row.

### Spotlight editor

Observed composition:
- root: `LT_State_InteriorLight_ListRight`
- content: `LT_Table_InteriorLight`
- repeated control: `LT_Button_Spotlight`
- each spotlight exposes `Position`, `State`, `Icon`
- position identifiers include `E2RowCarLeft1stTier`, `E2RowCarRight1stTier`, `E3RowCarLeft1stTier`, `E3RowCarRight1stTier`, `E2RowCarLeft2ndTier`, `E2RowCarRight2ndTier`, `E3RowCarLeft2ndTier`, `E3RowCarRight2ndTier`, `E3RowCarLeft3rdTier`, `E3RowCarRight3rdTier`
- `LT_PreviewTable_Flexlight` and `LT_Slider` also occur in this PBA.

Interpretation: spotlight configuration is spatially mapped. Repeated Spotlight controls are associated with named vehicle row/side/tier positions, while a dedicated InteriorLight table and Flexlight preview support the editor. This is a valuable pattern for a vehicle-layout editor and should not be reduced to ordinary toggles.

## 4. Exterior lighting — useful cross-check

The exterior-light PBA uses:
- `LT_State_Wide_Bar_Tiles` + `LT_Tile_3DTB`
- nested DTB1/DTB2/DTB3 slots with the same Text/Icon/SelectionType/Checked/Enabled/Visible/FID/ToggleButtonColor property family as interior lighting
- `LT_Button_OnOffSwitch`, `LT_Button_1Row`, `LT_RadioButton_1Row_1IconLeft`
- `LT_ValueList`, `LT_PreviewTable_Standard`, `LT_Tile_Slider`, `LT_StripLine_Regular`.

Interpretation: the 3D tile + three DirectTouchButton slots are not unique to interior lighting. The same template/property vocabulary is reused in exterior-light settings. This increases confidence that `LT_Tile_3DTB` is a general embedded-app tile primitive.

## 5. Vehicle page — shared settings grammar

`vehiclehaxn.pba` references:
- `LT_State_ListTable`, `LT_Titlebar_Regular`
- `LT_Label_Header`, `LT_Button_1Row`, `LT_Button_OnOffSwitch`, `LT_ValueList`
- `LT_PreviewTable_Standard`, `LT_State_Overlay_Info`, `LT_State_PopupSmall`, `LT_State_Wide_Bar_Tiles`, `LT_Tile_3DTB`.

This provides another independent consumer of the same list-table, titlebar, toggle, value-list, preview and tile families.

## Cross-applet component reuse matrix

| Component/pattern | Rear climate settings | Vehicle settings | My Modes | Interior lighting | Exterior lighting | Vehicle |
|---|---|---|---|---|---|---|
| `LT_State_ListTable` | yes | yes | — | spotlight editor | — | yes |
| `LT_Titlebar_Regular` | main climate | yes | yes | yes | yes | yes |
| `LT_Button_OnOffSwitch` | yes | yes | tile property / mode settings | yes | yes | yes |
| `LT_ValueList` | yes | yes | Valuelist property | yes | yes | yes |
| `LT_State_Wide_Bar_Tiles` | — | — | yes | yes | yes | referenced |
| `LT_Tile_3DTB` | — | — | — | yes | yes | referenced |
| `LT_Tile_MyModes` | — | — | yes | — | — | — |
| `LT_Button_Spotlight` | — | — | — | yes | — | — |
| `LT_Button_Labeled_ColorCard` | — | — | — | yes | — | — |
| `LT_PreviewTable_AmbientLight` | — | — | — | yes | — | — |
| `LT_Button_1Row` | — | yes | popup | — | yes | yes |
| `LT_CheckBox_1Row/2Row` | yes | yes | — | — | — | — |

## Candidate OEM component and asset inventory — new entries

| Candidate | Relevance | Evidence | What to capture next |
|---|---|---|---|
| `LT_Tile_3DTB` | high-value | Same property contract in interior + exterior lighting PBAs | PBW definition, tile meshes/textures, per-DTB subcomponent asset joins |
| `LT_Tile_MyModes` | high-value | My Modes player PBA | Tile background/artwork, selected/active state, DTB overlays |
| `LT_Button_Labeled_ColorCard` | high-value | Interior-light PBA | Color swatch resource, label typography, selected/focus states |
| `LT_PreviewTable_AmbientLight` | high-value | Interior-light PBA | Preview scene/texture/material bindings |
| `LT_PreviewTable_Flexlight` | high-value | Spotlight PBA | Flexlight preview geometry and material bindings |
| `LT_Table_InteriorLight` | high-value | Spotlight PBA | Spatial table geometry and position mapping |
| `LT_Button_Spotlight` | high-value | Spotlight PBA | Position/state/icon rendering and hit regions |
| `LT_Tile_Slider` | candidate | Interior/exterior lighting PBAs | Slider-in-tile layout, fill and animation states |
| `LT_Button_ValueList_DTS` | candidate | Time/date PBA | Value-list control visual and edit behavior |
| `LT_Button_Radiobutton_2Row` | candidate | Time/date PBA | Two-row radio layout |
| `LT_Button_RadioButtton_MultiRow` | candidate | Deep-sleep PBA | Multirow radio control; source spelling preserved |
| `LT_PreviewTable_QRCode` | candidate | China settings PBA | QR preview template and resource links |

## Next pass

1. Decode the corresponding common PBW definitions for `LT_Tile_3DTB`, `LT_Tile_MyModes`, `LT_Button_Labeled_ColorCard`, `LT_PreviewTable_AmbientLight`, `LT_PreviewTable_Flexlight`, `LT_Table_InteriorLight`, `LT_Button_Spotlight`, `LT_Tile_Slider`.
2. Join each PBA `Graphic`, `Icon`, `HeaderIcon*`, `DTB*Icon`, `Position` and `State` reference to resource IDs and RES/IDS assets.
3. Decode the PBA graph schema to recover parent-child hierarchy, numeric layout defaults, per-state values and exact repeated widget instances.
4. Extract scene/PBX/material/effect records for ambient-light color cards, Flexlight preview, My Modes artwork and 3D tiles.
5. Compare TextClass/ColorClass imports across these apps to extend the ID8 typography and semantic color system.
