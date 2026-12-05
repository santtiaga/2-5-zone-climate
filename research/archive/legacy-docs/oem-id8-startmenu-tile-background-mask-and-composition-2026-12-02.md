# ID8 Start Menu tile background mask and BasicTile composition — 2026-12-02

## Source coverage

This pass uses the same successful global extraction artifact:
- Workflow run [46763038707](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46763038707)
- Artifact ID `15548697690`
- Global widgetasset package `id8/widgetasset/tiles_background/`
- Shared widget PBWs: `ivi/common/id8/widget/BasicTile.pbw`, `ImportTileBackground.pbw`, `ImportTileBackgroundAsset.pbw`

The package is present in the global extraction ZIP and can be decoded without a further LFS fetch.

## Original tile mask

`tiles_background/wbitmaps.res` is a RAMSES 27.0.140 bitmap resource archive (resource type 57), with one semantic entry in `wbitmaps.res.ids`:

- resource name: `tiles_mask.png`
- decoded dimensions: 531×717
- raw decoded size: 1,142,181 bytes
- format: RGB (3 bytes/pixel)
- LZ4-compressed payload: 284,572 bytes
- mip count: 1

The bitmap was decoded with the same RAMSES TOC/ID join logic used by the control bitmap decoder. Visual inspection shows a smooth, near-neutral grayscale vertical ramp: bright at the top and dark at the bottom, with no meaningful horizontal variation. Row-average luminance samples fall from approximately 247 near the top to approximately 15 near the bottom. This is a mask/ramp resource, not a finished tile background image.

Important: the association with tile masking is supported by its package name and the PBW contracts below; the exact pixel equation and whether the mask is applied to alpha, colour, blur or another channel still depend on the material/runtime consumer.

## Widget contracts and composition

### tiles_background/widget.pbw

The widget identifies itself as a generated image/asset wrapper and exposes:
- ImageId / ResourceId;
- visibility and fullscreen-image flags;
- opacity;
- TextureScaleU / TextureScaleV;
- TextureRectangle;
- ImageId1 with the concrete resource name `tiles_mask.png`;
- Appearance;
- MaskType;
- WidgetTouchMode;
- ContainerActive.

This confirms the tile-background package is an image/mask resource provider with texture-coordinate/rectangle controls rather than a standalone pre-rendered tile.

### ImportTileBackgroundAsset.pbw

This shared import is the app-facing adapter for the tile background asset. Its contracts include:
- ResourceId and Appearance;
- `ImageMaskedAppearance`;
- `IsMasked`;
- `MaskType`, with explicit `Mask_POI` and `Mask_None` alternatives;
- fullscreen image and aspect-ratio handling;
- ImageWidth/ImageHeight and TexSize;
- destinationWidth/destinationHeight;
- `Tiles_FullscreenBG_SquareSize` and `Tiles_FullscreenBG_UprightWidth`;
- `calculateTextureScaleTileBackground`, which derives TexScaleU/V from image and destination geometry.

This is strong evidence that tile imagery is dynamically fitted/cropped to a tile destination and may use a distinct POI mask appearance. It should not be approximated as a single fixed-size background bitmap.

### ImportTileBackground.pbw

This import forwards the tile background as a Graphic with:
- AssetId `tiles_background`;
- GraphicVisible / fullscreen graphic state;
- AnimatedOpacity and opacity;
- ContainerActive;
- IsMasked and WidgetTouchMode;
- ProvideFullscreenGraphic and BackgroundGraphicValid;
- a dedicated Graphic entrypoint.

Its layout references global cursor offset and tile graphic margins:
- `Tiles_Graphic_HoriMargin_BorderToGraphic`;
- `Tiles_Graphic_HoriMargin_GraphicToBorder`;
- `Tiles_Graphic_VertMargin_TopToGraphic`;
- `Tiles_Graphic_VertMargin_GraphicToBottom`.

### BasicTile.pbw

The BasicTile descriptor exposes a multi-entry composition rather than one flat tile:
- Header: primary/secondary text, front/back/below icons, HeaderType, visibility and max lines;
- LoadingAsset: menu-waiting asset, waiting/opacity/container-active and loading state;
- CursorOffset and CursorSizeIncrease;
- TotalElementCount and external row index;
- WidgetHeight, DropDownSize, IsTileLarge, IsTileNavigation;
- Tiles_Width, Tiles_Large_Width, Tiles_Height and Tiles_Spacing;
- HeaderMaxLines, CornerSizeZ, Tiles_CornerSizeZ;
- panel/overlay visibility, navigation mode, opacity, animated opacity and container active;
- independent GraphicRenderPass and background/content-preview/shadow/panel-overlay paths;
- dedicated imports for TileBackground, TilePanel, Dropdown and horizontal content scroll animation.

Tile panel assets include `deliveries/panel/id8_panel_tiles` and `deliveries/panel/id8_panel_widget_overlay_element`. Shadow uses the shared ShadowGraphic contract with Reflection and left/right wing offsets. The scene exposes separate entrypoints for tile background, panel overlay, shadow and content area.

## Design-system implications

1. **Tile imagery is content-adaptive.** Image size, destination dimensions, aspect ratio and texture scale are calculated, so tile rendering must handle different source image proportions.
2. **Masking is an explicit state/property.** The import supports masked and unmasked appearance and a POI-specific mask mode. The grayscale ramp is an input asset, not the finished effect.
3. **Tile composition is layered.** Header, image/background, content preview, panel overlay, loading state, cursor/focus and shadow have separate controls/entrypoints.
4. **Tile geometry is token-driven.** Width, large width, height, spacing, corner size, graphic margins and shadow offsets are separate global tokens; their numeric values need to be resolved from constant registries or runtime resources.
5. **The tile background asset should be represented as a reusable renderer contract**, with source image, mask mode, destination dimensions, texture scale/rectangle, opacity and fullscreen/aspect-ratio behavior.

## Limits and next steps

- The mask is decoded and visually inspected, but the final material equation has not yet been recovered.
- The package contains no final composite tile screenshot; do not claim pixel-accurate appearance.
- Resolve numeric tile geometry tokens, trace `Mask_POI` into scene/material/shader consumers, and inspect blur-superstack assets.
- Extend the asset extraction workflow to panel tile assets and Start Menu-specific scene resources, then map their effects/textures to BasicTile entrypoints.
- Continue global ID8 work beyond climate: Start Menu, Tiles, Navigation shell, Typography, Controls and animation remain the main tracks.

## Reproducibility

The decoded bitmap was extracted from `tiles_background/wbitmaps.res` in artifact `15548697690`. The PBW contracts come from the same package and shared-widget library. No source application files or `main` branch files were modified.
