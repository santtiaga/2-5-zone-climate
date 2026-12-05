# OEM ID8 application backgrounds: Stage, SuperStack and blur pipeline

**Research date:** 2026-12-05  
**Source build:** RAMSES 27.0.140 / GitHash 30966.  
**Primary source:** hydrated GitHub Actions artifacts `mgu22-global-id8` (run 46826041924, artifact 15578127287) and `mgu22-native-surfaces` (run 47047739846, artifact 15692285270). The extracted files were inspected from those artifacts; repository Git LFS pointer text alone was not treated as source payload.

## 1. The word “background” describes several different render systems

The source corpus confirms that the ID8 application visual system is layered, not a single background image.

| System | Role | Source/component | Rendering model |
|---|---|---|---|
| **StageBackground** | Global stage behind a running app | `StageBackground.pbw` → `id8_Background_Stage` | One large quad, vertical color gradient, three alpha/channel-driven spot masks, dim overlay, fade |
| **PanelBackground** | Foreground app chrome and panels | `PanelBackground.pbw` → selected panel delivery | Separate panel-family mesh/materials: body, corners, edges, shadows |
| **ColorBackground** | Color-picker/card surface | `ColorBackground.pbw` → `id8_colorbackground` | Two-UV quad, bitmap mask and three-color gradient |
| **SuperStackGradientBackground** | Dynamic LiveCar/SuperStack app background | `id8_livecar_superstack_gradientbackground` | Four external colors, three independently gated visual layers, scroll-area fade |
| **SuperStack blur** | Blurred offscreen content behind a SuperStack panel | `blur_superstack_background` + `blur_superstack_panel` | Copy pass, three horizontal/vertical Gaussian pairs, tinted screen-space panel sample |
| **Prototyping blur** | Separate blur prototype framework | `common/id8/prototyping_blur` | Four-pass/motion/window packages and shared ImageBlur GLSL family; source payload hydration still pending |

These systems must remain separate in the Native Shell. A blur panel is not the StageBackground; ColorBackground is not a universal app background; PanelBasic is not the global stage.

## 2. StageBackground — actual global app-stage shader

### 2.1 Selector contract

The common `StageBackground.pbw` exposes four named outputs, all driven by `eParam_StageType`:

| Output | Selector string |
|---|---|
| Home | `home` |
| List | `list` or `default` |
| Player | `player` |
| Dimmed | `dimmed` |

This is a confirmed PBW graph join. The selected output determines the stage composition; it is not a static background bitmap.

The Stage model delivery separately exposes mode/state vocabulary `Standard`, `MainMenu`, `Tablestack`, `Dimmed`, and palette tokens `Content_Background_B1`–`B6` plus V4 variants. Do not equate these asset-side state names with the four common PBW output names: the exact applet/provider mapping between them remains a separate join.

### 2.2 Scene and texture inputs

The Stage scene uses one four-vertex plane with:
- `a_Position`;
- `a_Color`;
- two independent UV attributes.

The scene binds three RGBA masks:

| Sampler | Bitmap | Size | Shader role |
|---|---|---:|---|
| `tex0` | `tex_floorspot_bitmap` | 1438×360 | Base background glow; alpha channel |
| `tex1` | `tex_floorspot1_bitmap` | 1439×360 | Home spot; green + blue channels and alpha |
| `tex2` | `tex_floorspot2_bitmap` | 1440×480 | Player/List spot; green channel and alpha |

These are masks/spot fields, not three finished background photographs. Their visible RGB appearance in a PNG preview must not be used as a substitute for the shader's channel interpretation.

Decoded payload SHA-256 values:
- `tex_floorspot_bitmap`: `e291ce65e0f789e5dc3b4360b41af8d0cd6bd5d1c1c383c3ca5a618d1d25007b`
- `tex_floorspot1_bitmap`: `e4c8aad2c97453739ed47806b438ec29342ef388602c41dd6988f4e5f1e30f3a`
- `tex_floorspot2_bitmap`: `4e7c62e452271e69c0efb56f218bd31f06ae92186b8b05b9270093baac64658c`

### 2.3 Fragment shader composition

The shader performs the following composition in order:

1. **Base gradient:** `mix(u_ColorB.rgb, u_ColorA.rgb, uv.y * 1.7)`.
2. **Background glow:** sample `tex0` at the independently scaled background-spot UV; use its alpha with `u_ColorGlow`, then composite over the gradient.
3. **Home spot:** derive the tint by mixing `u_Color_Spot_B` → `u_Color_Spot_A` with `tex1.g + tex1.b`; alpha is `tex1.a * u_intensity`.
4. **Player/List spot:** same color endpoints, but interpolation is driven by `tex2.g * u_ListSpot`; alpha is `tex2.a * u_intensity`.
5. **Composition selector:** `u_home` blends Player/List spot and Home spot.
6. **Dim layer:** overlay `u_ColorA.rgb` at 45% alpha multiplied by `u_dim`.
7. **Final visibility:** multiply alpha by `u_Opacity` and the vertex-generated fade.

The shader uses premultiplied-style RGB compositing in its `over()` helper. A browser port must preserve the order and alpha behavior rather than stacking three generic radial gradients.

### 2.4 Vertex geometry and fade

The vertex shader also contributes to the look:
- `uvBGSpot.y *= 2.0`;
- `uvHome.y` and `uvPlayerList.y` are multiplied by `2.66`;
- X geometry expands by `a_Color.r * (u_SizeX - 1)`;
- Z geometry expands by `a_Color.g * 959`;
- Player/List horizontal UV is scaled by `u_uv_mul`;
- the bottom/top stage fade input is `(u_SizeZ / 960 - uv.y) * 1000`.

Consequently the spot textures, UV remapping, geometry expansion and final fade are one coupled material. Stretching a captured PNG to screen size will not reproduce it.

### 2.5 Exact source file hashes

| Source | Bytes | SHA-256 |
|---|---:|---|
| Stage `widget.pbw` | 2,899 | `4c1f08fc8a0b5c68c33f52432474097503a1872bd38daf6f969395e1374313e1` |
| Stage `scene.pbx` | 2,154 | `854f3a15c7e5e296dc8883efc6e3fb47056098075229e90335b42b47a2fb7da5` |
| Stage `effects.res` | 3,998 | `8ba5d0229b28e764884055c1e92c5d367091bd16236784f418fac77629c944f9` |
| Stage `bitmaps.res` | 337,793 | `da0611cd4f26d13e7e99d7b1af8df010e18cc8f70211131d64bcceeceefd4ee1` |
| Extracted `fx_background.frag` | 1,685 | `1b98879ecb9eeefad2abcc1052dbdbb4bd9e6fbdbc6b206722e5573e4189741b` |
| Extracted `fx_background.vert` | 807 | `ce95a86ef31acf3a2afcb7db407dd5fa83d502bcbd45b4082cf4937bbceb6964` |

## 3. SuperStackGradientBackground — app-specific dynamic background

The separate delivery `id8_livecar_superstack_gradientbackground` is a generated model widget, not the global StageBackground.

Its PBW binds:
- four color inputs: `ID8_2_Content_Widget_BG_B1_V4` through `B4_V4`;
- state controls `Sport`, `Vehicle`, `XOffroad`;
- `Opacity`, `SizeX`, `SizeZ`;
- scroll-area direction, fade parameters and inverse world transform.

The vertex shader expands geometry using per-vertex color channels and computes scroll-area fade in transformed coordinates.

The fragment shader builds three independent visual contributions:
- **Vehicle layer:** `u_Color1`, vertical ramp, two masks, gated by `u_vehicle`;
- **Offroad layer:** another `u_Color1` ramp with shifted UV and its own masks, gated by `u_offroad`;
- **Bargraph layer:** three-stop `u_Color4` → `u_Color3` → `u_Color2` gradient, triangular and vertical masks, gated by `u_bargraph`.

The layers are alpha-composited with a custom `colMix`; the result receives opacity, a small procedural random/grain term (`0.006)) and scroll fade.

**Implication:** this app-specific background changes with vehicle/offroad/sport/bargraph state. It must not be generalized into the default app-stage background or copied as the Native Shell's universal gradient.

## 4. SuperStack blur — decoded production shader pipeline

Two distinct packages implement the blurred panel effect:

- `id8/widgetasset/blur_superstack_background` — generates the blurred offscreen image.
- `id8/widgetasset/blur_superstack_panel` — draws the visible panel using that image.

### 4.1 Background generation

The background PBW names seven ordered model passes:
1. `copy_pass`;
2. `blur_pass_1_horizontal`;
3. `blur_pass_1_vertical`;
4. `blur_pass_2_horizontal`;
5. `blur_pass_2_vertical`;
6. `blur_pass_3_horizontal`;
7. `blur_pass_3_vertical`.

The copy pass averages four diagonal source samples at offsets `(+1,+1)`, `(-1,+1)`, `(-1,-1)`, `(+1,-1)`, each weighted 0.25. It writes premultiplied RGB and opaque alpha.

The horizontal and vertical blur shaders use the same separable Gaussian kernel:
- center weight: `0.2270270270`;
- symmetric samples at offset `1.3846153846`, each weight `0.3162162162`;
- symmetric samples at offset `3.2307692308`, each weight `0.0702702703`.

That is a five-sample 1D convolution per axis (center plus two symmetric pairs), with texel spacing derived from `textureSize(tex0, 0)`. The PBX binds horizontal and vertical passes to alternating offscreen bitmap names:
- `superstack_offscreen_bitmap_vertical`;
- `superstack_offscreen_bitmap_horizontal`.

The scene contains three H/V pairs, i.e. three successive separable blur iterations after the copy stage. The PBW exposes explicit render-order ranks for the copy, H/V pass 1, pass 2 and pass 3; it also references `eParam_Pass2` and `eParam_Pass3`. The exact runtime gating/defaults for the later pairs should be preserved from the PBW graph before deciding they are always enabled.

### 4.2 Visible blur panel

The companion panel has one rectangle mesh and one shader. Its vertex shader transforms the surface into scroll-area space and computes two fade factors from:
- `u_scrollAreaFadeParameters`;
- `u_scrollAreaInvWM`;
- `u_fadeDirection`.

The fragment shader samples `tex0` in screen space using `gl_FragCoord.xy * u_invScreenSize`, multiplies the sampled color by `u_color`, and multiplies alpha by both scroll fade and `u_opacity`.

The PBW binds `u_opacity`, `u_invScreenSize`, `u_fadeDirection`, `u_scrollAreaFadeParameters` and `u_scrollAreaInvWM` to the corresponding widget inputs. The panel samples `superstack_offscreen_bitmap_vertical`, i.e. the final vertical buffer in the scene's ping-pong chain.

**This is actual offscreen blur + a separately tinted/clipped panel surface.** It is not a CSS blur filter applied to the panel's own rectangle.

### 4.3 Source hashes

| Source | Bytes | SHA-256 |
|---|---:|---|
| `blur_superstack_background/widget.pbw` | 1,469 | `a96135482c70d32d8259c64b7ab74d190ab7882f492f6b9d05be8b8313478985` |
| `blur_superstack_background/scene.pbx` | 4,708 | `c6924a8c3f9fec86c9c1b5eccfde95d01bba8e5eac3d7d89923a0f18074bc3d1` |
| `blur_superstack_background/effects.res` | 3,737 | `16f5d49b09b421f2a26a7f215c5d932954dfcf5571036bc39dd5e0f3a2684ec1` |
| `blur_superstack_panel/widget.pbw` | 936 | `8200e406bc436488aa4465c5db052084ae2c7e6b4a9b50403f2d4b8d2c539d18` |
| `blur_superstack_panel/scene.pbx` | 967 | `b432122a18526816855b515fb922e0c0fe9f26670bdf589e46fa1b6efcba81f2` |
| `blur_superstack_panel/effects.res` | 2,778 | `a2df1f909b76e05fe7c49157acf4cdb26f7f3f4e1aff0f977c8f973ff125c8ab` |

## 5. Prototyping blur is a different implementation family

The full filesystem contains `common/id8/prototyping_blur` with:
- `blur_buffer_4pass`;
- `blur_buffer_motion`;
- `blur_window`;
- `blit_default`;
- `scene_base`;
- `tablet_shadow`;
- common shaders `ImageBlurPassH1/H2`, `ImageBlurPassV1/V2`, `ImageBlurPass_vertex`, and `ImageBlurBlit_*`.

The four-pass and motion package resource files are represented by Git LFS pointers in the repository. Their exact shader code and PBW/PBX runtime graph were not hydrated in the artifacts inspected for this pass. The filenames establish a separate H/V prototype family, but do not prove that it is the pipeline used by the production SuperStack blur above.

A separate `blur_cover` and `test_imageblur` widget pair also exists in the common ID8 widgetasset tree. Do not conflate these with `blur_superstack_background` / `blur_superstack_panel`.

## 6. Implementation consequences for Native Shell

The correct browser architecture should have distinct layers:

1. **StageBackgroundRenderer** — the exact four-vertex stage plane, two UV streams, three mask textures, source-derived gradient/spot/dim/fade shader.
2. **PanelBackgroundRenderer** — existing per-panel material families and separate geometry branches.
3. **AppSpecificBackgroundRenderer** — only for a proven applet-specific component such as SuperStackGradientBackground; explicit state inputs and V4 color tokens.
4. **OffscreenBlurRenderer** — source capture → copy/downsample stage → ping-pong H/V blur passes → tinted panel sample with scroll clipping.
5. **ColorBackgroundRenderer** — separate color-picker gradient/mask surface.

Do not use one global CSS background for all of these. CSS may remain a clearly labeled fallback where WebGL/offscreen surfaces are unavailable, but it should not be mistaken for OEM parity.

## 7. Remaining joins

- Resolve Stage `Content_Background_B1_V4`–`B6_V4` values and provider precedence; the shader math is known, but final RGBA inputs are not.
- Join real applet PBA instances to `eParam_StageType`, `u_home`, `u_ListSpot`, `u_dim`, size and opacity values.
- Decode the runtime source framebuffer/capture timing and render-target dimensions used by SuperStack blur.
- Evaluate the PBW `eParam_Pass2` / `eParam_Pass3` graph to determine whether the second and third blur pairs are state-dependent.
- Hydrate and inspect the separate `prototyping_blur` LFS payloads before comparing their four-pass path with the production SuperStack blur.
- Recover blend/depth/cull and render-pass state for each background family.
- Validate the shader outputs against real OEM captures at the relevant display profile; no pixel-parity claim is made here.

## 8. Evidence boundary

**Confirmed from hydrated source:** Stage shader equations and three bitmap payloads; Stage PBW selectors; SuperStackGradientBackground shader/state inputs; production SuperStack blur pass topology, Gaussian weights, offscreen ping-pong names and blur-panel sampling/fade behavior.

**Partially joined:** applet-specific Stage state and palette providers; runtime blur buffer size and capture timing; pass2/pass3 activation.

**Unresolved:** prototyping_blur shader payloads and runtime use; exact final compositing state and pixel parity.
