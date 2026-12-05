# MGU22 three-panel WebGL reconstruction: PBW recovery checkpoint

Date: 2026-12-04  
Branch: `research/mgu22-resource-id-joins`  
Scope: read-only recovery and structural inspection of the original panel payload artifact. No Native Shell, legacy app, or OEM source assets changed.

## Source recovery

Recovered and inspected the existing GitHub Actions artifact `mgu22-native-surfaces` (workflow run `47052080446`, artifact `15693605316`, 32,116,321 bytes). The archive contains the original common-widget `PanelBackground.pbw`, decoded PBW graph JSON, the three panel-delivery source payloads, decoded meshes, shaders, and bitmaps.

The common widget source is the actual 4,183-byte PBW payload, not the Git LFS pointer. SHA-256 from the earlier pointer is `8956fdd3fd67b97047401baa1c889773eba9c9f0366b10f2167f37ce82315dd3`.

The artifact also contains:
- `source/ivi-widget/PanelBackground.pbw`
- `decoded-pbw/PanelBackground.json`
- `source/widgetasset/deliveries/panel/id8_panel_basic/{widget.pbw,scene.pbx,...}`
- `source/widgetasset/deliveries/panel/id8_panel_selectionbar/{widget.pbw,scene.pbx,...}`
- `source/widgetasset/deliveries/panel/id8_panel_functionbar/{widget.pbw,scene.pbx,...}`
- decoded mesh/effect/bitmap payloads under `decoded-meshes/panel/` and `decoded-bitmaps/`

## Common PanelBackground PBW findings

The common `PanelBackground.pbw` declares the following runtime parameter contract (names preserved as authored):

- `Opacity`, `Composition`, `ContainerActive`
- `SizeX` / `eParam_WidgetWidth`, `SizeZ` / `eParam_WidgetHeight`
- `PanelWidthAdjustment`, `PanelHeightAdjustment`
- `SelectionPanel`, `PanelEdgesOnly`, `PanelBackgroundOpacity`
- `ShadowVisible`, `ShadowRight`, `ShadowLeft`, `ShadowEarRight`, `ShadowEarLeft`, `ShadowSelectionNavi`
- `ShadowWidth`, `ShadowStrength`, `CornerRight`, `CornerLeft`, `CornerRightVisible`, `CornerLeftVisible`, `CornerSizeZ`
- `NavigationTransparency`, `SecondLevel`, `OffsetX`

The two named PBW logic nodes are confirmed:
- `CornerRight`: right-corner visibility is gated by both widget width and widget height against the named minimum-size constants, then by `eParam_CornerRightVisible`.
- `CornerLeft`: equivalent independent left-corner gate using its own named minimum-size constants and `eParam_CornerLeftVisible`.

The actual numeric values for `List_Panel_RightCornerVisible_minSizeX/Z` and `List_Panel_LeftCornerVisible_minSizeX/Z` are not present in this artifact. They must not be guessed.

## Delivery widget PBW graph findings

The original asset-delivery `widget.pbw` files were structurally parsed from the artifact:

| Delivery | Named logic nodes | Confirmed graph details |
|---|---:|---|
| PanelBasic | 17 | Visibility comparisons use zero; corner opacity is gated by `Opacity` and side visibility; corner-size multiplier is exactly `1.8333333730697632` |
| SelectionBar | 26 | Independent Player and List color-fader branches; MenubarLeft/MenubarRight routing; embedded gamma values `2.2`; corner-size multiplier `0.903333306312561`; named translation input `selectionbar_translateX` |
| Functionbar | 24 | Independent first/second-level shadow transparency branches; OffsetX sign inversion; NavigationTransparency gates; corner-size multiplier is exactly `1.8300000429153442` |

These are graph-level facts, not permission to invent missing runtime inputs. In particular, SelectionBar's Player/List faders must remain separate branches.

## Scene material joins

The source `scene.pbx` files independently confirm the seven authored scene mesh/material branches in each delivery. The research manifest `scene-material-bindings.json` retains the exact mesh → scene material slot → effect joins.

Important source sampler/resource families found in the scene payloads:

- PanelBasic: panel mask/noise, corner, edge, side-shadow, main-menu-shadow, and navigation-selection-shadow resources.
- SelectionBar: tile/noise, menubar mask and WI texture resources, triangle/menubar-triangle, edge, and outer-shadow resources.
- Functionbar: panel mask, edge, navigation-triangle, main-menu-ear shadow, and separate first-/second-level left-shadow resources.

Do not collapse the two corner variants, the menubar variants, or the Functionbar shadow levels into one generic pass.

## Correction to the existing WebGL lab

The current `web-preview/mgu22-panel-materials-lab.js` and native partial renderers are not full scene reconstructions. They draw only the primary mesh in each delivery (1 of 7) and bypass auxiliary material branches.

The current lab's numeric slider defaults (`SizeX=600`, `SizeZ=60)), Functionbar dimensions, and SelectionBar `correctionSteps=2.118067` are not proven by the recovered PanelBackground PBW or the available PBA instances. They must not be presented as OEM runtime defaults. The gamma value 2.2 in the SelectionBar fader graph and the corner multipliers listed above are supported by the PBW graph.

## Current evidence boundary

Confirmed:
1. Original PanelBackground PBW bytes and graph are recovered.
2. All three original delivery widget PBWs and scene PBXs are present in the artifact.
3. Three seven-branch mesh/effect joins are recorded in `scene-material-bindings.json`.
4. Decoded geometry, original shader sources and bitmap resources are present in the artifact.

Still unresolved:
1. The numeric values behind the four named minimum-corner-size constants.
2. The actual applet/PBA instance values for the three panel widgets (width, height, opacity, composition, colors, shadows, menubar state, second-level state, and offsets).
3. Complete per-material sampler/texture bindings and node transforms/render order for a faithful composite.
4. A browser-rendered validation image of each complete composition.

The downloaded artifact's `decoded-pba/` set contains applet instances for other widgets, but no PanelBackground instance supplying these three panel runtime values. The `PanelBackground.pbw` declaration alone does not provide those values.

## Next implementation gate

Before producing a claimed OEM-accurate full WebGL composition:
1. Join the four minimum-size constants from their actual registry source.
2. Recover the real PanelBackground instance/PBA inputs for each target composition.
3. Complete scene material sampler, transform, blend/depth and draw-order joins from the PBX/effect data.
4. Build a test harness that draws all seven original meshes per composition, with separate fader/menubar/second-level branches.
5. Compile all original GLSL programs and visually inspect browser renders. Any still-unbound input must be explicitly surfaced as unbound, never replaced with a guessed constant.

No files on `main` or `work/mgu22-native-climate-shell` were changed.


## Runtime-source export follow-up (2026-12-04)

A separate read-only workflow was added to this research branch and completed successfully:

- Workflow run: `47409698680`
- Artifact: `mgu22-panel-runtime` (`15880432948`, 1,123,398 bytes)
- Workflow file: `.github/workflows/mgu22-panel-runtime-export.yml`
- The export hydrated `system_constants.pbconst`, system/vehicle color registries, variant registries, the 1920×720 Rueko PBR configuration, and PBA files from HMI Core, car settings and climate applets.
- All selected LFS files passed the payload check; the PBA parser completed and emitted decoded JSON plus summaries.

### Confirmed parent-state routing

The previously decoded common PBWs provide additional structural joins:

- `LT_State_Controlbar` computes `eParam_PanelWidth` by selecting `Functionbar_Width_SecondLevel` when `eParam_SecondLevelActive` is true, otherwise `Functionbar_Width`.
- Its `eParam_PanelType` selects `functionbarNoShadowEars` for the second-level branch and `functionbar` for the normal branch.
- `LT_State_SelectionBar` derives widget size from `eParam_WidgetWidth`, `eParam_WidgetDepth` and `eParam_WidgetHeight`; its back-area arrow geometry references `Global_BackAreaWidth`, `Global_StatusbarHeight` and named SelectionBar globals.
- `SelectionbarBackgroundSharedProxy` resolves `UsedBGPanel` from `OverrideBGPanel`, `OverridingBGPanel` and `BGPanelMode`.

### PBA evidence

- `hmicorefunctionbar.pba` is an instance of `LT_State_Controlbar`, with root inputs `Mode` and `SecondLevelActive`, and separate `List` / `ListSecondLevel` button collections.
- `st_car_climate_2023_sb_haxn.pba` is an instance of `LT_State_SelectionBar`, with four `LT_Button_SelectionBar` children and authored text/icon FID overrides.
- The available settings/climate PBA set does **not** contain a direct `PanelBackground` child instance or its complete runtime parameter overrides.
- The recovered `system_constants.pbconst` does not expose the named panel-size globals found in the PBW graphs. Their numeric source remains unresolved; do not infer them from similarly named geometry or CSS dimensions.

This narrows the remaining blocker: the parent widget logic and relevant PBA states are now available, but the numeric global parameter source and actual per-instance PanelBackground inputs still need to be joined. No browser composition was claimed or rendered in this follow-up.


## Direct payload inspection: PBA instances, seven-mesh scene manifests and shader interface

The downloaded `mgu22-panel-runtime.zip` and `mgu22-native-surfaces.zip` were inspected directly, along with the extracted OEM delivery payloads.

### PBA instance facts

- `hmicorefunctionbar.pba` root inputs are exactly `Mode` and `SecondLevelActive`. It has separate `List` (`LT_Button_Controlbar`) and `ListSecondLevel` (`LT_Button_1Row`) component collections. It contains no authored numeric panel width.
- `st_car_climate_2023_sb_haxn.pba` contains four `LT_Button_SelectionBar` children under `List`, with authored Text/Icon resource overrides. It has no root inputs and no authored SelectionBar dimensions.
- Across the exported HMI Core, settings and climate PBA set, no PBA instance of `PanelBackground` was found. Therefore these PBAs do not supply the missing PanelBackground dimensions or corner thresholds.

### Seven original mesh names per delivery

| PanelBasic | SelectionBar | Functionbar |
|---|---|---|
| `shadowselectionnaviShape` | `shadowShape` | `panelsShape` |
| `shadowSidesShape` | `selectionbarShape` | `shadowearleftShape` |
| `shadowEarsShape` | `selectionbarMenubarShape` | `shadowsecondlevelShape` |
| `panelShape` | `triangleShape` | `shadowLeftShape` |
| `trianglebotShape` | `triangleMenubarShape` | `triangletopShape` |
| `triangletopShape` | `edge_rightShape` | `trianglebotShape` |
| `edgeRightLeftShape` | `shadow_edgeShape` | `edgesShape` |

The exact mesh → scene material slot → shader effect mapping remains in `research/assets/id8-panel-materials/scene-material-bindings.json`. Each delivery manifest has seven distinct effect entries and the corresponding original vertex/fragment shader pairs.

### Shader uniform inventory

Uniform identifiers below are extracted verbatim from the original decoded GLSL. They are an interface inventory, not a claim that every uniform has a resolved runtime source.

- PanelBasic: panel vertex uses `u_MVPMatrix`, `u_resolution`, `u_SizeX/Z`, `u_ColorA/B/C`; panel fragment samples `tex0` and `texNoise` and uses opacity/container/navigation-transparency inputs. Separate effects cover both corners, edges, side shadows, main-menu shadows and navigation-selection shadows.
- SelectionBar: tile vertex uses `u_SizeX/Z`, `noiseSize`, `u_ColorA/B/C`, `u_resolution`, `gamma`; tile fragment uses `tex0`, `texNoise`, `u_Opacity`, `u_NavigationTransparency`, `correctionSteps`. Menubar tile and triangle remain separate effects; edge, triangle, outer shadow and `WI_HwShader2` are separate passes.
- Functionbar: panels vertex uses `u_sizeX1`, `u_sizeX2`, `u_sizeZ`, `u_ContainerActive`, `u_ColorA/B/C`; panels fragment uses `tex0/tex1`, `u_opaSecPanel`, `u_opacity`, `u_NavigationsTransparency`. Separate first-/second-level shadow effects and both corner variants remain distinct.

The PBX payloads expose the sampler/resource pairs in their scene slots (for example PanelBasic `tex_panel`, `tex_panel_corner`, `tex_Shadow`, `tex_edge`; SelectionBar `tex_tile`, `tex_noise_tile`, `WI_Texture2d1`, `WI_Texture2d2`, `tex_ManubarMask`; Functionbar `tex_panel`, `WI_Texture2d1`, `WI_Texture2d2`, `tex_ShadowLeft`, `tex_edge`). Final sampler-to-bitmap resource-ID resolution and per-slot transform/blend/depth/order still need a structured PBX join before WebGL implementation.

### Confirmed unresolved parameter names

- PanelBackground corner gates require `List_Panel_RightCornerVisible_minSizeX/Z` and `List_Panel_LeftCornerVisible_minSizeX/Z`.
- SelectionBar state references `Global_BackAreaWidth`, `Global_StatusbarHeight`, `Global_ClimateAreaHeight`, `Global_Selectionbar_StatusbarBackAreaEnabled`, `Global_Selectionbar_StatusbarBackAreaPosZ`, and named arrow offsets.
- Functionbar state references `Functionbar_Width`, `Functionbar_Width_SecondLevel`, `Functionbar_SecondLevelBar_Width`, `Global_StatusbarHeight`, and `Global_ClimateAreaHeight`.

The exported ID8 `system_constants.pbconst` has only the global shadow entries among relevant names and does not define the above panel/selectionbar/functionbar values. A follow-up export is checking the separate ID8 HUD constants registry; it is not assumed to be the source until the bytes are inspected.

### Implementation gate

No full WebGL composition is being claimed yet. The remaining hard blockers are: (1) numeric source records for the named globals and four corner thresholds, (2) complete sampler → bitmap ID resolution, (3) exact PBX scene transforms/render states/order, and (4) confirmed runtime values for each target panel instance. Do not substitute guessed values for these missing joins.


### Follow-up: separate HUD constants registry checked

The second successful runtime-export run (`47411021628`, artifact `15881694052`) also hydrated `common/id8/ic_hud/widget/system_constants.pbconst`. It contains only `IC_MaxWidgetCreationPerUpdate`; it does not define the panel corner thresholds or SelectionBar/Functionbar globals. The ID8 widget constants file likewise contains no definitions for the unresolved names listed above. Thus neither of the two available `system_constants.pbconst` files is the numeric source for these panel parameters.


## Import PBW follow-up: panel defaults and global-variable boundary

A further source export completed successfully (run `47411327048`, artifact `15882177186`). It includes the raw `ImportPanels`, `ImportMenuBarPanel`, `ImportBackArrowPanel`, `ImportDefinitionsBasic`, `ImportDefinitionsScene`, `ImportDefinitionsNavigation`, `LT_State_Controlbar`, `LT_State_SelectionBar`, and `PanelBackground` PBWs.

The normal PBW logic-graph reader expects top-level field 1. These Import PBWs use top-level field 2, so the reader does not decode them yet. The raw files were preserved and their protobuf fields were inspected separately; do not treat the parser's failed decode as missing source data.

Confirmed from the Import PBW field records:

- `ImportPanels` registers `eWidgetType_PanelBackground` and declares defaults: `PanelBackgroundOpacity = 1.0`, `eParam_PanelWidthAdjustment = 0.0`, `eParam_PanelHeightAdjustment = 0.0`, `SelectionPanel = 0.0`; left/right corner visibility and panel visibility defaults are enabled. It references `List_Panel_CornerSizeZ` for `eParam_PanelCornerSizeZ`. Its navigation transparency logic references `Global_PanelNavigationTransparency`.
- The same ImportPanels definition contains an `eParam_PanelSize` literal vector with components 20, 0, 20. This is a widget-definition default and must not be mistaken for the actual display-space panel dimensions.
- `ImportMenuBarPanel` derives `MenuBarPanelSizeX` from `Global_BackAreaWidth` and `MenuBarPanelSizeZ` from `MainScene_Height`; it does not define their numeric values. Its menu bar opacity default is 0.0 and position/rotation defaults are zero.
- `ImportBackArrowPanel` references `Global_SelectionBarPanelNavigationTransparency` and `Global_ClimateAreaHeight`; again, these are external global inputs, not local numeric definitions.
- The available `ImportDefinitionsBasic/Scene/Navigation` files define shared interfaces and parameter names. They do not provide the missing panel globals or corner min-size values.

The export workflow now keeps these raw PBWs even when the current graph decoder cannot parse their top-level import structure. The next parser improvement is a separate Import-PBW reader for field-20 widget declarations, field-21 defaults, field-22 logic, field-24 render passes and field-26 entrypoints. The numerical source for the unresolved global parameters is still not located, so a faithful scene render remains gated.


## Successful Import PBW parser export and graph-level follow-up (2026-12-04)

The corrected dual-checkout workflow completed successfully:

- Run: [47411698890](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47411698890)
- Artifact: `mgu22-panel-runtime` (ID `15880399643`, 1,171,953 bytes)
- Research parser was checked out separately from the OEM source branch; all export steps passed.
- The artifact contains seven decoded Import PBW files under `decoded-import-pbw/`, including `ImportPanels.json`, `ImportMenuBarPanel.json`, `ImportBackArrowPanel.json`, and the three shared ImportDefinitions files.

### Additional PanelBackground graph detail

The decoded common `PanelBackground.pbw` has exactly two logic outputs:

- `CornerRight` (node 28): `eParam_WidgetWidth` is compared against `List_Panel_RightCornerVisible_minSizeX`, and `eParam_WidgetHeight` against `List_Panel_RightCornerVisible_minSizeZ`; the result is gated by `eParam_CornerRightVisible`.
- `CornerLeft` (node 29): same structure, independently referencing `List_Panel_LeftCornerVisible_minSizeX/Z` and `eParam_CornerLeftVisible`.

The PBW graph confirms the dependency shape but still does not provide numeric values for the four minimum-size constants.

### Additional SelectionBar graph detail

The decoded `LT_State_SelectionBar.pbw` exposes the following named outputs:

- `ArrowLeftBorderOffset` (18): selects between zero and `MenuNavigationArrow_DefaultLeftBorderOffset` based on `BackAreaMode`.
- `ArrowLeftWidth` (19): in the BackAreaMode branch, takes `Global_BackAreaWidth`; otherwise zero.
- `ArrowLeftVisible` (22): combines the no-stack-consumer-focus state, distance-to-focus logic and `xParam_FocusInMenuDock`.
- `StatusbarBackArrowLeftVisible` (23): requires `BackAreaMode`, `Global_Selectionbar_StatusbarBackAreaEnabled`, and `eParam_LeftShiftPossible`.
- `StatusbarBackArrowLeftPosition` (24): combines `ArrowLeftOffset` with `Global_Selectionbar_StatusbarBackAreaPosZ`.
- `StatusbarBackArrowLeftSize` (25): uses `Global_BackAreaWidth`.
- `eParam_WidgetSize` (31), `eParam_MenuHeight` (32), `BGPanelMode` (35) are also explicit graph outputs.

This confirms the wiring and conditional branches, not the numeric global values. The independent fader branches and the separate Menubar/SelectionBar mesh materials remain mandatory in the eventual renderer.

### Import PBW parser status

The new `tools/inspect_mgu_pbw_import_graph.py` successfully emitted structured JSON for the alternate top-level field-2 Import PBW containers. It preserves raw protobuf fields and nested messages rather than guessing unknown schema fields. The import data confirms widget declarations and defaults, but does not resolve the remaining external globals. No source file on `main` or `work/mgu22-native-climate-shell` was modified.

### Updated next gate

The current blocker is no longer decoding the Import PBW containers. It is locating the *definition site* (not merely the references) for the external global variables and the four corner thresholds, then resolving per-scene PBX resource IDs, transforms and render state. Until those joins are available, a complete WebGL image would still require invented values and is therefore not being represented as finished.


## 3:1 scene PBX export and verified scene graph values (2026-12-04)

The export workflow was extended to include the three original scene PBX files in addition to their widget.pbw interfaces and shared panel proxies.

- Workflow run: [47415597290](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47415597290) (successful export steps)
- Artifact: mgu22-panel-runtime, ID 15885280970
- Files: scene_base/scene.pbx (362 bytes), scene_base_colorcorrection/scene.pbx (570 bytes), scene_base_superstack/scene.pbx (874 bytes)
- Research changes remain isolated to research/mgu22-resource-id-joins; OEM source branch and main were not modified.

### Scene PBX structure (decoded directly from the hydrated binary)

All three PBX files share the same root hierarchy and camera transform:

- scene → scene_root → scene_camera
- Scene/root scale: (1, 1, 1); position and rotation are zero.
- Camera scale: (1, 1, 1); rotation: (90°, 0°, 0°); position: (0, −3600, 0).
- Camera payload also contains numeric fields 43.6028175, 3, 10, 16000, and 2.5. These are preserved as raw camera-property values; their exact semantic labels are not asserted without the PBX schema.

The variants differ in render/offscreen composition, not in their base camera transform:

- scene_base: default and fakelayer, with the scene-camera pass and Background layer.
- scene_base_colorcorrection: adds default_offscreen_bitmap, default_offscreen, and a blit_pass; the offscreen target uses a 1.0 scale/opacity-like parameter.
- scene_base_superstack: adds the same default offscreen path plus superstack_offscreen_bitmap_horizontal and superstack_offscreen_bitmap_vertical; their associated scalar parameter is 0.25 in each case.

The PBX files establish camera and render-pass setup. They do not provide the missing panel layout dimensions or numeric values for Global_BackAreaWidth, Global_StatusbarHeight, Global_ClimateAreaHeight, the Functionbar widths, or the four PanelBackground corner thresholds.

### Scene PBW interface cross-check

The common scene.pbw exposes outputs eParam_SceneSize, eParam_MainSize, eParam_MainScreenPosition, eParam_ClimateSize, eParam_ClimatePosition, eParam_StatusbarSize, and eParam_StatusbarPosition. Its position logic uses the scene width/height with a literal −0.5 factor for the main and statusbar scene positions. These are graph-level relationships, not resolved pixel dimensions.

The three display_3to1/widgetasset/scene_base*/widget.pbw files in this export are empty interface payloads (78 bytes each); the substantive camera/render setup is in their corresponding scene.pbx files.

### Updated next gate

The camera and scene render-pass configuration are now grounded. The remaining numeric-layout blocker is upstream of the scene.pbw outputs: locate the active 3:1 scene parameter provider / display configuration that supplies eParam_SceneWidth/Height/Depth, eParam_MainWidth/Height, and the global panel dimensions. In parallel, continue the PBX mesh/material resource join for the three panel assets. Do not infer a complete panel layout from the camera transform alone.


### Active 1920×720 display config cross-reference

The exported config.bmw_id8_display12_3_1920x720_Rueko.pbr explicitly registers the three scene packages under common/id8/display_3to1/widgetasset: scene_base, scene_base_colorcorrection, and scene_base_superstack. Each package maps both widget.pbw and scene.pbx. This confirms that the three PBX variants are part of the 3:1 display resource configuration, rather than unrelated sample scenes. A byte-level search of the exported PBR, scene PBWs, shared proxies, Import PBWs, and available ID8 constants still finds no numeric definitions for the missing panel globals; the PBR is a resource/package map, not the panel geometry parameter provider.


## MainScene parameter chain and full asset occurrence inventory (2026-12-04)

The `scene.pbw` binary contains an explicit input bridge:

- `eParam_SceneWidth` ← `MainScene_Width`
- `eParam_SceneHeight` ← `MainScene_Height`
- `eParam_SceneDepth` ← `MainScene_Depth`
- `eParam_ClimateAreaWidth/Height/Depth` also receive the corresponding `MainScene_*` inputs.
- `eParam_MainWidth/Height` are then derived from the scene width/height outputs.

`ImportWidgetScreenPosition.pbw` is an import declaration, not a value provider. Its graph constructs `eParam_WidgetWorldPosition` from `MainScene_Width` and `MainScene_Height` using a 0.5 factor for the two axes and zero for the middle component. This establishes the coordinate bridge but not the screen's actual world-space dimensions.

A new locator, `tools/scan_mgu_global_parameter_definitions.py`, was added. It records exact byte offsets and nearby printable strings and explicitly does not classify a hit as a definition. The expanded export hydrated and scanned 1,397 `.pbw/.pba/.pbconst/.pbr/.pbvar/.pbx/.pbc/.ptc` files under the HMI resource tree. It found 95 files with target-key occurrences; **all 95 hits were in `.pbw` files**. No target-key occurrences were found in `.pba`, `.pbconst`, `.pbr`, `.pbvar`, `.pbx`, `.pbc`, or `.ptc` assets. Thus the asset tree provides many graph references but no direct numeric definition for the target global parameters in the scanned resource set.

The next investigation has moved one layer below the resource assets: inspect the HMI runtime executable and RAMSES/NME libraries for the global parameter provider/registration path. The next export now includes `usr/bin/Hmi8`, `libramses-logic.so.1`, `libNme.so`, `libNmeBaseClasses.so`, `libNmeImage.so`, `libNmeSDK.so`, and `libgraphwx.so` for string and symbol inspection. This does not yet establish that these binaries own the values; they are the next evidence source to test.


## Top-level ID8 project profile and runtime-provider investigation (2026-12-04)

The export now includes the root project profile and neighboring display profiles, not only the active display PBR:

- config.bmw_id8.pbr
- config.bmw_id8_display10_7_1920x960.pbr
- config.bmw_id8_display12_3_1920x720_Rueko.pbr
- config.bmw_id8_display12_3_2880x960_Rueko_BlurPrototype.pbr
- config.bmw_id8_display14_9_2880x960.pbr
- config.bmwm_id8_display14_9_2880x960.pbr
- project.ini

### Confirmed active profile values

The [config.bmw_id8_display12_3_1920x720_Rueko] section in project.ini inherits bmw_id8, sets resolution_width=1920, and deliberately sets resolution_height=640 (the 720 line is commented out). The file explicitly documents this as a workaround to use 3to1 assets on 1920x720 displays until 8to3 assets are ready. The profile loads common/id8/display_3to1. Therefore, the resource-coordinate profile is 1920×640 for this build, not 1920×720. This is a configuration fact; it does not by itself prove the mapping of every PBW global to screen pixels.

### PBR resource-map finding

The active PBR is a protobuf-like resource/package index. It contains paths such as common/id8/display_3to1/widgetasset/scene_base and the associated assets, but no literal occurrences of MainScene_Width, MainScene_Height, Global_BackAreaWidth, Global_StatusbarHeight, Global_ClimateAreaHeight, or Functionbar width keys. The byte-level scan across the hydrated HMI data inventory (1,397 files in the preceding run) found references in PBWs, but did not identify a value-provider declaration for these keys. PBR is therefore not currently evidenced as the numeric global-parameter source.

### Runtime-provider search extension

A follow-up export now includes the smaller HMI runtime components likely to carry parameter registration or defaults: DidUi, libNme.so, libNmeBaseClasses.so, and libramses-logic.so.1. The next artifact will run a targeted strings scan for the exact unresolved global names. The main Hmi8 executable is 276 MB and is not included in this pass; do not imply it has been scanned.

### Current inference boundary

The profile's 1920×640 setting is confirmed. It is plausible that MainScene dimensions derive from the active profile, but no direct binding from resolution_width/height to MainScene_Width/Height has yet been proven in the available PBW/PBX/PBR sources. Global bar widths/heights and corner thresholds remain unresolved. No WebGL panel geometry or render constants should be hardcoded on the basis of the profile alone.


## Hmi8 runtime binary: MainScene dimensions resolve through system properties (2026-12-04)

The expanded runtime export completed successfully (workflow run 47421108138; artifact 15887961266, approximately 89.5 MB compressed). The Hmi8 executable is a 276,330,896-byte AArch64 ELF. Exact binary inspection (dynamic symbols plus AArch64 disassembly) establishes the upstream source of the two main-scene dimensions:

- `CHmiUIScene::initMainSceneSize(unsigned int&, unsigned int&)` obtains the `ISystemPropertyService` plugin, requests property IDs `0x01000002` and `0x01000003`, reads the returned 32-bit values, and writes them to its two output references.
- `getSystemPropertyName(unsigned int)` maps `0x01000002` to `SYSTEM_GRAPHIC_SCREEN_WIDTH` and `0x01000003` to `SYSTEM_GRAPHIC_SCREEN_HEIGHT`.
- `CHmiUISceneRemote::initMainSceneSize` is a separate remote-scene implementation that writes zero to both output references; it is not the local main-scene dimension path.

This is the first confirmed provider chain for `MainScene_Width` and `MainScene_Height`: the PBW scene adapter receives values that Hmi8 obtains from the system property service, not from the panel resource files. The binary scan found the target-name occurrences in Hmi8; the selected RAMSES/NME libraries did not contain those exact names. The active resource profile filename identifies the 1920×720 display configuration, but no explicit system-property value assignment has yet been located, so those pixel values are not being substituted for the runtime properties or assumed to equal the scene's world-space dimensions.

### Next gate

Search for the system-property provider's actual value source / display configuration that supplies `SYSTEM_GRAPHIC_SCREEN_WIDTH` and `SYSTEM_GRAPHIC_SCREEN_HEIGHT`, then trace `Global_StatusbarHeight`, `Global_ClimateAreaHeight`, `Global_BackAreaWidth`, and Functionbar widths separately. The global PBW names are references; no numeric value provider has yet been confirmed for those layout globals.


## Hmi8 runtime binary and PBW declaration-site investigation (2026-12-04)

A focused runtime artifact now includes the hydrated Hmi8 executable (276,330,896 bytes) and selected HMI/Ramses libraries. The global-name scan covered 2,169 candidate files and found the following Hmi8 occurrences:

- MainScene_Width / MainScene_Height occur in the C++ script path hmi_getChildWidgetInfo.cpp and in render-pass cursor parameters eParam_MainScene_Width / eParam_MainScene_Height.
- MainScene_Depth occurs beside the engine diagnostic string “Unable to find requested const value with name”, under sdk/framework/lib/hmiwidget.
- Functionbar_Width, Functionbar_Width_SecondLevel, and Functionbar_SecondLevelBar_Width occur beside the source path navigationbaseapplet/src/map/CNaviMapCenterboxBuilder.cpp.
- Global_ClimateAreaHeight and Global_StatusbarHeight occur in CHmiActivityDummyMFLPongID8.cpp, i.e. a dummy/test applet reference, not a layout value declaration.
- The exact Hmi8 scan does not find Global_BackAreaWidth or the four PanelBackground corner thresholds.

These are runtime lookup/use sites and source-path hints, not numeric assignments. The selected smaller libraries (libramses-logic, libNme, libNmeBaseClasses, libNmeImage, libNmeSDK, libgraphwx) also have no exact global-name strings in the targeted binary string scan.

### Newly discovered active-profile resources

The active project.ini profile loads common/id8/display_3to1, which contains a separate widget directory with 13 display-specific PBW files. These are distinct from common/id8/widget and had not been hydrated by the earlier export. The export workflow now explicitly hydrates and copies common/id8/display_3to1/widget/*.pbw, parses each graph, and includes them in the PBW named-output index. This is necessary before concluding that no display-profile PBW declares the missing globals.

### Next classification step

The new scanner tools/scan_mgu_pbw_named_outputs.py inventories PBW node output names separately from input references. Its purpose is to identify candidate declaration/provider graphs instead of treating every occurrence as a value source. Await the export artifact and inspect candidate outputs and parse errors before deciding whether the values are provided by a PBW, a runtime constant registry, or HMI engine code.


### Hmi8 system-property file loader

Further disassembly of `CLifecycleMainProcess::loadSystemProperties()` reveals a second part of the provider path:

- It obtains `IEarlySystemPropertyExchangeService` and requests a `CHmiPath` base directory.
- It appends the literal directory name `systemproperties` and checks whether the resulting path is a directory.
- If the directory is missing, Hmi8 logs `does not exist. Not loading systemproperties` and skips this load path.
- If present, it iterates regular files in that directory, obtains each filename, registers that name through `PropertyID::reg`, and routes the associated value through the system-property setter path.

No `systemproperties` directory exists in the checked-in `/usr/share/hmi/data/ro` tree, and the recursive repository path search did not find a matching directory. Therefore this is an injected/runtime path, not a resource folder in the exported read-only HMI asset set. The exact base path and actual file contents remain unresolved. The Hmi8 binary also contains the property name `SYSTEM_GRAPHIC_SCREEN_VIEWPORT` (mapped as the next system-graphic property ID, `0x01000004`); this may be relevant to viewport geometry and is included in the next source scan.


### Cross-partition check for the systemproperties directory

The repository contains separate extracted `ROOT_rootfs`, `ext_fs`, `ivi_fs`, and `oap_fs` partitions. Their complete Git trees were checked for a path named `systemproperties`; none of those partition trees contains such a directory. The `ROOT_rootfs/var/data` subtree also contains no HMI property files. This reinforces that the directory used by `CLifecycleMainProcess::loadSystemProperties()` is injected/generated at runtime or supplied outside these extracted partition trees.

The Hmi8 system-property name table contains these related graphic properties: `SYSTEM_GRAPHIC_SCREEN_WIDTH`, `SYSTEM_GRAPHIC_SCREEN_HEIGHT`, `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`, `SYSTEM_GRAPHIC_VEHICLEBUFFER_WIDTH/HEIGHT`, and vehicle-buffer supersampling dimensions. The exact `getSystemPropertyName()` switch mapping for `0x01000004` is `SYSTEM_GRAPHIC_SCREEN_VIEWPORT`. Width and height remain the two properties read by `CHmiUIScene::initMainSceneSize()`.


## HmiConstRegistry scene-size fallback and active 3to1 PBW output scan (2026-12-04)

### Compiled MainScene fallback (Hmi8 disassembly)

The AArch64 Hmi8 executable exports CHmiConstRegistry::getWidgetSceneSize(). Disassembly shows it initializes a three-component scene-size result before looking up the keys MainScene_Width, MainScene_Depth, and MainScene_Height in the ConstRegistry; each stored registry value overrides its corresponding fallback component. The compiled fallback bit patterns decode exactly to:

- MainScene_Width = 1920.0
- MainScene_Depth = 540.0
- MainScene_Height = 720.0

This is a confirmed engine fallback, not yet proof that the active runtime uses the fallback: a loaded ConstRegistry entry can override any component. The two available ID8/HUD system_constants.pbconst files contain no MainScene_Width, MainScene_Depth, or MainScene_Height keys. The active project.ini still independently sets resolution_width=1920 and resolution_height=640 for the 3to1 resource workaround. Do not conflate that 1920×640 resource profile with the HmiConstRegistry MainScene fallback tuple (1920, 540, 720); they are distinct sources/coordinate concepts until the runtime binding is confirmed.

The Hmi8 binary also contains the HmiConstRegistry protobuf schema descriptor and the display-type enum values (including 1920x720, 1920x960, 2880x960, CID_12_3_Inch, CID_10_7_Inch, CID_14_9_Inch). It exposes CHmiConstRegistryLoader::loadConstRegistry and CHmiDataProviderService::loadConstDefinitions/loadConstRegistry. The only .pbconst files in the complete data/ro tree are common/id8/widget/system_constants.pbconst and common/id8/ic_hud/widget/system_constants.pbconst; neither includes the MainScene keys. This narrows the remaining question to whether another runtime provider supplies overrides or the compiled fallback is active.

### Ordinary PBW output declaration scan

The new scan_mgu_pbw_named_outputs.py was run against the hydrated data/ro tree after explicitly including the active common/id8/display_3to1/widget/*.pbw files. Result:

- 730 PBW files scanned; 653 parsed by the regular field-1 graph reader.
- 0 candidate node output names matching the target Global_*, MainScene_*, Functionbar_* or PanelBackground threshold keys.
- 63 input references to the target keys.
- 77 parse errors, primarily Import PBWs using the alternate field-2 container format; those remain a separate schema path and are not counted as parsed ordinary graphs.

None of the 13 active display_3to1/widget PBWs appears as a provider in the ordinary graph output index. The ordinary graph inventory therefore confirms use-sites but no direct output-node declarations for these globals. The Import PBWs and any runtime-side parameter injection still need separate classification.


### Hmi8 constant-registry path cross-check

The runtime also exposes `CHmiDataProviderService::loadConstDefinitions`, `loadConstRegistry`, and `CHmiConstRegistryLoader`; the Hmi8 binary contains the `system_constants` registry path and reports missing named constants through `Unable to find requested const value with name`. A complete subtree inventory of the ivi filesystem found exactly two `.pbconst` files: `common/id8/widget/system_constants.pbconst` and `common/id8/ic_hud/widget/system_constants.pbconst`. The ID8 widget file contains the known animation, child-sort, shadow, and other named constants; the HUD file contains only `IC_MaxWidgetCreationPerUpdate`. Neither file contains the target MainScene or panel-global names. The applet-wide PBA inventory is now being expanded because root-level PBA inputs/authored overrides remain a possible source not covered by the earlier three-file PBA sample.


## Applet-wide PBA scan and EarlyHMI display-resolution fallback (2026-12-04)

The new PBA inventory parsed all 403 applet `.pba` files with zero parser failures and retained 235 candidates with root inputs or scene/layout-related widget names. No PBA contains `MainScene_Width/Height`, `Global_StatusbarHeight`, `Global_ClimateAreaHeight`, `Global_BackAreaWidth`, or the Functionbar width globals. The relevant `hmistartmenu/hmicorestatusbar.pba` instantiates `LT_State_Statusbar_Regular` with state inputs (`DrawerFlapVisible`, `UpdateDrawerFlapPosition`, `eParam_BGVisible`, `SedatedMode`, `StatusBarMode`, `HomeSeperatorVisible`), not numeric statusbar dimensions. The start-menu PBAs instantiate `LT_Button_MenuBar` and `LT_Button_SelectionBar`, but do not author the missing global panel dimensions. This closes the applet-PBA route as a source of the target numeric layout values.

### EarlyHMI resolution path

The ROOT partition binaries reveal a separate display-resolution source:

- `earlyhmi.service` starts `/usr/bin/earlyhmi --ecu "$ECU"` in `early.target` and reads `/run/etc/variant.env`.
- `displaymanager.service` also reads `/run/etc/variant.env`; it is conditioned on MGU_02_A / MGU_02_L variant markers.
- In `CEarlyHMICoding::readDisplayResolution()`, the binary initializes fallback dimensions to **1920 × 720**, then calls `cod_get_flag` for `COD_HW_INFO_DISPLAY_RES_WIDTH` and `COD_HW_INFO_DISPLAY_RES_HEIGHT`. Successful reads replace the fallback values; failed reads log the corresponding coding failure and leave the fallback in place.
- The active ID8 resource profile is named `config.bmw_id8_display12_3_1920x720_Rueko.pbr`, consistent with that fallback.

This confirms an EarlyHMI fallback resolution of 1920×720 and the coding flags that can override it. It does not yet prove the actual vehicle coding values, nor the direct transfer of those two EarlyHMI settings into Hmi8's `SYSTEM_GRAPHIC_SCREEN_WIDTH/HEIGHT` properties. The displaymanager executable links the `displaymanager.stub` and `displaycontrol.proxy` CommonAPI libraries; displaymgr and earlyhmi link the corresponding displaymanager proxy. Those libraries plus `libcod.so.0` are now included in the next export to trace the handoff rather than assume it.


## Original panel scene.pbx mesh/material/sampler join (2026-12-04)

A new conservative parser, tools/inspect_mgu_panel_scene_pbx.py, was added to the research branch and run against the three OEM scene.pbx files from the supplied panel payload archive. It reads the scene graph, local transforms, mesh references, material slots, effects, material texture bindings, bitmap names, and uniform overrides. It deliberately does not interpret unknown numeric pipeline-state fields as blend/depth/cull modes.

### Verified scene graph order

The PBX depth-first child order contains exactly seven mesh nodes in each composition. This is the authored order, not a guessed sort:

- PanelBasic: shadowselectionnavi → shadowSides → shadowEars → panel → trianglebot → triangletop → edgeRightLeft.
- SelectionBar: shadow → selectionbar → selectionbarMenubar → triangle → triangleMenubar → edge_right → shadow_edge.
- Functionbar: panels → shadowearleft → shadowsecondlevel → shadowLeft → triangletop → trianglebot → edges.

### Exact material/effect/sampler joins

| Composition | Scene slot | Effect | Sampler → bitmap |
|---|---|---|---|
| PanelBasic | mat_shadowselectionnavi | fx_shadowselectionnavi | tex_shadowselectionnavi → tex_shadowselectionnavi_bitmap |
| PanelBasic | mat_Shadow | fx_Shadow | tex_Shadow → tex_Shadow_bitmap |
| PanelBasic | mat_shadowmainmenu | fx_shadowmainmenu | tex_shadowmainmenu → tex_shadowmainmenu_bitmap |
| PanelBasic | mat_panel | fx_panel | tex_panel → tex_panel_bitmap; tex_panelNoise → tex_panelNoise_bitmap |
| PanelBasic | mat_panel_corner | fx_panel_corner_bottom | tex_panel_corner → tex_panel_corner_bitmap |
| PanelBasic | fx_panel_corner_bottom1SG | fx_panel_corner_top | tex_panel_corner → tex_panel_corner_bitmap |
| PanelBasic | mat_edge | fx_edge | tex_edge → tex_edge_bitmap |
| SelectionBar | WI_HwShader2SG | WI_HwShader2 | WI_Texture2d1 → WI_Texture2d1_bitmap |
| SelectionBar | mat_tile | fx_tile | tex_tile → tex_tile_bitmap; tex_noise_tile → tex_noise_tile_bitmap |
| SelectionBar | fx_tileMenubarSG | fx_tileMenubar | tex_tile → tex_tile_bitmap; tex_noise_tile → tex_noise_tile_bitmap |
| SelectionBar | mat_triangle | fx_triangle | WI_Texture2d2 → WI_Texture2d2_bitmap |
| SelectionBar | fx_triangleMenubarSG | fx_triangleMenubar | WI_Texture2d2 → WI_Texture2d2_bitmap; tex_ManubarMask → tex_ManubarMask_bitmap |
| SelectionBar | mat_edge_right1 | fx_edge | tex_edge → tex_edge_bitmap |
| SelectionBar | mat_shadow_outer | fx_shadow_outer | tex_shadow_outer → tex_shadow_outer_bitmap |
| Functionbar | WI_HwShader6SG | fx_panels | WI_Texture2d1 → WI_Texture2d1_bitmap; tex_panel → tex_panel_bitmap |
| Functionbar | mat_shadowmainmenu | fx_shadowmainmenu | tex_shadowmainmenu → tex_shadowmainmenu_bitmap |
| Functionbar | fx_ShadowLeft1SG | fx_ShadowLeftSeconLevel | WI_Texture2d2 → WI_Texture2d2_bitmap |
| Functionbar | WI_HwShader1SG | fx_ShadowLeftFirstLevel | tex_ShadowLeft → tex_ShadowLeft_bitmap |
| Functionbar | fx_panel_corner_bottom1SG | fx_panel_corner_top | tex_panel_corner → tex_panel_corner_bitmap |
| Functionbar | mat_panel_corner | fx_panel_corner_bottom | tex_panel_corner → tex_panel_corner_bitmap; tex_TriangleNavigation → tex_TriangleNavigation_bitmap |
| Functionbar | WI_HwShader5SG | WI_HwShader5 | tex_edge → tex_edge_bitmap |

The mesh resource paths in the same PBX records join directly to the decoded meshes.res manifests and their raw vertex/index arrays. The bitmap names join to the decoded bitmaps.res manifests, which provide exact dimensions, formats, and decoded PNG/raw payloads. Thus the chain mesh node → CTM resource → vertex/index arrays and scene slot → effect → sampler → bitmap is now resolved for all 21 mesh nodes.

### Transform findings (local PBX values)

- PanelBasic triangletop has rotation (180, 0, −180) and position (587, 0, 700); trianglebot position is (3, 0, 0). Other mesh-node transforms are identity.
- SelectionBar shadow_t, edge, and shadow_edge parent groups are translated to X=286; edge_right has a nested +3/−3 translation pair; triangle_t rotates 180° about Y and its triangle children carry local position (−282, 0, −959). Parent transforms must be composed; the mesh-node local transform alone is not the world transform.
- Functionbar has a translation parent at X=204.255325; shadowearleft and shadowsecondlevel each carry local X=−204.255325, cancelling that parent translation; shadowLeft remains at world X=204.255325; triangletop is at local (600, 0, 600) with Y rotation 180°; trianglebot is at local X=3.

The exact texture and geometry resources are original OEM assets, not CSS approximations. Remaining renderer work is to compose parent transforms, decode all uniform values (including the PBW-driven runtime overrides), establish the camera/MVP and pipeline-state semantics, then run the three WebGL scenes and inspect screenshots. No final WebGL composition is claimed yet.


## Hmi8 ConstRegistry defaults, logical display height, and full-root parameter scan (2026-12-05)

### Hmi8 binary disassembly: MainScene fallback vector

The hydrated ARM64 Hmi8 binary was inspected with ELF symbol data and AArch64 disassembly. Relevant exported methods and addresses:

- `CHmiConstRegistry::getWidgetSceneSize() const` at `0x53200d0`
- `CHmiUIScene::initMainSceneSize(unsigned int&, unsigned int&)` at `0x527d040`
- `CHmiConstRegistryLoader::loadConstRegistry(CHmiConstRegistry*, CHmiPath const&, bool)` at `0x58dd120`
- `CHmiConstRegistryLoader::loadConstRegistry(CHmiConstRegistry*, std::list<CHmiPath> const&)` at `0x58dd62c`

`getWidgetSceneSize()` initializes a 3-component fallback vector before checking registry keys. The immediate float encodings in the ARM64 instructions decode to:

- `MainScene_Width` = 1920.0 (`0x44f00000`)
- `MainScene_Depth` = 540.0 (`0x44070000`)
- `MainScene_Height` = 720.0 (`0x44340000`)

It then checks the three corresponding keys with `CGfxModelBase::hasKey()` and reads a registry value only when that key exists. Thus these are code-level fallback values, not values guessed from the PBR filename. The two extracted `system_constants.pbconst` files contain 129 and 1 entries respectively and neither contains `MainScene_Width`, `MainScene_Depth`, or `MainScene_Height`. This proves the packaged system-constants files do not override these defaults; a possible runtime/dynamic registry override is not ruled out.

### Scene graph coordinate consequence

In common `scene.pbw`:

- `mainScenePosX` = `eParam_SceneWidth × -0.5`
- `mainScenePosY` = `eParam_SceneHeight × -0.5`
- `statusbarScenePosX/Y` use the same respective `-0.5` factors.

If the scene input dimensions use the Hmi8 fallback width/height, these graph expressions evaluate to (-960, -360). This is a conditional evaluation of the graph using the verified fallback vector, not proof that a runtime override is absent. `eParam_MainWidth` and `eParam_MainHeight` remain separate external inputs; `eParam_MainSize` is assembled from those values plus `eParam_SceneDepth`.

### Physical versus configured logical resolution

The active profile in `source/display-configs/project.ini` is `config.bmw_id8_display12_3_1920x720_Rueko`:

- coding flags include `eva_CID_DISPLAY_RES_1920_720` and `eva_CID_DISPLAY_SIZE_12_3`;
- `resolution_width=1920`;
- the `resolution_height=720` line is commented out;
- active `resolution_height=640`;
- the profile deliberately selects `common/id8/display_3to1` as a workaround for the missing 8:3 assets.

This is a real 1920×720 hardware profile with a configured 1920×640 HMI resource resolution. It must not be silently collapsed into a single coordinate system. The relationship between this 640-pixel configured layout height, the 720-pixel Hmi8 MainScene fallback, and the scene PBW external dimensions remains unresolved pending the runtime scene/configuration path.

### Full-root parameter inventory

The runtime export was updated to run the PBA parameter-source scanner against the entire HMI data root rather than only the applet directory. Successful run: [47428823623](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47428823623); artifact ID `15891862566`.

- PBA scan: 403 files seen, 403 parsed, zero parse failures; the expanded root scan found no additional PBA files beyond the applet set and no root-input provider for the target layout globals.
- PBW named-output scan: 175 references and five named outputs. None of the named outputs defines the target `Global_*`, `Functionbar_*`, corner-threshold, or scene-size values; the five outputs are unrelated `eParam_MenuLeft`, `eParam_MenuHeight`, and `eParam_WidgetWidth` cases.
- Global-name occurrence scan: 2,575 files scanned, 222 files with one or more target-name hits. These are overwhelmingly PBW references. `Hmi8` contains the MainScene fallback implementation and only dummy-app references for `Global_StatusbarHeight` / `Global_ClimateAreaHeight`; the platform property scan finds only the earlyhmi hardware-resolution coding keys and `CIDDisplayResolution`.
- Exact reference locations for the target values are now indexed in `global-scan/global-parameter-occurrences.json` in the artifact. Key counts include `Global_StatusbarHeight` in 31 files, `Global_ClimateAreaHeight` in 53, `Global_BackAreaWidth` in 20, `Functionbar_Width` in 8, and each of the four PanelBackground corner thresholds in the PanelBackground PBW only.

### Current interpretation and next gate

The Hmi8 binary provides a grounded fallback for MainScene dimensions, while the active project profile independently declares a 640-pixel logical resource height. The package scan has exhausted the extracted PBA and PBW definition sites for the named global layout parameters: their definitions are not authored as PBA root inputs or named PBW output nodes in this filesystem snapshot. The next route is to inspect the runtime ConstRegistry / scene configuration provider (including the `CHmiConstRegistryWebInspector` interface exposed by Hmi8) or the component that injects these globals, then reconcile its runtime values with the profile's 1920×640 resource resolution. Do not use 1920×720 as the WebGL viewport merely because it is the hardware resolution, and do not use 1920×640 as scene dimensions merely because it is the profile resolution.


## Runtime ConstRegistry Web Inspector protocol recovered (2026-12-05)

The Hmi8 binary and hydrated frontend establish a direct runtime-value inspection route:

- Hmi8 registers `CHmiConstRegistryWebInspector` and the WebSocket service `ConstRegistryWS`.
- The frontend is served on port `8080`; its link target is `/files/ConstRegistry/index.html` (the binary also contains `/files/constRegistry/index.html`).
- The WebSocket endpoint is `/ConstRegistryWS`.
- On open, the frontend sends JSON `{command: "getConstRegistryEntries", data: {}}`.
- The backend responds with command `sendConstRegistry` and the registry data. The UI displays `label`, `type`, and `value`, with a text filter.
- The frontend also exposes `changeConstEntry` and writes an edited value on input change/Enter. Do not edit any row during this research; use the page only to read/filter values.

This provides a path to resolve the remaining dynamic globals without guessing: retrieve the live registry and filter for `MainScene_*`, `Global_StatusbarHeight`, `Global_ClimateAreaHeight`, `Global_BackAreaWidth`, `Functionbar_*`, `Global_Selectionbar_*`, `List_Panel_*`, `ProjectedMode_StatusbarWidth`, and scene size inputs. The static repository snapshot cannot supply those runtime values because no PBA root input or PBW named-output provider was found.

The exported frontend files are included in the successful runtime artifact from workflow run [47429330449](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47429330449), artifact ID `15892231825`, under `source/platform/constRegistry/`. The frontend source confirms the host/port and message protocol; it does not contain the live registry values.
