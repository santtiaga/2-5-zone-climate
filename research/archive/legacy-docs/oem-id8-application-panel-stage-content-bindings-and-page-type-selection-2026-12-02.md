# MGU22 application panel and stage Content bindings, page-type selection and asset defaults — 2026-12-02

## Scope

This pass continues the reverse-engineering of internal application screens. It excludes Start Menu, tile pages, MenuDock and Toolbelt artwork as application-style references.

It joins three layers that had previously been studied separately:
1. page-shell PBWs and their `PanelType` / `StageType` defaults;
2. `PanelBackground` / `StageBackground` widget inputs;
3. the actual generated-asset PBWs which connect named Content inputs to shader uniforms.

The package extraction used for this pass completed in GitHub Actions run `46826041924` (28,319,237-byte artifact, SHA-256 `a9be679a9655ce42dcb76a52e079f2293e8cdcbab39e5236f5be1c97dd0c6b07`). Source PBWs were hashed independently. The decoded schemas preserve unknown fields; no undocumented protobuf field IDs have been assigned meanings.

## 1. Page-shell types now have a more exact selection contract

### BasicList

- Root widget type: `eWidgetType_ListBasic`.
- Imports the titlebar and `ImportPanels`.
- Does not author a separate `PanelType` value on the root.
- `PanelBackground.pbw` defaults `eParam_PanelType` to `default`, and `ImportPanels.pbw` passes that page input to its `panel_BG` child.
- Thus the standard list/table shell resolves to the `default` PanelBackground mode unless overridden by an owning page or higher-level composition.

This is the best evidence-backed baseline for panel-backed internal list/settings pages.

### BasicPlayer

- Root widget type: `eWidgetType_PlayerBasic`.
- Authored `eParam_PanelType = player`.
- Authored `eParam_StageType = player`.
- Authored default `eParam_PanelVisible = 0` (false).
- Imports both `ImportPanels` and `ImportStageBackground`.

The exact player panel asset selection is still unknown. No `id8_panel_player` package is present in the extracted generic panel set, and the `ImportPanelBackgroundPanelType` selector implementation is not present in the PBW corpus. Therefore `player` is confirmed as a semantic panel-mode value, but it is **not** safe yet to claim that it selects `WIDGET_PANEL_BASIC`.

The important visual conclusion is that BasicPlayer has two independently configured layers: a player-stage background and an optional panel. The panel is hidden by default, rather than being an always-visible card.

### BasicOverlay vs BasicPopup

These are distinct composition paths:

- `BasicOverlay` root is `eWidgetType_OverlayBasic`. It sets `PanelType = popup`, uses the token `Global_PopupOverlay_Panel_CornerSizeZ`, and imports the ordinary `ImportPanels` path. Its `popup` type semantically matches the separately extracted `WIDGET_PANEL_POPUP` asset, but the selector's internal enum-to-package table is not available, so the exact join remains a high-confidence candidate rather than a proven implementation line.
- `BasicPopup` uses `ImportPanelsPopup` and a dedicated `eWidgetType_PopupTouchBG` path, together with independent background-overlay, cursor, arrow and popup animation components. It must not be reconstructed as BasicOverlay with a bigger list; it is a separate popup container composition.

### Actual app page usage

- `LT_State_MediaPlayer` root widget is `eWidgetType_PlayerBasic`. It composes List, MetaInfo, Video and a selection-bar background proxy. This links the actual MediaPlayer page archetype to BasicPlayer's player shell.
- `LT_State_SeatSettings` root is `eWidgetType_TabletCursor`, explicitly imports `ImportStageBackground`, sets `StageType = player`, and does not import `ImportPanels`.
- `LT_State_SeatSettings_Rueko` root is `eWidgetType_FullScreenBasic`, also imports `ImportStageBackground`, sets `StageType = player`, and does not import `ImportPanels`.

This confirms that StageBackground is reused behind full-screen/spatial application pages without a generic PanelBackground. SeatSettings is not a panel-backed BasicList page.

## 2. Standard panel asset: exact Content interface and model defaults

Asset package:
`id8/widgetasset/deliveries/panel/id8_panel_basic/widget.pbw`

Identity:
- `WidgetNameHint = WIDGET_PANEL_BASIC`
- root type `eWidgetType_Generate / eWidgetType_Model`
- model scene `scene.ptx`

### Declared model defaults

| Input | Default |
|---|---:|
| `SizeX` | 600 |
| `SizeZ` | 700 |
| `CornerSizeZ` | 300 |
| `ShadowWidth` | 50 |
| `ShadowStrength` | 0.7 |
| `NavigationTransparency` | 0 |
| `Opacity` | 1 |
| `ContainerActive` | 0 |
| `Composition` | 0 |

These are authored defaults in the asset PBW, **not final screen-space pixel measurements**. The parent `PanelBackground` model passes `SizeX/SizeZ` from the widget width/height and panel width/height adjustments. It also maps `CornerSizeZ` to the symbolic `List_Panel_CornerSizeZ` token, and maps `ShadowWidth` / `ShadowStrength` to `Global_Panel_ShadowWidth` / `Global_Panel_ShadowStrength`. Therefore the effective BasicList panel values remain dependent on page geometry and token resolution.

### Content input aliases

The asset's public input names map to the following Content names:

| Asset input | Mapped Content input |
|---|---|
| `CONTENT_CID_SECONDARY_GREY` | `Content_Panel_P1` |
| `CONTENT_CID_PRIMARY_GREY` | `Content_Panel_P3` |
| `Content_Panel_P2` | `Content_Panel_P2` |
| `Content_Triangle_T1` | `Content_Panel_Triangle_T1` |
| `Content_Triangle_T2` | `Content_Panel_Triangle_T2` |
| `Content_Panel_Edge_E1` | `Content_Panel_Edge_E1` |
| `Content_Panel_Edge_E3` | `Content_Panel_Edge_E3` |

For each color input, the PBW provides a corresponding `*_V4` wrapper. The scene uses these V4 forms for the shader connections.

### Actual shader-uniform binding

The main panel surface `panelShape` has:
- `u_ColorA` ← `CONTENT_CID_SECONDARY_GREY_V4`;
- `u_ColorB` ← `CONTENT_CID_PRIMARY_GREY_V4`;
- `u_ColorC` ← `Content_Panel_P2_V4`.

The top and bottom triangle materials consume `Content_Triangle_T1_V4` and `Content_Triangle_T2_V4). The right/left edge shape consumes `Content_Panel_Edge_E1_V4` and `Content_Panel_Edge_E3_V4`. Shadow branches use `Black_V4`.

This is a stronger connection than simply knowing the shader has three color uniforms: the source asset PBW explicitly says which Content inputs drive those uniforms.

## 3. Popup panel asset: independent Content roles and defaults

Asset package:
`id8/widgetasset/deliveries/panel/id8_panel_popup/widget.pbw`

Identity:
- `WidgetNameHint = WIDGET_PANEL_POPUP`
- model scene `scene.ptx`.

### Declared defaults

| Input | Default |
|---|---:|
| `CornerSizeZ` | 10 |
| `Opacity` | 1 |
| `NavigationTransparency` | 0 |
| `EdgesOnly` | false |
| `BackgroundOpacity` | 1 |

The corner default is not necessarily the final BasicOverlay value: the page shell supplies `Global_PopupOverlay_Panel_CornerSizeZ` through the PanelBackground input contract.

### Shader bindings

The popup face deliberately reverses/reorders the semantic P1/P2/P3 roles compared with Basic panel:
- `u_ColorA` ← `Content_Panel_P3_V4`;
- `u_ColorB` ← `Content_Panel_P2_V4`;
- `u_ColorC` ← `Content_Panel_P1_V4`.

Its combined edge mesh uses five independent inputs:
- `u_Color1` ← `Content_Panel_Edge_E1_V4`;
- `u_Color2` ← `Content_Panel_Edge_E2_V4`;
- `u_Color3` ← `Content_Panel_Edge_E3_V4`;
- `u_Color4` ← `Content_Panel_Edge_E6_V4`;
- `u_Color5` ← `Content_Panel_Edge_E7_V4`.

The two triangle sources are `Content_Panel_Triangle_T1_V4` and `Content_Panel_Triangle_T2_V4). Its shadow uses `Content_Global_Shadow_V4`.

This confirms that the popup is not only a different mesh/edge construction: it has its own Content input palette and a different order of face-color roles.

## 4. StageBackground: exact color inputs used by the fullscreen stage shader

Asset package:
`id8/widgetasset/deliveries/background/Stage/id8_Background_Stage/widget.pbw`

Identity:
- `WidgetNameHint = WIDGET_BACKGROUND`;
- model scene `scene.ptx`;
- declared default geometry `SizeX = 1920`, `SizeZ = 720`;
- `SpotBrightness = 1`, `Dimmed = 0`.

### Shader bindings

| Shader uniform | Content input |
|---|---|
| `u_ColorA` | `Content_Background_B1_V4` |
| `u_ColorB` | `Content_Background_B2_V4` |
| `u_ColorGlow` | `Content_Background_B3_V4` |
| `u_Color_Spot_B` | `Content_Background_B5_V4` |
| `u_Color_Spot_A` | `Content_Background_B6_V4` |
| `u_dim` | `Dimmed` |
| `u_home` | `MainMenu` |

The PBW declares `Content_Background_B4` and constructs a `Content_Background_B4_V4` wrapper, but no scene material uniform in this widget binds that input. It is an unconsumed declared input in the inspected scene version; its wider/legacy role is not established.

The application-relevant stage modes used by BasicPlayer and SeatSettings are the `player` stage mode. `MainMenu` is a shader mode input in the generic asset but is not used as a style reference for internal app pages.

## 5. What can and cannot be resolved from the current registries

The extracted common registries include:
- `system_colorregistry.pbc` — only ten generic constants (`COLOR_BLACK`, translucent black, primary colors, white, yellow and three gray levels);
- `system_constants.pbconst` — common animation, scroll and generic shadow constants;
- `variantregistry_ext.pbvar` and `variantregistry_ext_car.pbvar` — input modality and color-mode variants, among other feature variants.

These files do **not** provide the runtime values for:
- `Content_Panel_P1/P2/P3`;
- `Content_Panel_Edge_*`;
- `Content_Panel_Triangle_*`;
- `Content_Global_Shadow`;
- `Content_Background_B1..B6);
- `List_Panel_CornerSizeZ`;
- `Global_Panel_ShadowWidth`;
- `Global_Panel_ShadowStrength`;
- `Global_PopupOverlay_Panel_CornerSizeZ);
- `Global_PanelNavigationTransparency).

The Content IDs are named shader input references, not final numeric RGB literals in the recovered PBWs. The small system color registry cannot be substituted for the panel/stage Content palette. Likewise, the asset's default `ShadowWidth=50` and `ShadowStrength=0.7` must not be reported as effective runtime values because the PanelBackground wrapper replaces them with token inputs.

## 6. Reusable implementation conclusions

1. Treat BasicList's `default` panel path, BasicPlayer's `player` mode, BasicOverlay's `popup` mode and BasicPopup's separate container as distinct page-shell states.
2. Keep StageBackground independent from PanelBackground. MediaPlayer uses the BasicPlayer shell; SeatSettings and Rueko explicitly use `StageType=player` without ImportPanels.
3. Preserve the exact basic panel color ordering P1/P3/P2 and popup ordering P3/P2/P1. The two assets do not share the same face-color role order.
4. Keep edge/trinagle/shadow Content inputs independent. The popup has five edge color inputs, while the basic panel has two.
5. Keep `Content_Background_B4` in the data model as a declared-but-unbound input until another scene/program proves its use.
6. Use asset defaults only as fallback defaults; respect parent inputs and token-driven overrides.

## Machine-readable bindings

The accompanying file `docs/data/oem-id8-application-panel-stage-content-bindings-2026-12-02.json` records the page-shell values, asset defaults, shader uniform/Content mappings and unresolved fields for programmatic reuse.

## Source hashes

### Common widget PBWs
- `BasicList.pbw`: `cd8298bfef5e428a7106dba009d599d445a12eda240f337eaba80bd9d899a04a`
- `BasicPlayer.pbw`: `575a843bfa6055699cd54955bc8fa314b6fbcda377b0302dc7af4f0763a5d0a3`
- `BasicOverlay.pbw`: `92f6517f1652be09225e95bcdc79d6b35baf8913d09f8a1c9b0ea9f230d29313`
- `BasicPopup.pbw`: `8ec2de0659d3ebe65cf34fdf877ffada465661bf1879c96c729181e601ecc842`
- `PanelBackground.pbw`: `8956fdd3fd67b97047401baa1c889773eba9c9f0366b10f2167f37ce82315dd3`
- `ImportPanels.pbw`: `046b1fd9a927746b4c2b260dea57fdb13db7c0ab09e3ec27b0839f8426b8e172`
- `ImportPanelsPopup.pbw`: `712579049e903da7523b19df897e859db64332bd6163d91f19ed689c274a2099`
- `StageBackground.pbw`: `c1d3611f5beb27742446e18826f9bd315456ab1488e8b25d6de10d04a78c5861`
- `LT_State_MediaPlayer.pbw`: `45afcc0f058ae874e16deb6fb30c2d27f4798371c689f464a7b60c4e3a84e8f0`
- `LT_State_SeatSettings.pbw`: `9fd21672e2f70e16ef5985fd4fec0d10a481a29dcdd76629fd737c5ef0ba44ca`
- `LT_State_SeatSettings_Rueko.pbw`: `3b7cccc13767bfbd0819f084ea41fc386c674135aa226d16dd21212e169efd96`

### Generated asset PBWs
- `id8_panel_basic/widget.pbw`: `3057f5d948983f9e046dc1cc53a1ae1c25e7c5b2ae31d532e69447b10cd6977c`
- `id8_panel_popup/widget.pbw`: `813596f9036a36a6027de6d7cbc13fbfd8701abaa86f85a24078dbee8c65ccdd`
- `id8_Background_Stage/widget.pbw`: `4c1f08fc8a0b5c68c33f52432474097503a1872bd38daf6f969395e1374313e1`

No runtime screenshots were used. This is a source-derived connection map, not a pixel-complete page reconstruction.
