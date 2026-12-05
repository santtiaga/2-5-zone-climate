# MGU22 PanelBackground PBW: first LFS decode checkpoint — 2026-12-03

## Scope and provenance

- Source branch checked out by workflow: `work/mgu22-native-climate-shell` (read-only).
- Export workflow: `.github/workflows/export-panelbasic-lfs.yml` on `research/mgu22-resource-id-joins`.
- Workflow run: https://github.com/santtiaga/2-5-zone-climate/actions/runs/47078897389
- Artifact: `panelbasic-lfs-export`, artifact ID `15705721776`, SHA-256 `996238be44e4a4a37cb9179d60f3e80e975f6fb40a5b1632047670e3712e27cf`.
- The artifact download is a ZIP containing a second ZIP; the inner archive contains `export/pbw`, checksum manifest, and an empty `export/widgetasset` directory.
- `PanelBackground.pbw` is the actual 4,183-byte LFS payload, not a pointer. Its SHA-256 is `8956fdd3fd67b97047401baa1c889773eba9c9f0366b10f2167f37ce82315dd3`, matching the previously observed LFS object digest.

## PBW structure recovered

The PBW is a protobuf wire-format binary with nested length-delimited messages. Even without the generated schema, field traversal and embedded identifiers expose a usable graph. Top-level `PanelBackground.pbw` contains:
- widget type `eWidgetType_PanelBackground`;
- widget instance `Panel` / `eWidgetType_Asset`;
- property/parameter declarations and defaults;
- panel shadow/edge/corner subnodes and their effect references;
- `ImportPanelBackgroundPanelType` subgraph mapping panel types to asset IDs.

This is direct payload evidence, not inference from the web preview.

## PanelBackground properties and defaults

| Property | Binding / default | Meaning established by PBW |
|---|---|---|
| `Opacity` | `eParam_Opacity = 1.0` | panel opacity |
| `Composition` | `eParam_Composition = 1.0` | composition scalar |
| `ContainerActive` | `eParam_ContainerActive = 1.0` | active-state scalar |
| `PanelType` | `default` | type selector |
| `SelectionPanel` | `0.0` | selection-panel mode flag |
| `CornerSizeZ` | `List_Panel_CornerSizeZ` | data-list driven corner height |
| `CornerLeftVisible` | `1.0` | left corner visible by default |
| `CornerRightVisible` | `1.0` | right corner visible by default |
| `PanelWidthAdjustment` | `0.0` | width adjustment |
| `PanelHeightAdjustment` | `0.0` | height adjustment |
| `ShadowVisible` | `true` | shadow visibility |
| `NavigationTransparency` | `1.0` | navigation transparency control |
| `PanelEdgesOnly` | `false` | edge-only rendering off |
| `PanelBackgroundOpacity` | `1.0` | background opacity |
| `SecondLevel` | `false` | second-level mode off |

Additional parameter declarations:
- `ShadowWidth -> Global_Panel_ShadowWidth`
- `ShadowStrength -> Global_Panel_ShadowStrength`
- `OffsetX -> eParam_SecondLevelBar_Width`
- `CornerSizeZ -> eParam_CornerSizeZ`

The corner visibility logic is explicitly data-driven:
- right: `eParam_WidgetWidth` compared against `List_Panel_RightCornerVisible_minSizeX`, and `eParam_WidgetHeight` against `List_Panel_RightCornerVisible_minSizeZ`, producing `eParam_CornerRightVisible`;
- left: corresponding `List_Panel_LeftCornerVisible_minSizeX` and `List_Panel_LeftCornerVisible_minSizeZ`, producing `eParam_CornerLeftVisible`.

The actual list values are not in the PanelBackground default message and remain to be joined from the list/constants source.

## Confirmed asset type map

The `ImportPanelBackgroundPanelType` subgraph contains these panel-type keys and asset paths:

| Panel type | Asset path |
|---|---|
| `popup` | `deliveries/panel/id8_panel_popup` |
| `overlay` | `deliveries/panel/id8_panel_widget_overlay_element` |
| `toolbelt` | `deliveries/panel/id8_panel_toolbelt` |
| `toolbelt_8_2` | `deliveries/panel/id8_panel_toolbelt_8_2` |
| `tiles` | `deliveries/panel/id8_panel_tiles` |
| `banner` | `deliveries/panel/id8_panel_banner` |
| `statusbar` | `deliveries/panel/id8_panel_statusbar` |
| `functionbar` | `deliveries/panel/id8_panel_functionbar` |
| `functionbarNoShadowEars` | `deliveries/panel/id8_panel_functionbar` |
| `specialcharacters` | `deliveries/panel/id8_panel_basic` |
| `selectionbar` | `deliveries/panel/id8_panel_selectionbar` |
| `welcomegoodbye` | `deliveries/panel/id8_panel_welcome_goodbye` |
| `default` | `deliveries/panel/id8_panel_basic` |

This establishes that functionbar and selectionbar use distinct panel assets, while `functionbarNoShadowEars` shares the functionbar asset and differs by mode/flags. The asset payloads themselves were not present in the archive: `export/widgetasset` is empty. Their exact repository path and LFS include pattern still need to be resolved.

## Panel subgraph and effects

PBW declares nodes:
- `ShadowRight`
- `ShadowLeft`
- `ShadowEarRight`
- `ShadowEarLeft`
- `ShadowSelectionNavi`
- `CornerRight`
- `CornerLeft`
- `PanelBasicShadow`

The five shadow nodes are bound to effect name `PanelBasicShadow` and have default scalar `0.0` in the shadow subgraph. The top-level shadow visibility property defaults to true; these node values are separately controlled and must not be conflated.

Corner subgraphs are nontrivial nested payloads (254 and 251 bytes respectively); their full numeric/property graph remains to be decoded. Do not treat the presence of the corner nodes as proof of final mesh dimensions.

## Cross-PBW joins confirmed by extracted payload strings

### `ImportPanels.pbw`
- imports `panel_BG` as `eWidgetType_PanelBackground`;
- maps child-sort rank, panel visibility, panel opacity, container active, panel type, corner size, left/right corner visibility, navigation transparency, second-level, right shadow, right shadow ear, edges-only, background opacity, width adjustment and height adjustment into panel parameters;
- exposes `panelBGRenderPass`, `Entrypoint_BackgroundDynamic`, and `Entrypoint_Background`;
- contains `eParam_PanelSize`, `eParam_PanelPosition`, and `eParam_PanelSizePolicy` joins.

This is the first confirmed import/consumer edge from an app-level panel contract into PanelBackground.

### `ImportMenuBarPanel.pbw`
- imports asset `deliveries/panel/id8_panel_selectionbar`;
- maps `SizeX -> MenuBarPanelSizeX`, `SizeZ -> MenuBarPanelSizeZ`, `CornerSizeZ -> SelectionBar_Panel_CornerSizeZ`;
- position/rotation/visibility/left-side and opacity are externally parameterized;
- references `Global_BackAreaWidth`, `MainScene_Height`, `eParam_TabletContentOpacity`, and scroll-state opacity transitions.

### `SelectionbarBackgroundSharedProxy.pbw`
- shared asset ID: `deliveries/panel/id8_panel_selectionbar`;
- `SizeX -> SelectionList_ClosedSelectionWidth`;
- `SizeZ -> eParam_WidgetHeight`;
- `CornerSizeZ -> SelectionBar_Panel_CornerSizeZ`;
- `Opacity -> eParam_Opacity`;
- navigation transparency is tied to `Global_SelectionBarPanelNavigationTransparency`;
- `UsedBGPanel` branches include `Navigation`, `VideoPlayer`, and `Player`.

### `LT_State_SelectionBar.pbw` and `LT_List_SelectionBar.pbw`
- state assembles `LT_List_SelectionBar`, the shared selection-bar background and back-area proxies, statusbar back arrow, shadow area and tablet render passes;
- list references `SelectionBar_TopMargin_1Element` through `SelectionBar_TopMargin_5Element`, `SelectionBar_Spacing_2Element` through `SelectionBar_Spacing_5Element`, and `SelectionBar_Element_Height` / `SelectionBar_Element_Height_5Elements`;
- these constants are the next target for recovering exact selectionbar geometry.

## Important limits / next work

1. The export currently contains all common widget PBWs (including the relevant panel and selectionbar PBWs), but no panel widgetasset payloads. The directory filter in the workflow did not match the actual storage layout. Next locate the asset paths `deliveries/panel/id8_panel_basic`, `id8_panel_functionbar`, and `id8_panel_selectionbar` in the repository and revise the export to pull their real LFS paths.
2. Decode the nested `CornerRight` and `CornerLeft` PBW graphs fully, including their geometry inputs and size thresholds.
3. Join the constants `List_Panel_*minSize*`, `List_Panel_CornerSizeZ`, `Functionbar_SecondLevelBar_Width`, and `SelectionBar_Panel_CornerSizeZ` to their actual registry/list definitions.
4. Extract asset payloads and match their resource IDs, meshes, effects, samplers and uniforms to the already decoded PanelBasic mesh/shader inventory.
5. Keep Native Shell, `main`, and the legacy climate app untouched until these joins and numeric values are established.

## Integrity note

The exported `SHA256SUMS.txt` records the PBW file digests. The PanelBackground digest matches the LFS pointer digest previously recorded, proving the workflow fetched the exact intended object. No source branch or app implementation was edited during this analysis.
