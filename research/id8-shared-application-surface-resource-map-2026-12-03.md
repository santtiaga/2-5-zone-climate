# MGU22 shared application surface resource map (2026-12-03)

## Scope

This pass moves beyond climate-only assets and inventories reusable ID8 application-shell resources in the extracted MGU22 filesystem. The purpose is to ground the browser Native App Shell in shared application components, not Start Menu/Tiles page composition.

Repository source branch inspected: `work/mgu22-native-climate-shell`.

## Confirmed common-widget PBW definitions

Location:
`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/`

The repository contains LFS-backed common-widget definitions for:

- `ColorBackground.pbw`
- `StageBackground.pbw`
- `PanelBackground.pbw`
- `GraphicFrame.pbw`, `GraphicFrameReflection.pbw`
- `DirectTouchButton.pbw`, `BasicButtonRound.pbw`
- `BasicList.pbw`, `BasicPopup.pbw`, `BasicToolbelt.pbw`
- `Checkbox.pbw`, `Radiobutton.pbw`, `Textflat.pbw`
- `ShadowArea.pbw`, `ShadowGraphic.pbw`, `TouchAreaSeparators.pbw`
- selection-related definitions: `LT_Button_SelectionBar.pbw`, `LT_List_SelectionBar.pbw`, `LT_State_SelectionBar.pbw`, `SelectionbarBackgroundSharedProxy.pbw`, `SelectionbarBackAreaSharedProxy.pbw`, and `ImportAnimationClass_Tablet_SelectionBar.pbw`
- composition/import definitions: `ImportBackgroundOverlay.pbw`, `ImportStageBackground.pbw`, `ImportShadow.pbw`, `ImportPanels.pbw`, `ImportPanelsPopup.pbw`, `ImportSurfaceId.pbw`, `ImportForegroundElements.pbw`, `ImportMenuBarPanel.pbw`, `ImportBackArrowPanel.pbw`, and `ImportArrow.pbw`.

These files are present as Git LFS pointers in the repository tree; the 127–131 byte sizes are pointer files, not decoded PBW payloads. Do not treat their pointer contents as the widget definitions.

## Confirmed widgetasset delivery packages

Location:
`MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8/widgetasset/deliveries/`

Relevant package directories are present:

- `colorbackground`
- `background`
- `panel`
- `directtouch`
- `tiles`, `tilesshadow`
- `radiobutton`
- `rangehorizont`
- `slider`
- `textflat`
- `touchseparator`
- `stripline`, `masterline`, `buttonbarslider`

The `colorbackground` package contains a discrete `id8_colorbackground` asset bundle with `bitmaps.res`, `bitmaps.res.ids`, `effects.res`, `effects.res.ids`, `meshes.res`, `meshes.res.attributes`, `scene.pbx`, and `widget.pbw`.

Other package inventories confirm the same scene-resource pattern: bitmap/effect/mesh resource bundles plus a scene and widget definition. This is the appropriate source model for a layered browser reconstruction; a generic CSS gradient alone is not equivalent to these packages.

## Architectural joins already documented

The research notes `id8-panel-geometry-materials-applet-joins-2026-12-02.md` and `id8-native-application-shell-contracts-2026-12-02.md` already establish the following from recovered PBW/PBX payloads:

- SelectionBar is a multi-branch assembly: tile, menubar, triangle/cut-corner, edge and separate shadow branches.
- Basic panel uses a main panel surface plus corner, edge and shadow geometry.
- Popup panel has main tile, left/right corner/triangle, multi-edge and shadow branches.
- StageBackground has a dedicated background shader with multiple light-spot inputs and texture slots.
- DirectTouchButton includes a background, separate shadow and a segmented indicator branch.
- Application stage, panel background, titlebar/statusbar shared proxies, popup focus and GraphicFrame are distinct widget contracts.

Those conclusions should guide the browser DOM/CSS layer model. Do not collapse the components into a single card or one background image.

## New retrieval workflow

Added `.github/workflows/mgu22-surface-export.yml` to the implementation branch. It selectively hydrates the common-widget PBWs and shared surface delivery packages from Git LFS, packages the original resources, and decodes each available `bitmaps.res` using the repository's existing RAMSES bitmap decoder.

Workflow run:
`46983919094`

At report creation time the run was still in progress. No artifact contents have yet been inspected, so no claims are made here about decoded bitmap appearance, exact dimensions, mesh coordinates, or shader equations.

## Next steps after artifact retrieval

1. Inspect the decoded `ColorBackground`, `Stage`, `Panel`, `GraphicFrame` and `DirectTouchButton` bitmap atlases.
2. Parse scene PBX and effect manifests to map named render nodes to texture IDs and shader/effect IDs.
3. Decode mesh attributes/CTM data to obtain panel bounds, corner profiles and layer ordering.
4. Parse PBW contracts and compare against real application PBA references to establish actual parameter values and component use.
5. Apply only verified image assets and layer structures to `web-preview/mgu22-native-shell.html`; keep shader approximations labelled as approximations.
6. Keep climate-specific materials and generic app-shell materials separate. The same shared surface may be used by multiple apps, but that must be established through applet/resource joins rather than assumed.

## Implementation boundary

The current Native Shell preview has a new OEM color-token stylesheet, but its global panel/stage surface remains a project approximation. This resource map does not claim the surface reconstruction is complete. The vehicle runtime and the old working climate app remain untouched.
