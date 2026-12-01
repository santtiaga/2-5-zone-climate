# MGU22 main climate app — manual table asset reconstruction

## Source identity

Asset: `id8_climateplayer_manual`  
Source files: `widget.pbw`, `scene.pbx`, `meshes.res`, `meshes.res.attributes`, `bitmaps.res`, `bitmaps.res.ids`, `effects.res`, `effects.res.ids`  
Ramses build: **27.0.140**, GitHash **30966**.

The source is used by the manual climate-table component family referenced from `st_car_climate_2023_main_player_haxn.pba`. Unlike `LT_Slider_ClimateRound`, this manual table is part of the inspected main applet topology.

## Scene graph

The scene is rooted in a full-canvas transform:
- root translation: `[1440, 0, 480]`;
- source coordinate canvas: `2880 × 960`;
- `Grid` child translation Z: approximately `+37.89495`;
- major groups: `Seats`, `Grid`, `Airstreams`, `Buttons`.

Airstream objects:
- `Flow_TopLeft`
- `Flow_TopRight`
- `Flow_BottomLeft`
- `Flow_BottomRight`
- `Flow_Middle`

Button objects:
- `ButtonTopLeft`
- `ButtonTopRight`
- `ButtonBottomLeft`
- `ButtonBottomRight`

Right-side airflow groups are mirrored in X. Lower airflow/button groups have the corresponding lower-side Z orientation. These are explicit scene transforms, not visual guesses.

## Mesh geometry

| Mesh | Vertices | Triangles |
|---|---:|---:|
| `SeatsShape` | 4 | 2 |
| `GridShape` | 4 | 2 |
| `Flow_TopLeftShape` | 896 | 448 |
| `Flow_TopRightShape` | 896 | 448 |
| `Flow_BottomLeftShape` | 1024 | 512 |
| `Flow_BottomRightShape` | 1024 | 512 |
| `Flow_MiddleShape` | 4028 | 2014 |
| Four button shapes | 4 each | 2 each |

The airflow layers are real high-density meshes, not simple CSS lines or SVG gradients. The exact float32 position/UV/index arrays are included in the companion research archive.

## Exact effect identity map

All five effect names were joined to the main TOC and their extracted GLSL by resource hash:

| Main TOC | Effect | Shader pair |
|---:|---|---|
| 0 | `fx_Seats` | `fx_Seats.vert/.frag` |
| 1 | `fx_Airflow_Manuell_Middle` | `fx_Airflow_Manuell_Middle.vert/.frag` |
| 2 | `fx_Airflow_Manuell` | `fx_Airflow_Manuell.vert/.frag` |
| 3 | `fx_ManuellButtons` | `fx_ManuellButtons.vert/.frag` |
| 4 | `fx_Grid` | `fx_Grid.vert/.frag` |

## Main texture map

The resource IDs are joined to the main bitmap TOC, not assumed from payload order.

| TOC | Bitmap | Dimensions | Data index |
|---:|---|---:|---:|
| 0 | `tex_SeatsHybridVentilation_bitmap` | 2880×960 | 1 |
| 1 | `tex_SeatsHeatPressed_bitmap` | 2880×960 | 4 |
| 2 | `tex_Seats_bitmap` | 2880×960 | 8 |
| 3 | `tex_OffMehrzonig_bitmap` | 2880×960 | 19 |
| 4 | `tex_Segment_Two_bitmap` | 682×340 | 15 |
| 5 | `tex_OffEinzonig_bitmap` | 2880×960 | 7 |
| 6 | `texGlow_bitmap` | 245×220 | 21 |
| 7 | `texButton_bitmap` | 245×220 | 14 |
| 8 | `stripes1_bitmap` | 512×512 | 20 |
| 9 | `ManuellMiddleBG_bitmap` | 1024×512 | 23 |
| 10 | `fx_glow1_g_bitmap` | 512×512 | 9 |
| 11 | `stripes3_bitmap` | 512×512 | 24 |
| 12 | `WI_Texture2d4_bitmap` | 1024×512 | 6 |
| 13 | `fx_mainGlow1_windshield_green_bitmap` | 1024×512 | 5 |
| 14 | `fx_mainGlow1_windshield_red_bitmap` | 1024×512 | 17 |
| 15 | `WI_Texture2d3_bitmap` | 1024×512 | 12 |
| 16 | `fx_glow1_b_bitmap` | 512×512 | 16 |
| 17 | `fx_glow1_r_bitmap` | 512×512 | 22 |
| 18 | `texBG_bitmap` | 512×512 | 10 |
| 19 | `fx_glow2_b_bitmap` | 512×512 | 0 |
| 20 | `fx_glow2_g_bitmap` | 512×512 | 13 |
| 21 | `fx_mainGlow1_windshield_blue_bitmap` | 1024×512 | 2 |
| 22 | `tex_Segment_One_bitmap` | 682×340 | 18 |
| 23 | `fx_mainGlow2_windshield_blue_bitmap` | 1024×512 | 3 |
| 24 | `fx_mainGlow2_windshield_green_bitmap` | 1024×512 | 11 |

## Material and sampler bindings

### Seats
`fx_Seats` uses:
- `tex_Seats_bitmap` → `tex`
- `tex_OffEinzonig_bitmap` → `tex2`
- `tex_OffMehrzonig_bitmap` → `tex3`
- `tex_SeatsHeatPressed_bitmap` → `tex4`
- `tex_SeatsHybridVentilation_bitmap` → `tex5`

The shader combines the normal seat artwork with Off artwork and distinct heating/ventilation/hybrid/pressed overlays. `u_zone` selects the two-zone variant, `u_off` gates Off artwork, and side-specific heating/ventilation inputs select the relevant masks. This explains why Off single-zone and Off multi-zone use separate bitmaps.

### Grid
`fx_Grid` uses:
- `tex_Segment_Two_bitmap` → `tex`
- `tex_Segment_One_bitmap` → `tex1`

The shader samples the two segment masks and blends the one-/two-segment artwork according to the zone configuration.

### Manual airflow, four corners
`fx_Airflow_Manuell` uses:
- `texBG_bitmap` → `texBG`
- `fx_glow1_g_bitmap` → `glow1_g`
- `stripes1_bitmap` → `texStripes1`
- `stripes3_bitmap` → `texStripes2`
- `fx_glow2_g_bitmap` → `glow2_g`
- `fx_glow1_b_bitmap` → `glow1_b`
- `fx_glow1_r_bitmap` → `glow1_r`
- `fx_glow2_b_bitmap` → `glow2_b`

Each corner object receives its own seat-zone active and touch-feedback inputs. The shader receives five intensity selectors, a progress value, active-state gate, highlight/touch gate and highlight intensity. The right-side scene objects are mirrored variants of the same shader/resource family.

### Windscreen airflow
`fx_Airflow_Manuell_Middle` is a separate effect with its own textures:
- `ManuellMiddleBG_bitmap` → `texBG`
- `fx_mainGlow1_windshield_green_bitmap` → `glow1_g`
- `WI_Texture2d3_bitmap` → `texStripes1`
- `WI_Texture2d4_bitmap` → `texStripes2`
- `fx_mainGlow2_windshield_green_bitmap` → `glow2_g`
- `fx_mainGlow1_windshield_blue_bitmap` → `glow1_b`
- `fx_mainGlow1_windshield_red_bitmap` → `glow1_r`
- `fx_mainGlow2_windshield_blue_bitmap` → `glow2_b`

The middle layer has a dedicated windscreen-active input, touch-feedback input and five intensity uniforms.

### Buttons
`fx_ManuellButtons` uses `texButton_bitmap` and `texGlow_bitmap` to build the button frame and glow state.

## PBW parameters and graph bindings

The child exposes:
- `Animation`
- `AnimationLevelLeft`
- `AnimationLevelRight`
- `AnimationLevelWindscreen`
- `LeftUpperSeatActive`, `RightUpperSeatActive`
- `LeftLowerSeatActive`, `RightLowerSeatActive`
- `WindscreenActive`
- `LeftSeatHeating`, `RightSeatHeating`
- `LeftSeatVentilation`, `RightSeatVentilation`
- `2ZoneClimate`
- `Off`, `Opacity`, `HighlightIntensity`
- side-specific touch-feedback and pressed inputs
- external theme color inputs (for example the ID8 Climate PR/A1/A2/A3 theme colors and white line color).

Graph nodes `intensity1…5` compare `AnimationLevelLeft` against levels 1…5; `intensity16…20` similarly use `AnimationLevelRight`. The PBW nodes are type 12; cross-widget comparison supports interpreting type 12 as equality, so these are inferred one-hot level selectors.

`AnimationAirflows` is a separate point-only type-1 curve driven by `Animation`, connected to `u_Progress`. Its interpolation mode is not independently established.

## Important binding nuance

Several color uniforms are not directly bound to one color or one scalar. The PBX contains nested color-selection expressions which choose OFF/ON variants based on the seat-zone active flag, and choose a PR stroke/highlight variant based on the corresponding touch-feedback flag. A flat “uniform ← parameter” summary would lose these branches and produce the wrong states. The companion research archive preserves the decoded PBX and shaders.

## Evidence boundary

- Binary resource names, TOC identities, mesh arrays, scene transforms, sampler connections and shader sources are recovered from the OEM files.
- Type-12 equality interpretation is cross-widget inferred from named uses.
- Type-1 curve interpolation remains unknown.
- The PBA field names are verified applet interface names. Their vehicle signal mapping, unit interpretation and exact runtime values are not identified by these graphic resources alone.
