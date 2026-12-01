# MGU22 main climate app — automatic table asset reconstruction

## Source identity

Asset: `id8_climatePlayer_automatic`  
Source files: `widget.pbw`, `scene.pbx`, `meshes.res`, `meshes.res.attributes`, `bitmaps.res`, `bitmaps.res.ids`, `effects.res`, `effects.res.ids`  
Ramses build: **27.0.140**, GitHash **30966**.

This asset is referenced by `LT_Table_Climate_8_2_Automatic` in the inspected main climate PBA.

## Scene graph

Scene root: `AG_M / ID8_WIDGET_CLIMATEPLAYER_AUTOMATIC`.

Main children:
- `Image_Background`
- `DriverSide_upper`
- `DriverSide_lower`
- `Middle`
- `CoDriverSide_upper`
- `CoDriverSide_lower`
- `Image_Foreground`

The background and foreground are full-canvas 2880×960 quads. Four side airflow panels and the central windscreen panel use dedicated high-density meshes. The middle panel has its own scene scale and translation, distinct from the side regions.

## Geometry

| Mesh | Vertices | Triangles |
|---|---:|---:|
| `Image_BackgroundShape` | 4 | 2 |
| `DriverSide_upperShape` | 968 | 484 |
| `DriverSide_lowerShape` | 832 | 416 |
| `MiddleShape` | 968 | 484 |
| `CoDriverSide_upperShape` | 1012 | 506 |
| `CoDriverSide_lowerShape` | 832 | 416 |
| `Image_ForegroundShape` | 4 | 2 |

The four side panels are separate mesh regions rather than one monolithic painted bitmap. This is important for reproducing independent airflow levels and left-/right-hand-drive arrangements.

## Exact effect map

| Main TOC | Effect | Shader pair |
|---:|---|---|
| 0 | `fx_lines` | `fx_lines.vert/.frag` |
| 1 | `fx_ForegroundAutomatic` | `fx_ForegroundAutomatic.vert/.frag` |
| 2 | `fx_Background_Automatic` | `fx_Background_Automatic.vert/.frag` |

## Texture map

| TOC | Texture | Dimensions | Data index |
|---:|---|---:|---:|
| 0 | `tex_lines_bitmap` | 512×16 RGBA | 8 |
| 1 | `tex_glowGreen_bitmap` | 512×16 RGBA | 6 |
| 2 | `tex_glowBlue_bitmap` | 512×16 RGBA | 4 |
| 3 | `tex_glowBlue_s_bitmap` | 512×16 RGBA | 11 |
| 4 | `tex_foreground_bitmap` | 2880×960 RGBA | 10 |
| 5 | `tex_foregroundRHD_bitmap` | 2880×960 RGBA | 1 |
| 6 | `tex_amaturOff_RHD_bitmap` | 2880×960 RGBA | 3 |
| 7 | `tex_glowRed_s_bitmap` | 512×16 RGBA | 5 |
| 8 | `tex_glowGreen_s_bitmap` | 512×16 RGBA | 2 |
| 9 | `tex_amaturOff_bitmap` | 2880×960 RGBA | 0 |
| 10 | `tex_lines2_bitmap` | 512×16 RGB | 9 |
| 11 | `tex_amatur_bitmap` | 2880×960 RGBA | 7 |

## Main shader roles

### Background
`fx_Background_Automatic` uses active dashboard/seat artwork and two Off variants. The shader has an explicit `u_Left` input for left-/right-hand-drive selection, `u_OFF` for the Off state, and `u_opacity`. It selects the correct artwork and fades it into the Off artwork rather than relying on a separate static screenshot per configuration.

### Foreground
`fx_ForegroundAutomatic` chooses between LHD and RHD foreground art through `u_Left`, and suppresses the overlay when `u_OFF` is active. It also exposes opacity.

### Lines, gradients and glow
`fx_lines` combines:
- two line textures;
- green, blue and red glow textures and narrow-strip masks;
- theme-provided colors for upper/lower/central backgrounds, line colors and glow;
- intensity inputs `u_Intensity0…5`;
- progress, highlight/shining and central-vs-side region controls.

The shader uses distinct material inputs for the middle region and the upper/lower side panels. This allows airflow levels and central windscreen indication to use separate colour/gradient paths.

## PBW input graph

The automatic widget has six type-1 point-only curve records:
- `animCurveTU11` — input `Animation`, 3 keys.
- `animCurveTU1` — input `animCurveTU11`, 2 keys.
- `animCurveTU5` — input `Animation`, 2 keys.
- `animCurveTU7` — input `Animation`, 2 keys.
- `animCurveTU15` — input `LeftHandDrive`, 2 keys.
- `animCurveTU14` — input `LeftHandDrive`, 2 keys.

All six use tangent-type ID 1 and carry no type-2 tangent vectors. Their interpolation mode is not independently established; do not silently assume linear interpolation.

Logic nodes in the automatic asset also select left-/right-hand-drive intensity paths. The parent PBA exposes `LeftHandDrive`-related/runtime steering data through `SteeringWheelFID` and related inputs, but the exact mapping to the car's steering configuration needs separate validation.

## Parent parameters

The parent applet supplies level inputs for:
- driver upper/lower regions;
- co-driver upper/lower regions;
- windscreen region;
- recirculation;
- Off and OffText;
- animation enablement;
- steering-wheel feature identity, active and touchable status.

The names are verified applet-level interface fields. They are not direct proof of which SOME/IP signal or ECU provider supplies them.

## Evidence boundary

- Resource identities, exact main TOC indices, scene object graph, meshes, texture identities, samplers and shader source are recovered from OEM data.
- Left-/right-hand-drive artwork selection is explicit in the GLSL.
- Some logic-node operation semantics are inferred from cross-widget node signatures.
- The six point-only curve records have unknown interpolation semantics.
- Vehicle signal units, physical meanings and live values must be established from the parent HMI interface/runtime or signal catalog, not inferred from the shader names.
