# MGU22 StageBackground and PanelBasic shader/mesh decode (2026-12-03)

## Extraction result

Decoded the StageBackground, PanelBasic, PanelPopup, ColorBackground, GraphicFrame and DirectTouchButton compact mesh/effect resources with `tools/decode_ramses_27_compact_meshes.py`.

Workflow run: `46984704213`  
Artifact: `mgu22-native-surfaces`  
Artifact SHA-256: `95180ef3a6a8d2005d2a2e7d8995c9a3194bf283fcb8d41ca0eea1f964e4d1e7`

The export now contains named vertex/fragment GLSL pairs, decoded vertex attributes, mesh index arrays, and manifests joining semantic attribute IDs to the resource descriptors.

## StageBackground: exact shader behavior

Source:
`decoded-meshes/background/Stage/id8_Background_Stage/shaders/fx_background.frag`

The shader composes the stage in distinct passes:

1. Base gradient: interpolate `u_ColorB` to `u_ColorA` using `uv.y * 1.7`.
2. Background glow: use alpha from `tex0` as a mask for `u_ColorGlow`.
3. Home spot: use `tex1.g + tex1.b` as the interpolation factor between `u_Color_Spot_B` and `u_Color_Spot_A`; alpha is `tex1.a * u_intensity`.
4. Player/list spot: use `tex2.g * u_ListSpot` as the color interpolation factor and `tex2.a * u_intensity` as alpha.
5. Blend home versus player/list using `u_home`.
6. Composite the spot over the base gradient.
7. Apply a dim overlay from `u_ColorA` with alpha 0.45 scaled by `u_dim`.
8. Apply `u_Opacity` and a vertex-driven fade.

The vertex shader also proves that texture projections are not interchangeable:
- base spot UV is scaled vertically by 2;
- home/player-list UVs are scaled vertically by 2.66;
- player/list horizontal UV is scaled by `u_uv_mul`;
- `u_SizeX` and per-vertex color data alter plane X/Z positions;
- `u_SizeZ` controls the lower fade boundary.

**Important correction to naive image usage:** the shader does not simply draw all three source PNGs as full-color images. It uses the alpha channel of the first texture and selected green/blue channels plus alpha from the other two, then applies runtime color uniforms. The current CSS use of the original images is intentionally only a subtle approximation, not an exact shader reproduction.

## StageBackground mesh

The stage scene has one four-vertex plane mesh. Its decoded position coordinates are normalized to approximately X/Z 0–1. Its vertex color data carries additional per-vertex placement/offset values consumed by the vertex shader. This confirms that the apparent 2D light pools are projected from a parameterized stage plane, not three independently positioned CSS cards.

## PanelBasic: exact shader behavior

Source:
`decoded-meshes/panel/id8_panel_basic/shaders/fx_panel.frag`

The 256×256 panel bitmap is an RGB channel mask, not a finished visible panel texture:

- green channel weights the base color `u_ColorA`;
- red channel weights a middle layer, interpolating `u_ColorA` to `u_ColorB` according to `u_ContainerActive`;
- blue channel weights a highlight layer, interpolating `u_ColorA` to `u_ColorC` according to `u_ContainerActive`;
- output alpha is the sum of the three mask channels;
- alpha is reduced by opacity and navigation-transparency state;
- a separate 32×32 single-channel noise texture adds subtle material variation;
- the final RGB is gamma-adjusted with gamma 2.2.

This is strong evidence for a three-channel material reconstruction. Using `tex_panel_bitmap.png` directly as a flat background would be incorrect.

The PanelBasic scene contains distinct meshes for:
- panel body;
- top and bottom cut-corner shapes;
- left/right edge strips;
- navigation-selection shadow;
- side shadows;
- main-menu ear shadows.

The main panel is four vertices; the cut corners are seven vertices each; edge and shadow meshes are separate. The shader/effect manifest includes `fx_panel`, top/bottom panel corner effects, edge, side shadow, main-menu shadow and navigation-selection shadow.

## PanelPopup

The decoded scene confirms a separate main tile, left and right triangle/cut-corner assemblies, all-edges surface and shadow. Its material family uses separate tile/noise/edge/corner/shadow textures and shader effects. Do not reuse the PanelBasic DOM structure as if every popup were the same panel type.

## DirectTouchButton

The decoded shader `fx_background.frag` interpolates between light/dark small-button colors and a second large-button color pair using `u_large`, then applies opacity and scroll fading.

The segmented indicator shader uses three textures and independent segment/active/disabled/highlight/shadow/glow parameters. It is not a static icon or a single border.

## Browser implementation status

- Original StageBackground texture PNGs are committed under `web-preview/assets/id8-stage/`.
- `web-preview/mgu22-ui-oem-stage.css` applies them as a low-opacity visual approximation.
- The CSS is explicitly not presented as an exact shader port.
- The native application shell and old climate app/runtime remain separate.

## Next steps

1. Recover actual StageBackground uniform values for a normal application page, especially `u_ColorA/B/Glow`, `u_Color_Spot_A/B`, `u_intensity`, `u_home`, `u_ListSpot`, and `u_dim`.
2. Join PanelBackground applet/PBA instances to the actual `u_ColorA/B/C`, opacity, container-active and navigation-transparency values.
3. Generate isolated RGB channel masks from `tex_panel_bitmap` and use them with the recovered colors to build the panel's three-layer material.
4. Decode CTM bounds/UVs for panel body, corners, edge and shadows; map them to CSS/SVG geometry with evidence-backed dimensions.
5. Port the StageBackground GLSL to a small browser WebGL layer only after the actual StageType and uniform values are known; otherwise keep the labelled CSS approximation.


## Full Color Registry: additional panel/stage candidates

The full 948-entry `colorregistry.ptc` was hydrated and converted to its readable key/value representation. The following entries are relevant candidates by semantic name:

| Registry key | RGBA |
|---|---|
| `ID8_2_Panel_Widget_Abdecker_B1` | `#1B26334D` |
| `ID8_2_Panel_Widget_Abdecker_B2` | `#1B26334D` |
| `ID8_2_Panel_Widget_Abdecker_B3` | `#1B263300` |
| `ID8_2_Content_Panel_Widget_Edges_E13` | `#4A5768FF` |
| `ID8_2_Content_Panel_Add_Widget_BG_B1` | `#698AAD66` |
| `ID8_2_Content_Panel_Add_Widget_BG_B2` | `#3C5A7866` |
| `ID8_2_Content_Panel_Add_Widget_BG_B3` | `#253D5666` |
| `Content_Widget_Spot2` | `#FFFFFFFF` |
| `Content_Widget_Spot3` | `#FFFFFFFF` |
| `Content_ContainerActive` | `#FFFFFFFF` |
| `Content_Global_Shadow` | `#000000FF` |
| `Content_Dimmer` | `#000000CC` |
| `Content_AmbientLight_Preview_Background_C2` | `#10131FFF` |

These are **semantic candidates only**. The suffixes B1/B2/B3 and the Panel_Widget/Panel_Add_Widget names make the first groups relevant to panel material research, but the current PBA parser has not yet joined them to the exact `PanelBasic.u_ColorA/B/C` or StageBackground uniform inputs. The white Spot2/Spot3 entries may be related to spot colors, but no direct FID-to-uniform join has been established. Do not silently use these as confirmed shader values.


## StageBackground browser layer correction

After reading the actual fragment shader, the browser approximation was narrowed to the always-sampled `tex0` alpha mask (`tex_floorspot_bitmap`) with a restrained white tint. The Home and Player/List textures (`tex1` and `tex2`) remain stored as source assets but are not overlaid in the generic shell until the active applet's `StageType`, `u_home`, `u_ListSpot`, spot colors and intensity are joined. This avoids treating the RGB channels of shader data textures as if they were finished full-color images.
