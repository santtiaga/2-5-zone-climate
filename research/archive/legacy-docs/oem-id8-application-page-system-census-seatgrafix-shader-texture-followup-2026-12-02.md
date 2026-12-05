# MGU22 application page-system census and SeatGrafix texture/shader follow-up — 2026-12-02

## Scope

This pass continues the internal-application UI investigation. Start Menu, launcher tiles, Toolbelt and MenuDock are excluded from visual-style inference. The source set contains the recovered application PBA corpus, the common ID8 widget PBW library and the SeatComfort 3D asset package.

## PBA corpus census

The extracted application tree contains 411 physical PBA files representing 403 unique SHA-256 payloads. Eight files are exact duplicates between the applet-root and `all/` mirrors. A structural parse of the 403 unique payloads found 61 root-state types.

Selected root-state counts:

| Root state | Unique PBAs | Interpretation |
|---|---:|---|
| `LT_State_ListTable` | 91 | Common list + optional preview page |
| `LT_State_PopupSmall` | 50 | Small popup / modal states |
| `LT_State_Regular_ContentHidden` | 39 | Regular content pages with conditional content |
| `LT_State_Overlay_Info` | 33 | Information overlays |
| `LT_State_Wide_List` | 29 | Wide list pages |
| `LT_State_SelectionBar` | 25 | Selection-bar state |
| `LT_State_MediaPlayer` | 13 | Media-player page archetype |
| `LT_State_SeatSettings` | 1 | Seat adjustment spatial page |
| `LT_State_Graphic` | 1 | Equalizer graphical page |
| `LT_Player_LiveCar` | 1 | LiveCar dashboard/player page |

The shared `LT_Titlebar_Regular` widget occurs 180 times in the unique PBA corpus. It is present in 70 of 91 ListTable pages, 28 of 39 Regular_ContentHidden pages and 11 of 13 MediaPlayer pages. This is strong evidence for a shared application-page title treatment across otherwise different page archetypes. The one SeatSettings page and one Equalizer page also use it.

The counts are structural counts, not counts of screens simultaneously available in a specific vehicle configuration. Some PBA resources are alternate app/market/feature variants. The three Start Menu-related root types are not used to infer application-page visual styling.

## Shared titlebar contract

The common library file `LT_Titlebar.pbw` identifies its public widget as `LT_Titlebar_Regular`. It instantiates `LT_TextClass_Title` and exposes the text input through `eParam_Text`.

Its geometry is token-driven, with four independent margins:
- `Titlebar_HoriMargin_BorderToText`
- `Titlebar_HoriMargin_TextToBorder`
- `Titlebar_VertMargin_TopToText`
- `Titlebar_VertMargin_TextToBottom`

The PBW has separate horizontal and vertical text layouts. This means the common titlebar is not just a hard-coded text label: its content class and all four edge distances are explicit inputs/tokens. The actual resolved numeric token values still need to be read from the matching registry / app overrides before pixel dimensions can be stated.

## MediaPlayer component-level design evidence

The common `LT_Button_MediaEntry_1Row.pbw` reveals a specialized media row:
- primary text uses `LT_TextClass_List_Primary_Activated`;
- frequency text uses the same primary activated text class;
- remaining time uses `LT_TextClass_Remaining_Time`;
- icon uses `LT_IconClass_Standard`;
- cover/loading artwork is composed through a graphic-frame child;
- progress is a distinct progressbar widget;
- cover, frequency, text, icon, progress and time each have separate layout branches and tokenized margins.

Notable token inputs include `MediaButton_1Row_Cover_Size`, `MediaButton_1Row_Frequency_HoriSize`, `MediaButton_1Row_HoriMargin_FrequencyToText`, `MediaButton_1Row_HoriMargin_TextToIcon`, `MediaButton_1Row_VertMargin_TextToTime` and `Media_ProgressbarList_Height`.

The two-row media entry has a separate primary/secondary text contract; it should not be treated as an ordinary `LT_Button_2Row` row.

`LT_Table_Media_MetaInfo.pbw` composes:
- a large touch label for primary text (`LT_TouchLabel_Metainfo_Big`);
- two list-primary touch labels for secondary and meta text;
- an independent cover widget;
- two optional logo graphics;
- an `InfoDisplayStyle` input and cover-color/fading bindings.

The media info text area, artist information, meta text and cover art each have separate layout branches and margin/height tokens. This supports a page composition in which metadata and artwork are independent from the scrolling media list.

`LT_State_MediaPlayer.pbw` declares a regular list child, static area, video-widget area and selection-bar background proxy. The page-level structure therefore supports distinct list, static metadata and video regions; the parent PBA decides which regions are instantiated for each app.

## SeatSettings: confirmed SeatGrafix scene structure

The SeatSettings parent PBA `car_seat/seathaxn.pba` has three components:
1. `SeatArea` with `LT_Table_SeatSettings`;
2. `SeatButtons` with seven specialized seat-control button widgets;
3. `Titlebar` with `LT_Titlebar_Regular`.

The seven specialized button widgets are seat, seat-cushion, backrest-width, backrest-tilt, headrest, backrest and lumbar. The seat area exposes separate DriverSeat and CoDriverSeat child inputs. In the parent PBA, the authored resource overrides for both children reuse the same three observed resource-FID candidates (`0x50000238`, `0x5000023A`, `0x50000239`). The PBW also exposes a mirror input. This is consistent with reusing one seat asset with mirrored presentation, but the semantic role of each of the three FIDs and the exact FID-to-package join are not yet proven.

The recovered 3D asset package is:
`id8/assetDB/high/3D/Assets/SeatComfort/FrontSeats/ID8_SeatComfort_SeatBMW/`

Its `widget.pbw` identifies a generated/model widget named `SeatGrafix`, with model resource `scene.ptx`. The PBX scene contains ten visible mesh-shape nodes:
- seat image;
- seat shadow;
- Rueko/massage overlay;
- seven independent highlight surfaces: backrest, backrest tilt, backrest width, headrest, lumbar, seat and seat cushion.

The seven highlight surfaces are independent scene nodes, but they share the same quad vertex buffer, UV rectangle and six-index/two-triangle index buffer. Their visible differences come from distinct per-zone texture inputs, not seven separately sculpted polygon outlines. The PBX material wiring provides an exact zone-to-texture join:

| Highlight scene node | Shader node | Texture |
|---|---|---|
| `HL_Seat_OverShape` | `WI_HwShader61` | `WI_Texture2d46_bitmap` |
| `HL_SeatCushion_OverShape` | `WI_HwShader62` | `WI_Texture2d47_bitmap` |
| `HL_Backrest_OverShape` | `WI_HwShader63` | `WI_Texture2d48_bitmap` |
| `HL_BackrestWidth_OverShape` | `WI_HwShader64` | `WI_Texture2d49_bitmap` |
| `HL_Headrest_OverShape` | `WI_HwShader65` | `WI_Texture2d50_bitmap` |
| `HL_Lumbar_OverShape` | `WI_HwShader66` | `WI_Texture2d51_bitmap` |
| `HL_BackrestTilt_OverShape` | `WI_HwShader67` | `WI_Texture2d52_bitmap` |

This is a layered spatial-control composition: a shared rectangular surface is reused seven times, with each shader/texture pair providing the zone-specific artwork.

The scene also contains separate rendering/shadow materials and named custom shader nodes `WI_HwShader61` through `WI_HwShader67`, plus `WI_HwShader69`. The recovered `effects.res` exposes the material shader sources for the seat shadow and overlay materials. The overlay fragment path samples two textures, mixes them using a blend uniform and applies opacity; the shadow path samples a texture and scales its alpha by opacity. The custom HW shader source for the seven highlight nodes is not present in the two decoded material programs, so their exact color/focus equations remain unresolved.

## SeatBMW bitmap payload format: RGBA8 mip chains recovered

The SeatBMW `bitmaps.res` contains 13 named bitmap records. Their payload headers are not a single fixed size: deriving each header length as `record_size - payload_size` yields 49, 81 or 85 bytes. A fixed 49-byte offset therefore misreads most records. All 13 LZ4 payloads decompress successfully when the per-record header length is used.

The apparent non-RGBA byte counts are explained by mipmaps. For nine records, the raw payload size exactly equals four bytes per pixel summed across the complete mip dimension chain (successive floor-halving down to 1×1). Four records contain only the base RGBA level. Thus all 13 records are consistent with RGBA8 pixel data; nine carry full mip chains and four are single-level.

| Texture | Base dimensions | RGBA levels |
|---|---:|---:|
| `WI_Texture2d50_bitmap` | 320×260 | 9 |
| `WI_Texture2d49_bitmap` | 480×420 | 9 |
| `WI_Texture2d52_bitmap` | 400×400 | 9 |
| `WI_Texture2d68_bitmap` | 512×512 | 1 |
| `WITex_Seat_Shadow_bitmap` | 960×315 | 1 |
| `__ALA___WITex_Seat_Rendering_bitmap` | 960×960 | 10 |
| `WI_Texture2d51_bitmap` | 340×420 | 9 |
| `WI_Texture2d48_bitmap` | 620×700 | 10 |
| `WITex_Seat_Shadow1_bitmap` | 960×315 | 1 |
| `__ALA___WITex_Seat_Rendering1_bitmap` | 512×512 | 10 |
| `WI_Texture2d69_bitmap` | 512×512 | 1 |
| `WI_Texture2d47_bitmap` | 640×420 | 10 |
| `WI_Texture2d46_bitmap` | 640×860 | 10 |

The two `__ALA___WITex_Seat_Rendering*` textures now export as ordinary top-level RGBA images. They are clearly seat-artwork texture atlases, not opaque or proprietary pixel formats. The shadow textures also decode as RGBA. The remaining named `WI_Texture2d*` images are decoded the same way, with each mip level emitted separately.

A new reproducible decoder, `tools/decode_ramses_27_mipmap_bitmaps.py`, derives the header length per record, validates the payload header against the TOC/index, decompresses LZ4, detects exact RGBA8 mip prefixes by byte count, and exports each level as PNG. Unknown layouts are preserved as raw bytes instead of being guessed. The helper tests cover full chains, single levels, partial prefixes and unresolved sizes in `tests/test_ramses_27_mipmap_bitmaps.py`; the test is included in the repository test workflow.

This replaces the earlier provisional interpretation that nine payloads had unknown GPU pixel formats. The mip-chain explanation is directly supported by exact byte-count equality for all nine multi-level records and successful RGBA image export.

## Reusable application design-system conclusions

1. The application UI has multiple page archetypes, but a regular titlebar is reused across ListTable, MediaPlayer, Equalizer and SeatSettings.
2. Generic settings/list pages use shared row, stripline and preview components; specialized pages compose domain-specific controls and artwork rather than restyling generic rows.
3. Typography is semantic: title, list-primary activated, remaining-time and metadata touch-label classes are distinct roles.
4. Spacing is expressed through named tokens at component boundaries. The correct reconstruction path is to resolve token values and app overrides, not to eyeball one screenshot and hard-code global margins.
5. Spatial pages use independent visual layers and interaction components. The SeatGrafix seven-zone overlay is direct evidence of this.
6. Media list, metadata and video are separate page regions; app-specific PBA instances choose which are active.

## Next steps

- Resolve the three SeatSettings resource FIDs against the exact asset database / package index and identify which child property each override supplies.
- Decode the nine non-RGBA SeatBMW bitmap payloads using their actual GPU texture format; inspect the two `__ALA___WITex_Seat_Rendering*` textures first.
- Resolve the numeric values for titlebar and media-row layout tokens from the ID8 variant/color registries and parent PBA overrides.
- Continue comparing regular ListTable pages with the specialized Equalizer, SeatSettings and MediaPlayer pages, keeping launcher-only structures out of the design-system evidence.

## Reproducibility and source evidence

- Application PBA archive: 411 files, 403 unique SHA-256 payloads; archive SHA-256 `8020f82f78c892e2e32ab3d1c6aef457e8dfd6dcf9dbece3625e5d1754169751`.
- Seat asset archive: SHA-256 `f972f73eb5e4b5a678366b9481a2e82a68e1170d6d7bef1242aa9c8ab7553c04`.
- Common-widget extraction archive: SHA-256 `1195fc7851d5e721116e5dcc27f48b40446e004cca604492e4412a8e62abb77f`.
- Structural parsing used the repository's `tools/inspect_mgu_pba_instances.py` and the common-widget PBW wire decoder approach. Unknown protobuf fields were retained/ignored structurally; no undocumented field IDs were assigned semantic meanings.
- No runtime screenshot or vehicle HMI session was used. Exact pixel colors, font sizes, token values and unresolved texture encoding are not claimed.
