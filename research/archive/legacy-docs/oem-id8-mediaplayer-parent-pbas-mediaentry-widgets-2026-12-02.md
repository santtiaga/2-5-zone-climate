# MGU22 MediaPlayer parent applets and media-entry widgets — 2026-12-02

## Scope and source set

This pass searches the complete recovered ID8 applet-PBA set for real instances of the common `LT_State_MediaPlayer` template. The extraction workflow now pulls all 403 applet PBAs, not just selected examples.

- Workflow commit: `e3968d242657027e66ccd99ea8c0a8927a36d677`
- Successful run: [46767601048](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46767601048)
- Artifact ID: `15549992957`
- Artifact SHA-256: `8020f82f78c892e2e32ab3d1c6aef457e8dfd6dcf9dbece3625e5d1754169751`
- PBA files extracted: 403

The census distinguishes an actual PBA root of `LT_State_MediaPlayer` from incidental references to the token inside unrelated applets or dummy apps.

## 1. Confirmed parent applets

Thirteen actual applet PBAs use `LT_State_MediaPlayer` as their root page state:

| Applet PBA | Components present |
|---|---|
| `entconnecteddevicesapplet/connecteddevices_player.pba` | Titlebar, List, MetaInfo, Video |
| `entpadiapplet/padi_player.pba` | Titlebar, List, MetaInfo |
| `radioapplet/radioam_us_id8.pba` | Titlebar, List, MetaInfo |
| `radioapplet/radioavailablestations_id8.pba` | Titlebar, List, MetaInfo, Video |
| `radioapplet/radiofm_us_id8.pba` | Titlebar, List, MetaInfo |
| `radioapplet/radiosavedstationsece_id8.pba` | Titlebar, List, MetaInfo, Video |
| `radioapplet/radiosavedstationsusa_id8.pba` | Titlebar, List, MetaInfo |
| `radioapplet/radiotrf_id8.pba` | Titlebar, List, MetaInfo |
| `sxmapplet/sxmplayer.pba` | Titlebar, List, MetaInfo |
| `tvapplet/tvavailablestationsplayer.pba` | Titlebar, List, Video, MetaInfo |
| `tvapplet/tvbml.pba` | Video |
| `tvapplet/tvsavedstations.pba` | Titlebar, List, Video, MetaInfo |
| `entfomoapplet/fomo_player.pba` | Titlebar |

Other files returned by a raw string search were excluded when their parsed root type was `LT_State_AlexaPlayer`, `LT_State_SelectionBar` or `LT_State_Wide_Bar_Tiles`. This prevents false-positive matches from being treated as MediaPlayer pages.

The common MediaPlayer template is therefore not a theoretical unused widget: it is instantiated across Connected Devices, PADI, Radio, SiriusXM and TV application areas. The page adapts by adding/removing List, MetaInfo and Video components.

## 2. Connected Devices: richest observed MediaPlayer composition

`connecteddevices_player.pba` is the richest inspected instance:

- `Titlebar` → `LT_Titlebar_Regular`, title text FID candidate `0x2001DF28`.
- `List` contains a mixture of `LT_Button_MediaEntry_2Row`, `LT_Button_MediaEntry_1Row`, `LT_ScrollLabel` and `LT_Button_1Row_1IconLeft`.
- `MetaInfo` → `LT_Table_Media_MetaInfo`, with `InfoDisplayStyle=ArtistInfo`.
- `Video` → `LT_VideoView`.

The media-list children expose a rich contract rather than a plain text row:

- Two-row entries map PrimaryText, SecondaryText, SecondaryRightText, IsPlaying, Cover, CoverVisible, CoverGlossVisible, loading visibility, Progress, ProgressVisible, Time, Icon, DownloadIcon, their visibility flags and Buffer.
- One-row entries map PrimaryText, IsPlaying, Cover, cover/loading visibility, Progress/Buffer, Time, Icon, FrequencyVisible and FrequencyText.
- The one-row icon-left entries use separate text and icon FID candidates (`0x2001E148` / `0x500000B7` and `0x2001E140` / `0x500000B6`).

The PBA shows the same list can mix cover-based media entries and simpler icon/text rows while preserving a common list component and scroll behavior.

## 3. MediaEntry widget internals

### `LT_Button_MediaEntry_1Row`

The common PBW composes:

- `Cover` as an `eWidgetType_GraphicFrame_LoadingAnim`, with independent cover visibility, loading visibility and gloss visibility.
- Primary activated list text.
- Optional frequency text/visibility and time text.
- Optional standard icon and visibility.
- A separate `eWidgetType_Progressbar` with Progress, Buffer and ProgressVisible.
- Independent layout branches for the graphic, text, frequency and lower time/progress region.
- The same vertical-list animation/binding and basic click-handling imports used by ordinary app rows.

### `LT_Button_MediaEntry_2Row`

The two-row variant adds independent primary, secondary and right-aligned secondary text classes, with optional cover, icon, download icon, loading/gloss states, time, progress and buffer. It uses a dedicated dynamic text-widget-size script and separate text/time/progress layout branches.

These are app-specific row widgets. They share the normal list-entry and click/scroll dependencies, but their artwork and state model are richer than a generic 1Row/2Row setting row.

## 4. MetaInfo: a separate media-detail panel

`LT_Table_Media_MetaInfo` is not a title label attached to the list. It composes independent content roles:

- `Text1` uses `LT_TouchLabel_Metainfo_Big` for the primary media title.
- `Text2` uses `LT_TouchLabel_List_Primary` for secondary text.
- `Text3` is a separate MetaText role.
- `CoverArt` is an `eWidgetType_Cover` with Cover, Cover_FID, CoverType, gloss and shadow style inputs.
- Logo1Graphic and Logo2Graphic are separate children/inputs.
- `InfoDisplayStyle` supports `None` and `ArtistInfo`.
- ArtistInfo, MetaText and cover art each have independent visibility/layout branches and top margins.
- Cover art uses a dedicated size token and a content-preview cover type.
- `AllowTouch` / `eParam_TouchIntersectable` expose interaction separately from visibility.

The parent ConnectedDevices PBA maps Cover, PrimaryText, SecondaryText, MetaText, their FID inputs and both logo graphics. It authors `InfoDisplayStyle=ArtistInfo` and explicit primary/secondary/cover resource IDs. Radio and TV parent PBAs reuse the same MetaInfo widget.

## 5. VideoView: video, speedlock, progress and BML controls

The Video child in the MediaPlayer PBA is an `LT_VideoView`, not a generic video surface. Its PBW includes:

- A speedlock text class and a separate rectangle background.
- A continuous horizontal progressbar with MaxValue, Value and Progress inputs.
- A progress overlay with CurrentTime, RemainingTime, primary/secondary progress text and visibility/focus state.
- A `PanelBackground` child with popup panel type and navigation transparency.
- A Broadcast Markup Language (BML) child with its own visibility, size and position.
- A video asset child and a black-screen background.
- Five BML touch-button positions/icons (top, left, bottom, right, middle), each with FID and icon inputs.
- A popup-drag interaction model with touch-down coordinates, offsets, popup position and drag signals.
- Dedicated layout branches for video, speedlock, progress overlay, BML panel and touch buttons.

The ConnectedDevices PBA authors Video resource candidate `0x50000428`, enables Speedlock and the progress overlay, and initializes progress labels. TV applets reuse the same VideoView child with their own Video resource candidate (e.g. `0x50000427` in the available-stations PBA).

## 6. Cross-applet design-system conclusions

1. `LT_State_MediaPlayer` is a real reusable application-page root used by multiple unrelated applets.
2. The page's major regions are modular: Titlebar, List, MetaInfo and Video can be independently present or absent.
3. MediaEntry_1Row and MediaEntry_2Row are dedicated media list controls with cover/loading/gloss, playback, progress/buffer and optional frequency/download states.
4. MetaInfo is a separate media-detail panel with text hierarchy, cover, logos and ArtistInfo mode.
5. VideoView is a compound overlay/control surface with progress, speedlock, panel background, BML controls and touch-drag behavior.
6. This is strong evidence for an application visual system built from reusable semantic regions and specialized widget families, not a single fixed page layout.

## Exclusions and limits

- The PBA census also finds token references in dummy, selection-bar, Alexa and tile-root applets; these are not treated as actual MediaPlayer instances unless the parsed root is `LT_State_MediaPlayer`.
- No runtime screenshot was used. Exact pixel coordinates, colours, type sizes and resolved token values remain unverified.
- Resource IDs are recorded as FID candidates under the observed PBA parser contract; they are not assigned semantic names until joined to the relevant resource records.
- The report does not use Start Menu or SuperStack media widgets as visual references.

## Next steps

- Resolve MediaEntry cover and progress asset IDs against AssetDB.
- Decode MediaInfo cover-art and GraphicFrame materials, including gloss/shadow states.
- Trace VideoView's popup panel/background and BML touch assets to their original package resources.
- Compare the MediaPlayer-specific text classes with settings-page text classes to isolate truly global app typography from media-only roles.
