# MGU22 main climate PBA — instance parameter mappings and authored defaults

## Scope and method

Source examined: `st_car_climate_2023_main_player_haxn.pba`, extracted from the available MGU22 climate filesystem payload (SWFK `0000a6b1_007_023_004`). The report is based on the PBA's widget-instance records, not on inferred ECU signal names.

The companion tool `tools/inspect_mgu_pba_instances.py` reads the observed protobuf-wire subset and reports:

- top-level applet input names;
- child widget parameter mappings (`f10` in the observed instance records);
- values explicitly authored on an instance (`f11` records);
- observed fixed64 resource-ID wrappers (fields 68/69), decoded as little-endian values whose low 32 bits are displayed as an HMI resource ID.

This is a structural parser for the current PBA format variant, not a complete BMW PBA schema implementation. Unknown fields are not interpreted. The field-68/69 resource-ID handling is based on repeated patterns in this PBA and should not be generalized to all MGU resource formats without validation.

## Main PBA inputs

The only named root-level applet input discovered in this PBA is `SyncButtonPresent` (the same name appears on both sides of its observed mapping record).

That fact does **not** prove that the rendered page receives no other live values. The PBA can describe child-widget inputs and instance defaults without exposing the upstream provider binding or the runtime delivery mechanism. In particular, these records do not reveal SOME/IP service/method/event names, units, provider ECUs or whether a value is a requested or reported state.

## Manual numeric sliders

The `ManualSliders` group contains three distinct instances:

| Parent instance | Child widget |
|---|---|
| `Left` | `LT_Slider_Climate_8_2_Manual_Left` |
| `Right` | `LT_Slider_Climate_8_2_Manual_Right` |
| `Center` | `LT_Slider_Climate_8_2_Manual_Center` |

Each child exposes the same eight parent-mapped inputs:

- `TextValue`
- `TextSeparator`
- `TextMaxValue`
- `IconTop`
- `IconBottom`
- `Value`
- `TopButtonFID`
- `BottomButtonFID`

The PBA explicitly authors the same initial display configuration on all three instances:

| Input | Authored value |
|---|---|
| `TextValue` | string `0` |
| `TextSeparator` | string `/` |
| `TextMaxValue` | string `5` |
| `IconTop` | resource ID `0x50000A01` |
| `IconBottom` | resource ID `0x50000A00` |

There is **no instance-level `f11` override** for `Value`, `TopButtonFID` or `BottomButtonFID` on these three sliders. The PBA therefore does not hard-code those three values in the manual-slider instances. Whether they are supplied by another HMI layer, runtime model, inherited defaults or an external binding is not settled by this file.

The `0/5` display strings and arrow-like icon parameter names are visual configuration only. They do not prove that `Value` is a five-step fan-speed signal or identify the signal's units.

## ClimateMenu sliders

The main PBA has these three related instances:

| Parent instance | Child widget |
|---|---|
| `LeftSlider` | `LT_Slider_ClimateMenu_8_2` |
| `RightSlider` | `LT_Slider_ClimateMenu_8_2` |
| `CenterTouchSlider` | `LT_Slider_ClimateMenu_8_2_Touch` |

Each child maps the same seven named inputs:

- `Text`
- `TextBig`
- `IconLeft`
- `IconRight`
- `Value`
- `RightButtonFID`
- `LeftButtonFID`

The three instances contain the same authored values:

| Input | Authored value |
|---|---|
| `Text` | resource ID `0x20033340` |
| `TextBig` | integer candidate `0` |
| `IconLeft` | resource ID `0x5000090E` |
| `IconRight` | resource ID `0x50000137` |
| `Value` | integer candidate `0` |

`RightButtonFID` and `LeftButtonFID` are present in the child-to-instance mapping, but no instance-level authored override for either was found. The left and right slider instances are identical with respect to the decoded input/default records; the PBA does not encode distinct values for them here.

The integer values above are the parser's decoded scalar candidates in the observed nested wire records. They are reported as authored configuration, not as proof that the displayed live value remains zero after the page is running.

## Cross-widget resource-ID join

Resource ID `0x50000137` is used in two named contexts inside this same PBA:

- `IconVentilation` on `LT_Table_Climate_8_2_Manual`;
- `IconRight` on both `LT_Slider_ClimateMenu_8_2` instances and the touch variant.

This is an exact resource-ID equality. It establishes that those parameter assignments reference the same HMI resource ID; it does not, by itself, prove that the slider's right-hand icon has the same semantic meaning as the table's ventilation label in every state.

`IconLeft = 0x5000090E`, `IconTop = 0x50000A01` and `IconBottom = 0x50000A00` have no semantic resource-name join in the files inspected so far. The payload does contain separate generic icon widgets named `icon_ArrowDown_ClimateSlider`, `icon_ArrowUp_ClimateSlider`, `icon_Minus_ClimateSlider` and `icon_Plus_ClimateSlider`; a direct FID-to-those-icon join has not been established.

## Related cursor asset recovered; button-bar art still missing

The payload does include `deliveries/climatesliderbuttoncursor`. Its PBX scene names four layers: `cursoredShape`, `pressedShape`, `frameShape` and `activeShape`. The attributes sidecar declares each as a 4-vertex / 2-triangle quad. The widget PBW includes color/content nodes for cursor states and climate-slider brightness.

This cursor package is **not** the missing `buttonbarslider` package. The generic multi-mesh decoder used for the manual/automatic ClimatePlayer resources does not currently decode this smaller package's mesh layout; exact raw position/UV arrays therefore remain unresolved here.

The `buttonbarslider/id8_button_bar_slider` and `buttonbarslider/id8_button_bar_slider_background` directories referenced by `LT_Slider_ClimateMenu_8_2.pbw` were not present in any of the climate/resource ZIP archives currently available in the workspace. Searches of public GitHub code and web results for the exact resource names also returned no matching source. This is a bounded search result, not proof that the resources are unavailable in BMW's full HMI filesystem.

## What this establishes — and what it does not

Established from source records:

1. The main climate PBA contains separate manual numeric and ClimateMenu slider families.
2. The manual numeric sliders have an authored `0/5` display configuration and top/bottom icon IDs; their `Value` and button FIDs are mapped but have no local instance override.
3. The ClimateMenu side sliders and touch slider share the same static text/icon defaults and an authored `Value` candidate of zero.
4. Resource ID `0x50000137` is shared between the `IconVentilation` and `IconRight` assignments.
5. The base button-bar slider artwork is referenced by the PBW but missing from the recovered resource archives.

Not established:

- which slider controls temperature, fan level or another climate function;
- the semantic names behind the unresolved icon FIDs;
- the live source of any `Value` input;
- the SOME/IP interface, signal units, ECU/provider or command FIDs;
- whether PBA-authored scalar defaults are replaced by runtime values after page initialization.

## Reproduction

```bash
python3 tools/inspect_mgu_pba_instances.py /path/to/st_car_climate_2023_main_player_haxn.pba --summary
python3 tools/inspect_mgu_pba_instances.py /path/to/st_car_climate_2023_main_player_haxn.pba --json pba_instances.json
python3 tests/test_mgu_pba_parser.py
```

The parser intentionally preserves raw nested value bytes in JSON so future schema work can reinterpret any currently unknown value without losing its source representation.

## Next research targets

1. Find the missing `buttonbarslider` deliveries in a complete MGU22 HMI filesystem.
2. Resolve FIDs `0x20033340`, `0x5000090E`, `0x50000A00` and `0x50000A01` against the HMI asset/text registries.
3. Trace the upstream/runtime producer of `Value`, `Text`, and button FIDs for both slider families.
4. Compare the ClimateMenu input stream with live IHKA readback and SOME/IP catalog data before attaching vehicle semantics to the parameter names.


## Generic ClimateSlider icon widgets — FID join remains unresolved

The same payload includes four separate widgets under
**id8/assetDB/icons/class_default**:

| Widget | Widget PBW image filename | Bitmap .ids value |
|---|---|---|
| icon_ArrowDown_ClimateSlider | icon_ArrowDown_ClimateSlider_V01.png | 0x6b9907304c3a45e3e9c67fb59e1a2f0c |
| icon_ArrowUp_ClimateSlider | icon_ArrowUp_ClimateSlider_V01.png | 0x5805c16b9af2b6f4c18a6961923c9c4a |
| icon_Minus_ClimateSlider | icon_Minus_ClimateSlider_V01.png | 0x1ccd2634ae5fda3ae61d7978e361646b |
| icon_Plus_ClimateSlider | icon_Plus_ClimateSlider_V01.png | 0x6f89a38ce8bfd11b5287b6fa8d0ce40e |

Their widget PBWs expose an image-ID input and the filenames above; the .ids
files are bitmap-resource identities, not the 32-bit PBA FIDs. A byte-level
search across all 413 entries in the available climate payload archive checked
the PBA FIDs in 32-bit and 64-bit little-/big-endian forms. The values
0x5000090E, 0x50000A00 and 0x50000A01 occurred only in the main
climate PBA; 0x50000137 occurred in the main PBA and in
st_car_climate_2023_sb_haxn.pba. No direct match was found in the four icon
widget PBWs or their bitmap .ids files.

Therefore the icon assets are confirmed to exist, but **the mapping from the
PBA FIDs to ArrowDown / ArrowUp / Minus / Plus is not established**. The
semantic names are suggestive and should not be used as an ID join. A global
HMI FID registry or the missing runtime/widget metadata is still required.


## Additional reuse of FID 0x50000137 in the climate selection bar

The payload also contains the separate applet PBA
**st_car_climate_2023_sb_haxn.pba**. Its selection-bar component creates
multiple LT_Button_SelectionBar instances. The first visible button instance
has an authored Icon value of 0x50000137.

This adds a third source-level use of the same PBA FID:

| PBA / widget context | Parameter | FID |
|---|---|---|
| st_car_climate_2023_main_player_haxn.pba / LT_Table_Climate_8_2_Manual | IconVentilation | 0x50000137 |
| st_car_climate_2023_main_player_haxn.pba / LT_Slider_ClimateMenu_8_2 | IconRight | 0x50000137 |
| st_car_climate_2023_sb_haxn.pba / LT_Button_SelectionBar | Icon | 0x50000137 |

This demonstrates reuse of the same FID across separate climate UI contexts.
It still does not identify the referenced bitmap, icon widget or visual
meaning: the selected asset registry is not present in the recovered payload,
and the bitmap .ids hashes are a different identifier layer. The earlier
candidate link to ArrowDown / ArrowUp / Minus / Plus remains unproven.


## Follow-up: button FIDs are HMI focus IDs, not vehicle command IDs

The PBW destination of the ClimateMenu slider's button fields is now traced:

- LeftButtonFID → eParam_InputSubWidgetFocusId on eWidgetType_ClimateSliderButtonDecrease.
- RightButtonFID → eParam_InputSubWidgetFocusId on eWidgetType_ClimateSliderButtonIncrease.

The numeric manual slider follows the same contract:
- TopButtonFID → eParam_InputSubWidgetFocusId on eWidgetType_ClimateManualSliderButtonIncrease.
- BottomButtonFID → eParam_InputSubWidgetFocusId on eWidgetType_ClimateManualSliderButtonDecrease.

This is strong source-level evidence that these fields are identifiers for HMI subwidget focus/input navigation, not IHKA actuator commands, SOME/IP method IDs or ECU signal IDs. Do not feed them into a vehicle-control command layer.

The climate-menu slider's data/display path is also explicit:
- Value → Value input of the id8_button_bar_slider asset.
- Text / TextBig → eParam_Text of the primary / primary-alternative text widgets.
- IconLeft / IconRight → Graphic input of decrease / increase controls.
- MinValue / MaxValue are consumed by the two button widgets, but the main PBA neither maps nor authors them on these slider instances.

The main applet PBA exposes only SyncButtonPresent as a named root input on LT_State_ClimateMenu_8_2. The child values above are passed to nested widgets, but the upstream provider of Value remains hidden/unresolved in the examined PBA/PBW records. See [ClimateMenu slider contract](oem-climatemenu-slider-contract.md).


## Later correction — button-bar slider resources recovered (2026-12-01)

The final paragraph in the earlier section "Related cursor asset recovered; button-bar art still missing" records the state of the initial payload set only. It is superseded by the later source recovery documented in [the decoded button-bar slider report](oem-buttonbarslider-decoded.md).

The two referenced deliveries, `id8_button_bar_slider` and `id8_button_bar_slider_background`, were subsequently supplied and decoded. Their 14 resource files passed SHA-256 comparison against the full-filesystem inventory (14/14). The production ClimateMenu widget therefore has a recovered visual contract:

- five progress positions, with separate progress and glow curves driven by `Value`;
- four shader-cut gaps in one progress quad;
- a separate 22-quad glow mesh;
- a procedural background shader with no bitmap;
- the same `Value` forwarded by the production PBA/PBW chain.

This closes the earlier missing-artwork blocker. It does **not** resolve the semantic meaning or live provider of `Value`, nor the global HMI text/icon registry. The round-slider cursor asset remains a separate reusable control and must not be conflated with the ClimateMenu button-bar slider.
