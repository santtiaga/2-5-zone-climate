# StageBackground runtime interface follow-up — 2026-12-03

## Evidence source

This follow-up was checked against the successful GitHub Actions artifact `mgu22-global-id8` (run 46826041924, artifact 15578127287) and the successful `mgu22-native-surfaces` artifact (run 46986767319, artifact 15663806854; later refreshed by run 47047739846, artifact 15692285270). The extracted files include hydrated LFS payloads; this is stronger evidence than the Git LFS pointer entries in the repository.

Relevant recovered files:
- `ivi/common/id8/widget/StageBackground.pbw`
- `id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/widget.pbw`
- `id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/scene.pbx`
- `id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/effects.res`
- decoded shader `fx_background.frag`
- `ivi/common/id8/widget/PanelBackground.pbw` and corresponding PanelBasic delivery.

## 1. StageBackground PBW selector graph

The decoded common `StageBackground.pbw` has four named outputs:
- `Home`
- `List`
- `Player`
- `Dimmed`

All four are derived from `eParam_StageType`. The string selectors present in the graph are `home`, `list`, `default`, `player`, and `dimmed`. The List output has an explicit two-branch selector for `list` and `default`.

This confirms the stage widget is a stateful renderer selected by a stage-type parameter, not one static backdrop. It does **not** reveal the runtime value supplied by each applet instance.

## 2. Stage delivery and shader interface

The hydrated Stage delivery's widget strings identify a generated model widget (`eWidgetType_Generate` / `eWidgetType_Model`) with a `scene.ptx` resource and model root ID. The delivery exposes the following named state/parameter vocabulary:

- Modes/states: `Standard`, `MainMenu`, `Tablestack`, `Dimmed`
- Stage palette: `Content_Background_B1` through `Content_Background_B6`, with corresponding `_V4` variants
- Stage controls: `SpotBrightness`, `Dimmed`
- Shader uniforms: `u_ColorA`, `u_ColorB`, `u_ColorGlow`, `u_Color_Spot_A`, `u_Color_Spot_B`, `u_dim`, `u_home`, `u_SizeX`, `u_SizeZ`, `u_intensity`, `u_ListSpot`, `u_uv_mul`, `u_Opacity`
- Named animation/mix signals: `anim_standard_mul`, `anim_standard_add`, `anim_tablestack_mul`, `anim_tablestack_add`, `player_mix`, `list_mix`, `list_opa`, `clamp3.outputR`

The PBX scene names three spot bitmap inputs:
- `tex_floorspot_bitmap`
- `tex_floorspot1_bitmap`
- `tex_floorspot2_bitmap`

The scene connects these texture resources to the fragment shader as `tex0`, `tex1`, and `tex2`. Earlier shader inspection identifies separate alpha/channel-driven background glow, Home spot, and Player/List spot contributions. The exact channel-to-semantic mapping should be preserved from the fragment shader source when implementing the renderer; do not infer it from texture filenames alone.

The Stage mesh is a normalized four-vertex plane with position, color and two texture-coordinate attributes. The background's apparent lighting fields are shader compositing on this plane, not individual CSS cards or independent HTML radial gradients.

## 3. What is now confirmed versus unresolved

**Confirmed from hydrated source:**
- StageBackground is selected through `eParam_StageType`.
- Its common PBW has Home/List/Player/Dimmed outputs.
- The Stage delivery supports Standard/MainMenu/Tablestack/Dimmed named modes.
- The delivery contains three floor-spot bitmap inputs, a dedicated fragment shader and a four-vertex mesh.
- Its shader interface includes separate base colors, glow colors, spot colors, opacity, dimming, intensity, list spot and size/UV controls.
- The source contains V4 and non-V4 background palette names.

**Partially joined:**
- Which concrete applet contexts select Standard versus Tablestack or other states.
- Whether `MainMenu` mode is ever used in the running-app chrome versus launcher-only contexts.
- Exact runtime values for `Content_Background_B1_V4` through `B6_V4`.
- Runtime source/provider for `SpotBrightness`, `Dimmed`, `eParam_StageType`, and the mix/animation signals.
- Per-applet opacity and size overrides.

**Not yet proven:**
- A complete real applet PBA binding chain from an application state through StageBackground controller/proxy to all shader uniforms.
- A single universal palette for every ID8 applet.

## 4. Implications for Native Shell

Do not replace the global stage with a static image or generic radial CSS gradients and call it OEM. The next browser renderer should model the StageBackground shader as a separate layer with explicit inputs:

1. stage type / selected composition;
2. base gradient palette;
3. background glow mask and tint;
4. Home spot mask and colors;
5. Player/List spot mask and colors;
6. dim overlay;
7. opacity and animation/mix controls.

For the first accurate application-shell baseline, prioritize the confirmed non-launcher Standard state and compare it with real running-app captures. Keep MainMenu/Tablestack as separate modes until their applet consumers are proven. CSS may remain as a fallback, clearly marked provisional.

## 5. Next source joins

1. Trace the StageBackground imports and proxies into real application PBA files and recover the actual stage type/state provider.
2. Resolve `Content_Background_B1_V4`–`B6_V4` against the HMI system color registry and any runtime color update mechanism. Do not substitute similarly named DIDUI PTC entries without a proven provider relationship.
3. Resolve `SpotBrightness`, `Dimmed`, `u_ListSpot`, `player_mix`, `list_mix` and opacity/size inputs to their provider and animation sources.
4. Preserve shader source, mesh metadata, texture manifests and source hashes alongside the research report.
5. Only then port the shader to WebGL and compare the result against a running-app reference.

## Scope

This work concerns the visual system of running MGU22 applications. Start Menu and launcher tiles are not the target; their named states are retained only as distinct source variants to avoid accidentally applying them to application chrome.
