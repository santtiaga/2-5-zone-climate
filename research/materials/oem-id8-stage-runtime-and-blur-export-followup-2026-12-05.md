# OEM ID8 StageBackground runtime and blur export follow-up

**Research date:** 2026-12-05  
**Source build:** RAMSES 27.0.140 / GitHash 30966 where present in package headers.  
**Shared research branch:** `research/mgu22-research-consolidation`  
**Source artifacts inspected:** `mgu22-global-id8` (workflow artifact 15578127287) and `mgu22-native-surfaces` (workflow artifact 15692285270). Both archives were hydrated and inspected from their downloaded bytes; LFS pointer text was not treated as source payload.

This report is a follow-up to [OEM ID8 StageBackground and SuperStack blur pipeline](oem-id8-stage-background-and-superstack-blur-pipeline.md). It adds serialized numeric defaults, global Stage import bindings, concrete PBA examples and a reproducible LFS export path. It does not claim that PBX defaults are the final live runtime values.

## 1. StageBackground: three parameter layers must remain distinct

The inspected source contains three separate layers:

1. `ImportStageBackground.pbw` is the global HMI parent import.
2. `StageBackground.pbw` is the shared StageBackground widget and selector.
3. `id8_Background_Stage/widget.pbw` plus `scene.pbx` is the generated visual delivery and material instance.

A value in one layer must not be copied into another without following the serialized binding/graph.

### 1.1 Global import bindings

Source: `ivi/common/id8/widget/ImportStageBackground.pbw`.

The parent creates child instance `StageControl` of type `eWidgetType_StageBackground_Proxy`. Its bindings are:

| Proxy input | Parent expression/source |
|---|---|
| `eParam_ProxyWidgetActive` | `eParam_ContentVisible` |
| `eParam_StageVisible` | expression referencing `eParam_StageVisible` and `eParam_TabletContentOpacity` |
| `eParam_StageType` | `eParam_StageType` |
| `eParam_StageSpotBrightness` | `eParam_StageSpotBrightness` |

The parent import serializes `eParam_StageType = "default"` as its default. The StageVisible expression is retained as a graph relationship; its final evaluation and exact numeric opacity behavior are not inferred here.

### 1.2 Shared StageType selector

Source: `ivi/common/id8/widget/StageBackground.pbw`.

Confirmed output mapping:

| Output | Selector string |
|---|---|
| Home | `home` |
| List | `list` or `default` |
| Player | `player` |
| Dimmed | `dimmed` |

The common PBW also contains model-size inputs `SizeX → eParam_WidgetWidth` and `SizeZ → eParam_WidgetHeight`, plus the proxy widget `stageBackgroundControl`. The selector mapping is a shared-widget contract, not yet an applet-to-StageType mapping.

### 1.3 Generated Stage delivery PBW defaults

Source: `id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/widget.pbw`.

| PBW parameter | Serialized default |
|---|---:|
| `SizeX` | 1920.0 |
| `SizeZ` | 720.0 |
| `Standard` | 0.0 |
| `MainMenu` | 0.0 |
| `Tablestack` | 0.0 |
| `SpotBrightness` | 1.0 |
| `Dimmed` | 0.0 |

The color parameters are aliases, not literal RGBA values in this PBW:

| Shader uniform | PBW source token |
|---|---|
| `u_ColorA` | `Content_Background_B1_V4` |
| `u_ColorB` | `Content_Background_B2_V4` |
| `u_ColorGlow` | `Content_Background_B3_V4` |
| `u_Color_Spot_B` | `Content_Background_B5_V4` |
| `u_Color_Spot_A` | `Content_Background_B6_V4` |

The PBW also declares `Content_Background_B4` and V4 alias inputs; this pass does not assign B4 to an unobserved shader uniform.

### 1.3.1 PBW uniform-source graph and custom-curve keyframes

The generated Stage delivery PBW binds these uniforms to named parent inputs or graph outputs:

| Uniform | Serialized PBW source |
|---|---|
| `u_dim` | `Dimmed` |
| `u_home` | `MainMenu` |
| `u_SizeX` | `SizeX` |
| `u_SizeZ` | `SizeZ` |
| `u_intensity` | graph expression: `SpotBrightness` plus an inline graph node (raw node code 19) fed by `MainMenu`, `Standard`, `Tablestack`, `Dimmed`; outer expression uses raw node code 8 |
| `u_ListSpot` | custom graph output `list_opa` |
| `u_uv_mul` | custom graph output `anim_standard_mul` |

The PBW stores seven named field-19 curves. Their serialized endpoint samples (x → y) include:

| Curve | Endpoint samples |
|---|---|
| `player_mix` | (0, 1.0) → (1, 0.8) |
| `list_mix` | (0, 1.0) → (1, 0.7) |
| `list_opa` | (0, 1.0) → (1, 0.5) |
| `anim_standard_add` | (0, 0.0) → (1, -0.085) |
| `anim_standard_mul` | (0, 1.0) → (1, 0.8) |
| `anim_tablestack_add` | (0, 0.0) → (1, 0.08) |
| `anim_tablestack_mul` | (0, 1.0) → (1, 0.8) |

The curve records also serialize tangent/control samples; the table lists endpoint pairs only. The curve records also carry separate incoming/outgoing tangent records (tangent type code 2 in the inspected PBW structure). This is consistent with the cubic/Hermite animation family supported by RAMSES, but the proprietary PBW-to-RAMSES interpolation mapping and tangent time-scaling remain unproven; see [RAMSES animation interpolation — evidence and limits](../runtime/oem-id8-ramses-curve-interpolation.md).

The exact RAMSES interpolation and graph-node semantics for raw node codes 8 and 19 are not assigned in this pass. In particular, do not treat the endpoint pairs as the complete evaluated runtime values for arbitrary transition progress.

### 1.4 Serialized PBX material defaults

Source: `id8_Background_Stage/scene.pbx`, one mesh/material attachment.

| Uniform | Serialized PBX default |
|---|---:|
| `u_SizeX` | 2880.0 |
| `u_SizeZ` | 960.0 |
| `u_uv_mul` | 1.0 |
| `u_Opacity` | 1.0 |
| `u_ListSpot` | 1.0 |
| `u_intensity` | 0.0 |
| `u_home` | 0.0 |
| `u_dim` | 0.0 |
| `u_ColorA` | [0, 0, 0, 1] |
| `u_ColorB` | [0.2274509966, 0.3411764801, 0.4784314036, 1] |
| `u_ColorGlow` | [0.6941176653, 0.7921569347, 0.9529412389, 1] |
| `u_Color_Spot_A` | [0.6862745285, 0.8431373239, 1, 1] |
| `u_Color_Spot_B` | [0.2352941334, 0.4235294461, 0.6156862974, 1] |

**Important:** PBX values are serialized material defaults. The delivery PBW separately provides 1920×720 size parameters and token aliases. The final live values depend on the resolved parent inputs, graph outputs, color registry and runtime overrides. Do not treat 2880×960 as a proven framebuffer size or overwrite it with 1920×720 without resolving that chain.

Source hashes:
- Stage `widget.pbw`: 2,899 bytes, SHA-256 `4c1f08fc8a0b5c68c33f52432474097503a1872bd38daf6f969395e1374313e1`
- Stage `scene.pbx`: 2,154 bytes, SHA-256 `854f3a15c7e5e296dc8883efc6e3fb47056098075229e90335b42b47a2fb7da5`
- Stage `effects.res`: 3,998 bytes, SHA-256 `8ba5d0229b28e764884055c1e92c5d367091bd16236784f418fac77629c944f9`
- Stage `meshes.res`: 3,638 bytes, SHA-256 `485eda59f1f2b7bbe4b3a0210303ac1f9f5629193276d15b89e380e91ab29329`
- Stage `bitmaps.res`: 337,793 bytes, SHA-256 `da0611cd4f26d13e7e99d7b1af8df010e18cc8f70211131d64bcceeceefd4ee1`

## 2. PBA evidence: actual applet instances, unresolved StageType join

The global archive contains real PBA files for LiveCar, MyModes and HMI SuperStack. The following strings and component references were inspected from the original PBA bytes.

| PBA | Observed component/state data |
|---|---|
| `applet/all/car_livecar/st_car_livecar_superstackstage_haxn.pba` | Root state `LT_State_Superstack`; state inputs `DimmedState`, `SortingActive`, `SortingActiveJp`; child `LT_SuperStackStage_LiveCar`; inputs `VehicleGraphic`, `VehicleGraphicZ` |
| `applet/all/car_mymodes2/st_car_mymodes2_superstack_stage_haxn.pba` | Root state `LT_State_Regular_ContentHidden`; child `LT_SuperStackStage_MyMode`; input `Graphic` |
| `applet/all/hmistartmenu/hmisuperstack.pba` | Root state `LT_State_Superstack`; Stage container, `LT_SuperStackStage_Loading`, `LT_SuperStackStage_NotAvailable`, plus configuration/list/popup states |

The PBA strings do not contain a literal `eParam_StageType` in these inspected examples. Therefore these are confirmed applet-specific SuperStack states and child-widget instances, but not yet a proven mapping to the shared StageBackground outputs Home/List/Player/Dimmed.

PBA SHA-256:
- LiveCar Stage PBA: `0d574d05f80f5654cf1dbeda27633da96ea685c94542925bcdb6de2b98b68d9d`
- MyModes Stage PBA: `5c25f2d7952fd1089c299d877e4de640ee373d188a9b0f047d4b0147b2b7b611`
- HMI SuperStack PBA: `72c23cf601a536dbdbb4e4d1a40ab71f6eb247c9c049e70da77fdc4e8f7e4991`

### 2.1 Actual HMI parent-state assignments to StageType

A full scan of the hydrated global ID8 archive's common widget PBWs found explicit assignments for all four StageBackground selector families. These are serialized parent-widget values, not guesses from the background appearance:

| HMI parent PBW | Observed StageType literal | StageBackground output |
|---|---|---|
| `LT_State_Startmenu.pbw` | `home` | Home |
| `BasicPlayer.pbw` | `player` | Player |
| `BasicWideTablet_NoPanel.pbw` | `player` | Player |
| `LT_State_SeatSettings.pbw` | `player` | Player |
| `LT_State_SeatSettings_Rueko.pbw` | `player` | Player |
| `LT_State_Speller.pbw` | `player` | Player |
| `LT_State_Fullscreen.pbw` | `player` | Player |
| `LT_State_GPS_Permission_Notification.pbw` | `list` | List |
| `LT_PreviewTable_ChargingSettings.pbw` | `dimmed` | Dimmed |

The global `ImportStageBackground.pbw` default remains `default`, which the shared selector routes to List. The charging preview is a direct StageBackground proxy instance named `StageControl` and explicitly supplies `dimmed`.

This completes the source-level selector-to-parent-state map for the four outputs. It does **not** prove that every PBA uses these parent PBWs or that the PBA's own internal state name determines StageType. The PBA inspection above shows applet content states and child SuperStack stage widgets; the global StageType is supplied by the common HMI parent/widget layer.

Representative source hashes:
- `LT_State_Startmenu.pbw`: 10,152 bytes, SHA-256 `668f2afddb7ecf560c8f1c2eee0e49cdce566aee703a7493586c3a6e5d42f1a2`
- `BasicPlayer.pbw`: 3,189 bytes, SHA-256 `575a843bfa6055699cd54955bc8fa314b6fbcda377b0302dc7af4f0763a5d0a3`
- `LT_State_GPS_Permission_Notification.pbw`: 1,596 bytes, SHA-256 `1bf0e5d880da108c8fd457b473895102588a77fc9facaedaead3d8019e7af077`
- `LT_PreviewTable_ChargingSettings.pbw`: 2,061 bytes, SHA-256 `4898fcaceab7a98aa6bc6d4cfc2ffd9f1a9700d6471cce30b5a16502c8a5ecab`

### 2.2 PBA → common parent PBW joins for real applications

A binary-string reference scan across the hydrated global ID8 PBA corpus connects real applet packages to the parent PBW states in §2.1. These are direct serialized component-name references in the PBA payloads, joined to the matching PBW files and their StageType literals:

| PBA application | Referenced common parent PBW state | StageType |
|---|---|---|
| `all/entmainapplet/entmainmenuwidget.pba` | `LT_State_Startmenu` | `home` |
| `all/hmistartmenu/hmistartmenubmw.pba` | `LT_State_Startmenu` | `home` |
| `all/car_charging/charginghaxn.pba` | `LT_State_Fullscreen` and `LT_PreviewTable_ChargingSettings` | `player` and `dimmed` |
| `all/navigationwaitscreenapplet/navigationwaitscreen.pba` | `LT_State_GPS_Permission_Notification` | `list` |
| `all/car_seat/seathaxn.pba` | `LT_State_SeatSettings` / `LT_State_SeatSettings_Rueko` | `player` |
| `all/spellerapplet/hmicorespeller.pba` | `LT_State_Speller` | `player` |

This establishes representative real-app PBA → shared-parent PBW → StageType joins for all four StageBackground outputs. The charging PBA is especially useful because it references both the ordinary fullscreen player parent and the dimmed charging preview parent. The source join establishes which parent-state components are included in each PBA; it does not, by itself, reveal the runtime transition order/timing or prove that both charging components are visible simultaneously.

Representative PBA hashes:
- `entmainmenuwidget.pba`: 1,321 bytes, SHA-256 `0cd7de30321d5578d3689f2b6f97fe233314d6ec9d70673158e9d366e3cb625e`
- `hmistartmenubmw.pba`: 13,709 bytes, SHA-256 `df84e1ff3c8efc4b89c84a7a99c1fdc255861910467539318e9277518ccd85ca`
- `charginghaxn.pba`: 44,222 bytes, SHA-256 `283a478ed37d2fe3992f50518190af5cc7a28db8d73be80d726c7308c04d0ab1`
- `navigationwaitscreen.pba`: 14,952 bytes, SHA-256 `5675e58f00c0672047f79b5618c671ec0681ddeefc0e3848d1b57423ccc4aa07`
- `seathaxn.pba`: 16,990 bytes, SHA-256 `252d900a7ced3826c1c403f55cab3a4e685ce9f8dfddbbcf283a3bd0c181b078`
- `hmicorespeller.pba`: 16,745 bytes, SHA-256 `f9d69095a88421e5528aa66593173889f70861fc6eb77fc6a050c7c948b7a156`

## 3. Production SuperStack blur: pass flags and target naming

The global archive contains the full production packages:
- `id8/widgetasset/blur_superstack_background/`
- `id8/widgetasset/blur_superstack_panel/`

The background PBW serializes:
- `eParam_Pass2 = 1`
- `eParam_Pass3 = 1`
- `eParam_RenderPassRank = 2102` as its base parameter default
- seven named pass objects: `copy_pass`, then H/V pairs 1, 2 and 3.

The scene PBX ping-pong chain uses:
- `default_offscreen_bitmap` as copy input;
- `superstack_offscreen_bitmap_vertical` and `superstack_offscreen_bitmap_horizontal` alternating through the blur pairs;
- scene camera `scene_camera` for the pass outputs.

The companion panel samples `superstack_offscreen_bitmap_vertical`. Its PBW uses `eParam_invScreenSize` (source alias `screen_size`), opacity default 1.0, scroll direction default 0 and scroll fade defaults [-10000, 1, 10000, 1].

The PBX render-pass records also serialize these ordered ranks and targets:

| Pass | Rank | Camera | Output target |
|---|---:|---|---|
| `copy_pass` | 30001 | `scene_camera` | `superstack_offscreen_vertical` |
| `blur_pass_1_horizontal` | 30002 | `scene_camera` | `superstack_offscreen_horizontal` |
| `blur_pass_1_vertical` | 30003 | `scene_camera` | `superstack_offscreen_vertical` |
| `blur_pass_2_horizontal` | 30004 | `scene_camera` | `superstack_offscreen_horizontal` |
| `blur_pass_2_vertical` | 30005 | `scene_camera` | `superstack_offscreen_vertical` |
| `blur_pass_3_horizontal` | 30006 | `scene_camera` | `superstack_offscreen_horizontal` |
| `blur_pass_3_vertical` | 30007 | `scene_camera` | `superstack_offscreen_vertical` |

No width, height, pixel format, component type or explicit scale factor for these offscreen targets was found in the inspected PBW/PBX/RES package records. The `eParam_invScreenSize` binding is a panel shader input, not proof of the offscreen allocation size. The separate `system_window_halfresolution` string occurs in `ShadowArea.pbw`; it must not be attributed to SuperStack blur without a source join.

Package source hashes:
- background PBW: `a96135482c70d32d8259c64b7ab74d190ab7882f492f6b9d05be8b8313478985`
- background PBX: `c6924a8c3f9fec86c9c1b5eccfde95d01bba8e5eac3d7d89923a0f18074bc3d1`
- background effects: `16f5d49b09b421f2a26a7f215c5d932954dfcf5571036bc39dd5e0f3a2684ec1`
- panel PBW: `8200e406bc436488aa4465c5db052084ae2c7e6b4a9b50403f2d4b8d2c539d18`
- panel PBX: `b432122a18526816855b515fb922e0c0fe9f26670bdf589e46fa1b6efcba81f2`
- panel effects: `a2df1f909b76e05fe7c49157acf4cdb26f7f3f4e1aff0f977c8f973ff125c8ab`

The production shader equations and Gaussian weights are documented in the parent report linked above.

## 4. Prototyping blur: current evidence gap

The hydrated `mgu22-global-id8` archive contains production `blur_superstack_background` and `blur_superstack_panel`, but its file inventory contains no `common/id8/prototyping_blur`, `blur_buffer_4pass`, `blur_buffer_motion`, `ImageBlurPassH1/H2` or `ImageBlurPassV1/V2` payloads.

This absence is scoped to the inspected artifact; it does not prove that the full firmware filesystem lacks those resources. The Git LFS export workflow on the shared research branch is intended to recover the complete package tree and parent HMI/PBA/PBW/config sources.

## 5. Export workflow and execution record

Canonical workflow:
`.github/workflows/export-mgu22-prototyping-blur.yml`

It checks out `research/mgu22-research-consolidation`, hydrates Git LFS, and collects:
- every `prototyping_blur` directory in full;
- all PBA and PBW files with original paths retained;
- Stage and production blur package directories and their PBX/RES/IDS/attribute companions;
- ConstRegistry/ColorRegistry and Stage configuration candidates;
- HMI loader/config files;
- per-file SHA-256, LFS inventory and an export report.

Execution record:
- First shared-branch run `47540093720` successfully completed checkout and Git LFS hydration, then failed in the collection step because the new export directory was discovered by its own `find` query and copied into itself.
- The collector now excludes `./export/*` as well as `.git`. The corrected run still needs a successful artifact confirmation; no artifact is claimed from the failed run.

## 5.1 Export run result and repository-source inventory correction

The corrected shared-branch workflow completed successfully in run `47540177190` and uploaded artifact `15940504424` (4,494 bytes). Inspection of its export report showed that the current research branch itself contains:
- 0 PBA files;
- 0 PBW files;
- 0 Stage/blur package files;
- 0 Git LFS-tracked objects on that branch;
- no `prototyping_blur` source directory.

The only matched registry candidate was this research Markdown report, not a firmware registry payload. Therefore the successful artifact is an inventory of an empty source scope, not the requested firmware export. It does **not** establish that the source is absent from every repository branch or from the original firmware corpus.

The workflow has consequently been expanded to fetch all remote refs and run `git lfs fetch --all origin`, then inspect each remote branch independently while preserving branch provenance in the archive. This is the next required source-discovery check. The all-refs scan result is not yet available at the time of this report update.

## 6. Next research steps

1. Obtain a successful shared-branch export artifact and inspect `prototyping_blur` in full: all four-pass/motion/window packages, shaders, PBW/PBX/RES/IDS and render-target definitions.
2. Resolve `StageBackground` graph outputs from PBW state inputs through exact uniform bindings; keep PBX defaults separate from PBW runtime defaults and global parent inputs.
3. Join each relevant PBA applet to its common parent PBW state container and recover the actual transition timing/conditions; the serialized parent-PBW assignments to `home/list/player/dimmed` are already mapped above.
4. Resolve all Stage color tokens through the actual ConstRegistry/ColorRegistry payloads and record provider precedence.
5. Find the offscreen allocation source (render-pass config, system window resource, renderer API or runtime metadata) to establish exact width, height, format, filtering and scale for each target.
6. Only after these joins, implement a WebGL reproduction and compare against source captures. Do not hard-code guessed framebuffer sizes or inferred StageType mappings.

## Evidence boundary

**Confirmed:** source-level StageType selector strings; global import proxy bindings; Stage PBW defaults and token aliases; serialized Stage PBX uniform defaults; actual PBA component names/inputs; production SuperStack blur pass topology, Pass2/Pass3 defaults and offscreen target names.

**Unresolved:** final live Stage uniform values after runtime overrides; complete PBA → common parent PBW coverage and runtime transition timing/visibility conditions beyond the representative applets joined above; numeric registry colors; prototyping_blur LFS payloads; offscreen buffer dimensions/format/scale; final blend/depth/cull state and pixel parity.


## 7. Superseding correction: all-refs export and prototype recovery (2026-12-05)

Sections 4–6 above describe the evidence state before the all-refs workflow completed. They are superseded by the successful run [47540476518](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47540476518), artifact `15942280190`.

The all-refs artifact inspected 10 remote refs and inventoried 23,819 reachable LFS object references. It recovered the complete 34-file `prototyping_blur` tree (56,533 bytes) from three branch-provenance copies with matching package-relative SHA-256 manifests. The dedicated current report contains the package inventory, exact four-pass and motion-pass shader kernels, ping-pong order, prototype display profile, Stage shader equations and WebGL implementation contract:

[MGU22 prototyping_blur recovery and WebGL render specification](oem-id8-prototyping-blur-and-webgl-render-spec-2026-12-05.md).

The prototype profile in `project.ini` explicitly enables `eva_PROTOTYPING_BLUR` at 2880×960. Its 3:1 ConstRegistry resolves MainScene to 2880×960×540. This is the scene/display viewport; it is not independently conclusive proof of each offscreen target's physical allocation dimensions. Pixel format, component type, filtering, wrap, alpha handling and internal scale remain unresolved.

The nested Stage `u_intensity` graph input edges are now recovered: node ID 8 receives `SpotBrightness` and nested node ID 19; node 19 references `MainMenu`, `Standard`, `Tablestack`, `Dimmed` and scalar constants 0.0/1.0. The proprietary operator/type enum is still unmapped, so final per-state `u_intensity` values and `clamp3.outputR` evaluation remain unresolved. The earlier references to graph “codes” should be read as serialized node IDs, not decoded operator codes.

The canonical research index and investigation summary were updated. The all-refs source recovery is complete; the remaining work is to identify the PBW graph operator schema and RAMSES offscreen allocation path, then validate the WebGL result against an OEM capture.
