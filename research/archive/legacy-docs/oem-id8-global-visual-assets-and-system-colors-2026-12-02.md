# Global ID8 visual assets and system colour registry — verified extraction — 2026-12-02

## Verified artifact

The corrected temporary workflow completed successfully:
- Run: 46754517056
- Artifact: mgu22-global-id8
- Artifact ID: 15542784409
- Downloaded and unpacked; inner payload contains 3,712 files and occupies approximately 34 MiB uncompressed.

GitHub Actions logs explicitly report FOUND for system_colorregistry.pbc and all corrected nested delivery directories. The ZIP manifest independently confirms the registry and package payloads are present. This closes the previous packaging defect.

## General system colour registry

system_colorregistry.pbc is a compact 253-byte binary registry. Its printable keys are COLOR_BLACK, COLOR_BLACK_TRANSLUCENT, COLOR_BLUE, COLOR_GREEN, COLOR_RED, COLOR_WHITE, COLOR_YELLOW, COLOR_GRAY25, COLOR_GRAY50 and COLOR_GRAY75.

Each entry serializes a name, a small enum field (observed value 0 in these entries) and a 4-byte fixed-width colour payload. The raw payload bytes by key are:
- COLOR_BLACK: FF 00 00 00
- COLOR_BLACK_TRANSLUCENT: 00 00 00 00
- COLOR_BLUE: FF FF 00 00
- COLOR_GREEN: FF 00 FF 00
- COLOR_RED: FF 00 00 FF
- COLOR_WHITE: FF FF FF FF
- COLOR_YELLOW: FF 00 FF FF
- COLOR_GRAY25: FF 3F 3F 3F
- COLOR_GRAY50: FF 7F 7F 7F
- COLOR_GRAY75: FF BE BE BE

These are stored bytes, not yet assigned a confirmed channel ordering. Do not silently relabel them RGBA/ARGB until the consuming API or shader-side conversion is identified. The general registry is a small base colour vocabulary; it is not the complete ID8 design palette.

## Stage background — global HMI surface

deliveries/background/Stage/id8_Background_Stage is a scene-based background with fx_background and uniforms/attributes including u_SizeX, u_SizeZ, u_uv_mul, u_Opacity, u_ListSpot, u_intensity, u_home, u_dim, u_ColorA, u_ColorB, u_ColorGlow, u_Color_Spot_A and u_Color_Spot_B. The scene references floor-spot textures (tex_floorspot, tex_floorspot1, tex_floorspot2).

The PBW exposes states Standard, MainMenu, Tablestack and Dimmed; background variants Content_Background_B1 through B6 and V4 counterparts; plus SpotBrightness, SizeX and SizeZ parameters. Embedded animation identifiers include anim_standard_mul/add, anim_tablestack_mul, player_mix and list_mix. This is strong evidence for a stateful, parameter-driven global stage background rather than a static wallpaper.

## SuperStack gradient and sport-instruments background

SuperStackGradientBackground is a scene/material-driven background with u_OffsetX, u_OffsetZ, u_opacity, u_vehicle, u_offroad, u_bargraph and four colour inputs u_Color1..u_Color4. It also exposes scroll direction/fade parameters and inverse world transform. Its asset name and bindings explicitly identify LiveCar superstack usage.

SuperstackSportinstruments is a separate scene with fx_bg_superstack_sportinstruments and parameters for two colours, strength, opacity, size and scroll fade. Its PBW binds named Sportanzeigen WSP1/WSP2 content states. This illustrates that shared SuperStack backgrounds are parameterized by app/content state.

## Reusable GraphicFrame and IC background

graphicframe includes multiple packages: base, shadow, IC, gloss and gloss_IC variants. The primary scene names shadowstyle1, shadowstyle2, shadowstyle3, sstyle4_t, base and FrameTriPixBase1/FrameDuePixBase elements. Materials expose size, colour, opacity, container-active and overlay parameters. This is a reusable frame/shadow component family with multiple visual treatments, not one monolithic bitmap.

ic_widget_background contains galleryFocus_Dimmer and galleryFocus_Grid shapes, with fx_dimmer and fx_grid shaders. It binds IC_Pattern_BG_01..04 and Content_Global_Shadow resources, with Gallery and Composition state inputs. This is a second example of a shared visual component composed from multiple meshes, textures and state-driven uniforms.

## Colorbackground component

colorbackground/id8_colorbackground contains a colorpicker shape/material with u_Color1, u_Color2, u_Color3, opacity, size, scroll-fade parameters and blend thresholds u_blendAAStart, u_blendABEnd, u_blendBCStart, u_blendBCEnd, u_blendCDStart and u_blendCDEnd. The PBW maps these to ColorA, ColorA2 and ColorB parameters. This establishes a configurable gradient/card background primitive with explicit multi-stop blend controls.

## PowerGauge SuperStack — dynamic data-driven component

PowerGauge/Superstack exposes reusable shapes Base, Rail, Band_Shadow, Band_PeakPointer_HL, Band and PeakPointer. Materials use size, multiple colour channels, opacity, progress, temperature, pattern adjustment, glow visibility and progress-gap/balance parameters. PBW properties include Opacity, Temperature, CurrentValue, DragValue, SizeX and SizeZ, with bindings to Bargraphs B1–B8, G1–G2, S1–S2, R1–R2, P1–P2 and Sportanzeigen T1/T2.

This is a clear example of a reusable visual component whose geometry/material state is driven by application data. It is not climate-specific and is directly relevant to recreating other ID8 meters, indicators and cards.

## RAMSES tooling lead

BMW Car IT publishes the RAMSES renderer source at https://github.com/bmwcarit/ramses. Its public documentation (version 27.0.130) describes offline GLSL-to-effect compilation with ramses-effect-from-glsl-shader, which emits a .res resource file plus an effect-ID sidecar, and resource packing via ramses-resource-packer. The ID8 asset payloads identify RAMSES version 27.0.140, so the public SDK is a strong tooling lead but compatibility with the exact MGU build is not yet proven.

Relevant references:
- https://bmwcarit.github.io/ramses/GLSLToEffectResource.html
- https://bmwcarit.github.io/ramses/ResourcePacker.html
- https://github.com/bmwcarit/ramses

The docs establish the official resource/effect build pipeline, but do not by themselves prove that the public SDK can directly decode BMW's PBW/PBX wrapper files or the packaged wbitmaps.res payloads. Next step is to test the closest SDK version and inspect the file headers/loader compatibility before attempting an icon atlas export.

## Next steps

1. Resolve the 4-byte colour channel order by tracing the PBC consumer or matching a known shader uniform; record the exact conversion and all other system palette registries.
2. Decode numeric values and enum semantics from PBC/PBV/PBConst resources; the names alone do not provide actual runtime values.
3. Build a minimal RAMSES SDK compatibility test for the 27.0.140 resource payloads using the public 27.0.130 tooling/source as a reference.
4. Extract scene/shader metadata for Stage, GraphicFrame, IC background, colorbackground and PowerGauge into a machine-readable visual component catalogue.
5. Find the general ID8 app-level OAP descriptions and join them to shared PBW assets, instead of treating the recovered OAP system-update description as the whole application set.

## Confidence

- High: artifact ID/run success, 3,712-file payload, presence of the registry and nested visual packages, exact visible colour keys/raw bytes, PBX/PBW identifiers and state/uniform names.
- Medium: architectural interpretation of Stage/GraphicFrame/IC/colorbackground/PowerGauge as reusable visual components, corroborated by their widget structure and parameter bindings.
- Not established: colour channel order, numeric enum values, shader equations, pixel-perfect visual output, public SDK compatibility with RAMSES 27.0.140, or complete global application/navigation coverage.