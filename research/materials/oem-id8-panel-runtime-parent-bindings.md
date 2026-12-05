# OEM ID8 panel runtime parent bindings

Date: 2026-12-05

This report connects the three decoded panel deliveries to the MGU22 global ID8 widget hierarchy. It answers which parent widget selects each panel scene and which runtime parameters are passed into the child widget. It does not infer unknown node-code semantics.

## PanelType → delivery resolution

`PanelBackground.pbw` contains the dynamic import `ImportPanelBackgroundPanelType`. Its serialized asset map resolves these values:

| PanelType | Asset |
|---|---|
| popup | `deliveries/panel/id8_panel_popup` |
| overlay | `deliveries/panel/id8_panel_widget_overlay_element` |
| toolbelt | `deliveries/panel/id8_panel_toolbelt` |
| toolbelt_8_2 | `deliveries/panel/id8_panel_toolbelt_8_2` |
| tiles | `deliveries/panel/id8_panel_tiles` |
| banner | `deliveries/panel/id8_panel_banner` |
| statusbar | `deliveries/panel/id8_panel_statusbar` |
| functionbar | `deliveries/panel/id8_panel_functionbar` |
| functionbarNoShadowEars | `deliveries/panel/id8_panel_functionbar` |
| specialcharacters | `deliveries/panel/id8_panel_basic` |
| selectionbar | `deliveries/panel/id8_panel_selectionbar` |
| welcomegoodbye | `deliveries/panel/id8_panel_welcome_goodbye` |
| **Fallback asset** | `deliveries/panel/id8_panel_basic` |

The `PanelBackground.pbw` parameter default is `eParam_PanelType="default"`. The `ImportPanels.pbw` parent also defaults `eParam_PanelType` to `"default"`. There is no explicit `default` key in the dynamic map; the final asset entry is the fallback, so the default resolves to `id8_panel_basic`.

Consequences for the three target scenes:
- `id8_panel_basic`: default fallback and `specialcharacters`
- `id8_panel_functionbar`: `functionbar` and `functionbarNoShadowEars`
- `id8_panel_selectionbar`: `selectionbar`

The two Functionbar panel types resolve to the **same asset path**. There is no separate no-shadow-ears geometry delivery in this map; any difference must come from parameter/visibility state.

## ImportPanels → PanelBackground

`ImportPanels.pbw` creates child instance `panel_BG` of type `eWidgetType_PanelBackground`. Its explicit input bindings are:

| PanelBackground input | Parent source |
|---|---|
| eParam_ChildSortOrderRank | eParam_PanelChildSortOrderRank |
| eParam_Visible | eParam_PanelVisibleInternal |
| eParam_Opacity | eParam_PanelOpacityInternal |
| eParam_ContainerActive | PanelContainerActive |
| eParam_PanelType | eParam_PanelType |
| SelectionPanel | SelectionPanel |
| eParam_CornerSizeZ | eParam_PanelCornerSizeZ |
| eParam_CornerLeftVisible | raw node code 35, input eParam_CornerLeftVisible |
| eParam_CornerRightVisible | raw node code 35, input eParam_CornerRightVisible |
| NavigationTransparency | NavigationTransparency |
| SecondLevel | SecondLevel |
| ShadowRight | raw node code 35, input ShadowRight |
| ShadowEarRight | raw node code 35, input ShadowEarRight |
| PanelEdgesOnly | PanelEdgesOnly |
| PanelBackgroundOpacity | PanelBackgroundOpacity |
| PanelWidthAdjustment | eParam_PanelWidthAdjustment |
| PanelHeightAdjustment | eParam_PanelHeightAdjustment |

The parent defaults include:
- `eParam_PanelType="default"`
- `PanelWidthAdjustment=0`, `PanelHeightAdjustment=0`
- `PanelBackgroundOpacity=1`
- `PanelEdgesOnly=0`
- `NavigationTransparency=0`
- `SecondLevel=0`
- `ShadowRight=0`, `ShadowEarRight=0`
- `SelectionPanel=0`
- `eParam_PanelSizePolicy=0`

The parent also declares default position `[0,0,0]`, size `[20,0,20]`, panel visibility 1, visibility-controlled-by-container-active 1, child sort rank 0, and left/right corner visibility 1. These are serialized parent defaults, not measured on-screen dimensions.

## PanelBackground → selected panel asset

Inside `PanelBackground.pbw`, the child asset instance is named `Panel`. Its parameter bindings include:

| Child input | Source |
|---|---|
| SizeX | nested raw node code 6; inputs eParam_WidgetWidth and PanelWidthAdjustment |
| SizeZ | nested raw node code 6; inputs eParam_WidgetHeight and PanelHeightAdjustment |
| CornerSizeZ | eParam_CornerSizeZ |
| OffsetX | eParam_SecondLevelBar_Width |
| ShadowWidth | Global_Panel_ShadowWidth |
| ShadowStrength | Global_Panel_ShadowStrength |
| CornerLeft / CornerRight | CornerLeft / CornerRight |
| CornerLeftVisible / CornerRightVisible | CornerLeft / CornerRight |
| NavigationTransparency | NavigationTransparency |
| SecondLevel | raw node code 35, input SecondLevel |
| EdgesOnly | PanelEdgesOnly |
| BackgroundOpacity | PanelBackgroundOpacity |

Raw node code 6 matches the `addDoubleLinear` family observed in the decoded panel PBWs. The input structure therefore supports the width/height adjustment join, but the code itself is retained as raw evidence rather than globally assigned a semantic enum.

The PanelBackground parameter defaults include `Opacity=1`, `Composition=1`, `ContainerActive=1`, `PanelType="default"`, `SelectionPanel=0`, `CornerLeftVisible=1`, `CornerRightVisible=1`, `PanelWidthAdjustment=0`, `PanelHeightAdjustment=0`, `ShadowVisible=1`, `NavigationTransparency=1`, `PanelEdgesOnly=0`, `PanelBackgroundOpacity=1`, and `SecondLevel=0`. `eParam_CornerSizeZ` is aliased to `List_Panel_CornerSizeZ`; shadow inputs are exposed as same-name parameters.

Note the override: ImportPanels supplies `NavigationTransparency=0` by default, while PanelBackground's own standalone PBW parameter default is 1. The parent value is the relevant input when the widget is hosted through ImportPanels.

## Separate SelectionBar import paths

### ImportMenuBarPanel

`ImportMenuBarPanel.pbw` directly imports `deliveries/panel/id8_panel_selectionbar` as `MenuBarPanel`.

| SelectionBar input | Source |
|---|---|
| Opacity | FinalMenuBarPanelOpacity |
| eParam_Visible | eParam_MenuBarPanelVisibility |
| SizeX | MenuBarPanelSizeX |
| SizeZ | MenuBarPanelSizeZ |
| CornerSizeZ | SelectionBar_Panel_CornerSizeZ |
| List / Navigation / Player | constant 0 |
| Shadow | constant 1 |
| MenubarLeft | eParam_MenuBarPanelLeft |
| MenubarRight | raw node code 0, input eParam_MenuBarPanelLeft |

Parent outputs:
- `MenuBarPanelSizeX` ← `Global_BackAreaWidth`
- `MenuBarPanelSizeZ` ← `MainScene_Height`
- `FinalMenuBarPanelOpacity` is a raw node-code-8 expression with inputs `eParam_TabletContentOpacity` and `eParam_MenuBarPanelOpacity`
- panel position and rotation defaults are `[0,0,0]`
- visibility and left-side defaults are 1
- `eParam_MenuBarPanelOpacity` starts at 0

Signals set the opacity parameter: `ScrollAreaScrolled` writes 1.0; `ScrollAreaNotScrolled` writes 0.0. This is a separate parent route to the same SelectionBar delivery, not a different scene.

### SelectionbarBackgroundSharedProxy

`SelectionbarBackgroundSharedProxy.pbw` also imports `deliveries/panel/id8_panel_selectionbar`, as child `BGPanel`.

Its inputs include:
- `SizeX` ← `SelectionList_ClosedSelectionWidth`
- `SizeZ` ← `eParam_WidgetHeight`
- `CornerSizeZ` ← `SelectionBar_Panel_CornerSizeZ`
- `ContainerActive` ← `eParam_ContainerActive`
- `Opacity` ← nested raw node code 10 using `eParam_TabletFocused`, `OverrideOpacityWhenNotFocused` and `eParam_Opacity`
- `List` and `Player` ← nested raw node-code-35 expressions
- `NavigationTransparency` ← nested raw node code 18 using Navigation/VideoPlayer/UsedBGPanel inputs, `Global_SelectionBarPanelNavigationTransparency` and constant 0
- `Shadow` ← nested raw node code 18 using Navigation/UsedBGPanel and constants 1 and 0
- `Transparent` ← constant 0

This proxy is another runtime context for the same SelectionBar geometry. Its nested expressions are preserved in the decoder output; node codes 10, 18 and 35 are not assigned invented meanings.

## Source hashes

| Source | SHA-256 |
|---|---|
| `PanelBackground.pbw` | `8956fdd3fd67b97047401baa1c889773eba9c9f0366b10f2167f37ce82315dd3` |
| `ImportPanels.pbw` | `046b1fd9a927746b4c2b260dea57fdb13db7c0ab09e3ec27b0839f8426b8e172` |
| `ImportMenuBarPanel.pbw` | `810e81aaa68251715d485e24edd3c03cec5caf1a649cc42382de9569d0e93a8d` |
| `SelectionbarBackgroundSharedProxy.pbw` | `55baad0c8421dcf9f294e215e5e98a7aad518187aaeea47d8fc18457e950fc9f` |

All four PBWs are from `mgu22-global-id8.zip`, under `ivi/common/id8/widget/`.

## Reproducibility

The decoder uses Python standard library plus the shared PBX/PBW protobuf helpers:

```bash
python3 research/tools/decode_panel_parent_bindings.py \
  PanelBackground.pbw ImportPanels.pbw ImportMenuBarPanel.pbw \
  SelectionbarBackgroundSharedProxy.pbw \
  --out panel-parent-bindings.json
```

Validation checks the default fallback, Functionbar and SelectionBar asset paths, and both direct SelectionBar import routes. The extracted inputs passed with zero validation errors.
