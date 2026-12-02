# ID8 lighting icon resource joins and delivery coverage — pass 08 (2026-12-02)

## Source coverage

The current `mgu22-global-id8.zip` contains the three relevant icon assetDB records and their `wbitmaps.res.ids` manifests, but does not contain the referenced ColorCard/AmbientColorPreview delivery directories. Therefore this pass records exact icon resource joins and marks preview/color-card delivery extraction as pending. Absence from this archive is not evidence that the assets are absent from the complete MGU filesystem.

## Confirmed icon resource IDs

All paths are under `id8/assetDB/icons/class_default/`.

| Semantic resource | AssetDB folder | Resource ID | Original bitmap |
|---|---|---|---|
| Ambient light | `icon_AmbientLight` | `0xba82283c01950481c02c244aa5d3217f` | `icon_AmbientLight_V01.png` |
| Interior lighting | `icon_InteriorLighting` | `0xaf4246431faa9417502f3a6730f0b520` | `icon_InteriorLighting_V01.png` |
| FlexLight | `icon_FlexLight` | `0xb9d541d162a455b5affe4738af3f9e72` | `icon_FlexLight_V01.png` |
| FlexLight small | `icon_FlexLight_Small` | `0xc8d4980ebddc320b8febbfebced348ca` | `icon_FlexLight_Small_V01.png` |
| FlexLight medium | `icon_FlexLight_Medium` | `0xa7ed0990414cd98a1045bd55ca7ac96e` | `icon_FlexLight_Medium_V01.png` |

These are exact IDs from the respective `wbitmaps.res.ids` files, not inferred filename matches. Each folder also contains its `wbitmaps.res` and `widget.pbw` in the archive.

## Delivery coverage gaps

The PBW definitions reference:
- `deliveries/ColorCard/id8_ColorCard`
- `deliveries/ambientColorPreview/id8_AmbientColorPreview`

No matching delivery directory is present in this particular 6,406-entry nested ZIP. Do not fabricate previews from the icon images or claim the material resources are unavailable globally. Need the broader HMI/widget delivery tree or another extracted package to resolve these assets.

## Next steps

1. Obtain the broader `/data/hmi/bmw/widget` delivery tree (or focused extraction of `deliveries/ColorCard` and `deliveries/ambientColorPreview`).
2. Join each icon folder's `widget.pbw` to `wbitmaps.res.ids` and the RES bitmap payload; capture dimensions and alpha/channel details.
3. Find palette/color registry definitions for the numbered ambient-light sets, RUEKO, M Sport, M Track and MyMode.
4. Continue asset-ID mapping for tile artwork, ambient previews and spotlight vehicle graphics.
