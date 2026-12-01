# Global ID8 shared resources — second-pass structural findings — 2026-12-02

## Scope

This is a follow-up to the first successful global ID8 artifact. The focus is shared shell architecture, global constants/variants and the reusable graphics pipeline, not climate-specific behavior.

## OAP description cross-check

The recovered uiDescription.json contains nine top-level containers (IDs 1000–9000) and twenty-one components in total. The state inventory includes update consent, update confirmation, release notes with/without preview, low-disk-space warning and service menu. The file is therefore a main-app/system UI description, not a complete catalogue of all ID8 applications.

All nine container names/types and component names/types were enumerated from the JSON. XML and JSON share matching numeric IDs; the JSON adds semantic names, typed rows/properties and StringId text keys, while XML expresses layoutGroup membership and widget assignments.

## Global ordering and animation constants

system_constants.pbconst exposes a shared child sort-order vocabulary, including ChildSortOrderRank_Stage, _Main, _Splitscreen, _PopUp, _StatusBar, _ToolBelt, _Climate, _MenuDock, _Overlay, _Curtain, _BlitPass and _FakeLayer. This is strong evidence that the renderer/runtime uses named global ordering ranks across multiple UI regions and layers. The strings alone do not reveal their numeric values or exact compositing order.

The same constants resource contains global rendering/interaction parameters such as GlobalShadowStrength, GlobalShadowOffsetX, GlobalShadowOffsetZ, GlobalShadowBlurKernelSize, animation state names (Transition, AnimationIn, AnimationOut), tablet animation curve parameters, scrolling durations, touch/ZBE modality names, camera-control gesture parameters and seat-setting animation curve names.

This provides a broad global design/runtime vocabulary and a route to reconstruct cross-app visual behavior. Exact values still need decoding from the binary property/constant serialization.

## Variant registry

variantregistry_ext.pbvar exposes shared variants and runtime feature flags, including InputModality values eva_TOUCH_ONLY, ControllerModality, TouchModality and IdleModality; FES modes Sport, EcoPro and Comfort; IsStatusAreaVisible, IsRSE, IsColorCorrectionEnabled, ColorMode, SHOW_CONSTRUCTION_SITES_enabled, POSTPROCESS_COLORCORRECTION_enabled, OFFSCREEN_RENDERING_enabled, IsLeftHandDrive, steering_type, SHOW_WIP_enabled and speed-lock/performance-overlay flags.

It also exposes global asset identifiers for LiveCar road/energy-flow/adaptive-charge assets, ID8 charge cable and Smart Opener. This demonstrates that the variant registry bridges runtime vehicle/configuration state to shared visual features and asset selection. Names do not by themselves prove the condition logic or value types.

## Shared shell component details from embedded identifiers

BasicOverlay.pbw contains eParam_PanelSizePolicy, eParam_PanelType, popup, eParam_PanelCornerSizeZ, Global_PopupOverlay_Panel_CornerSizeZ, ContentPreferredSize, LayoutPreferredSizeScript, hmi_getChildLayoutPreferredSize, eParam_ContainerActiveTarget, eParam_DistanceToFocus and tablet position/rotation fields. This is evidence for adaptive overlay sizing and focus/position-aware presentation.

BasicPopup.pbw contains touch-intersection/content visibility controls, popup positioning, panel size/type/corner parameters, focus/visibility state, cursor-shadow visibility, content preferred size, arrow placement and references to Global_StatusbarHeight and Global_ClimateAreaHeight. The climate-area reference is a shared layout dimension in a generic popup widget; it is not evidence that the entire UI architecture is climate-centred.

PanelBackground.pbw exposes opacity/composition/container-active state, width/height adjustments, selection panel, left/right shadow wings and global panel shadow width/strength. StageBackground.pbw exposes stage/background asset references and state variants such as MainMenu, Home, Tablestack, List, Standard, Player and Dimmed, plus stage visibility/brightness and colour-mode parameters.

TitlebarSharedProxy.pbw and StatusbarAreaSharedProxy.pbw are explicit proxy/redirection widgets with shared-widget names, child visibility, container-active, opacity, focus and widget-description-list parameters. This supports a shared-region architecture rather than each app drawing title/status areas independently.

BasicButtonRound.pbw and OnOffSwitch.pbw expose focus, icon, external colour, opacity, enabled/checked states and touch-area assets. GraphicFrame.pbw exposes loading-animation dimensions/ratios and separate graphic/touch-feedback entrypoints.

## Graphics package structure

The selected blur_superstack_panel package includes widget.pbw, scene.pbx, meshes.res, meshes.res.attributes, effects.res and effects.res.ids. The attributes JSON describes a rectangle mesh with a_Position (Vector3fArray, count 4) and indexArray (UInt16Array, count 2). The PBX scene names a material mat_panel_background, uniforms u_color, u_opacity, u_invScreenSize, u_scrollAreaFadeParameters, u_scrollAreaInvWM and u_fadeDirection, plus shader shd_panel_background and shader source paths shaders/shd_panel_background.vert / .frag.

The effects ID sidecar maps hash 0x8EB50A4E985D656AD5291097F1590111 to shd_panel_background. This is a concrete join between an effect resource ID, a named shader and a PBX scene/material. It establishes a shader-driven, mesh-backed panel background with opacity and scroll-area fade inputs; exact shader math and pixel output require the shader source payload.

The blur_superstack_background package has the same general resource family, and should be compared against the panel variant in the next extraction.

## Icon library inventory

The recovered class_default icon directory contains 1,192 icon package directories. The full assetDB inventory contains 9,272 paths; the widgetasset inventory contains 1,714 paths; the shared common/id8/widget inventory contains 659 paths.

A representative icon package contains widget.pbw, wbitmaps.res and wbitmaps.res.ids. The example icon_CompassPerspective17 sidecar maps hash 0x8d9d6986c4e75973858f6f533cf21290 to icon_CompassPerspective17_V01.png. The bitmap payload itself is a RamsesVersion 27.0.140 resource, not a directly viewable PNG. A dedicated resource decoder or compatible Ramses tooling is needed to extract the actual pixels.

The colour registry VEHICLE_CARPAINT_colorregistry.pbc contains semantic keys such as CARPAINT_BASE_*, CARPAINT_SPEC_* and CARPAINT_REFL_* for production paint colours. It is a vehicle-colour registry, not the general UI palette; do not use it as evidence for global HMI surface/text colours.

## What this establishes

- Global ID8 uses shared named ordering ranks and common interaction/animation constants.
- App-wide title/status regions are exposed through shared proxies/redirection widgets.
- Generic overlays and panels are parameterized by preferred size, focus, opacity, corner, shadow and layout state.
- Shared background assets can be scene/material/shader based, not merely static bitmaps.
- The icon corpus is large (1,192 class_default packages) and has stable hash-to-filename sidecars.
- Vehicle paint colour data is separate from the still-unrecovered general UI colour registry.

## Next steps

1. Decode protobuf-like PBW/PBVAR/PBC/PBCONST payloads and recover numeric values for sort ranks, geometry constants, animation durations and global shadow parameters.
2. Extract or locate the shader sources referenced by scene.pbx, then document panel/background blur, opacity and fade behavior.
3. Find the general ID8 system colour registry and decode actual UI colour tokens; keep car-paint colours separate.
4. Identify a Ramses 27.0.140 resource decoder to export wbitmaps.res and build an icon atlas with the .ids hash mapping.
5. Expand extraction to Media, Communication, Navigation, LiveCar and Apps, and locate app-specific OAP descriptions.

## Confidence

- High: file inventory counts, embedded identifiers, exact mesh attribute metadata, PBX shader/material/uniform names, icon sidecar mapping and registry key strings.
- Medium: architectural interpretation of shared proxies, dynamic overlays and renderer layering; corroborated by multiple PBW identifiers but not yet by runtime traces.
- Not established: numeric token values, exact layer order, actual rendered colours, shader equations, icon pixel contents and complete app/navigation coverage.