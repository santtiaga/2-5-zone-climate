# SeatSettings SeatGrafix AssetDB candidate: scene and mesh topology — 2026-12-02

## Scope

This pass follows the three AssetId FID candidates exposed by the SeatSettings parent PBA into the SeatComfort AssetDB area. The numerical FID-to-package join is not yet resolved, so the package described below is a semantic candidate, not a confirmed match to one of the three FIDs.

## Source package

AssetDB path:

`id8/assetDB/high/3D/Assets/SeatComfort/FrontSeats/ID8_SeatComfort_SeatBMW/`

Recovered files:

| File | Bytes | SHA-256 |
|---|---:|---|
| `widget.pbw` | 5,668 | `91dc8a1b239261253a5c004df991f24b3064c7fa3a92b17cb15e7dafd475a798` |
| `scene.pbx` | 11,830 | `6ea375c1d334e08db78b25a0a780c4444994834b0428fbbadc2829f8d722597a` |
| `meshes.res` | 3,192 | `dc332d015099829a040966e4ee7ae45e5f0508ce3164dfe00ed7c6d3d92a3b95` |
| `meshes.res.attributes` | 5,475 | `d5c8289d7852f3f042e8594004e11cd09f6e19420125ada8384b912ada499d98` |
| `bitmaps.res` | 4,226,764 | `d61dd3aaf0a6cc8f9c4c840af597e8c834470ebd16c48851cc2b31159365f014` |
| `bitmaps.res.ids` | 777 | `a1799003bd424ee9cfdf30f8b4d5c1a0f8ef2b76acbbb8c5d6101de5c23b4063` |

The parent PBA `car_seat/seathaxn.pba` binds both `DriverSeat` and `CoDriverSeat` to the same three observed AssetId FID candidates: `0x50000238`, `0x5000023A` and `0x50000239`. The current extracted asset package is a strong semantic candidate because its widget identifies itself as `SeatGrafix`, but no registry/index record yet proves which of those numeric IDs selects it.

## Widget contract

The asset's widget PBW identifies:

- `eWidgetType_Model`
- `WidgetNameHint=SeatGrafix`
- `eParam_ModelResourceId` pointing to `scene.ptx`
- `eParam_ModelRootId`
- Inputs including `PointMode`, `Adjustment`, `SizeX`, `Opacity`, `FocusedPoint`, `Mirrored`, `Blurred`, `Shadow`, `AnimationFlow` and `RuekoSideAddition`.
- State colour-registry tokens `COLREG_SEAT_AREA_ADJUSTMENT`, `COLREG_SEAT_AREA_FOCUSED` and `COLREG_SEAT_AREA_PRESSED`.

This is a stateful spatial asset with separate focus/pressed/adjustment inputs, not a static seat icon.

## Scene graph and semantic overlays

The decoded scene names identify these major branches under `Seat_MOVE|ASSET_SEAT_AREA|SeatGrafixPosition_MoveScale`:

- `SeatImage` / `SeatImageShape`: base seat artwork.
- `Shadow1` / `Shadow1Shape`: shadow plane.
- `Seat_RuekoMassage` / `Seat_RuekoMassageShape`: separate massage-related plane.
- `Highlights`: independent overlay groups for Backrest, BackrestTilt, BackrestWidth, Headrest, Lumbar, Seat and SeatCushion.

Those seven highlight names match the seven dedicated control widget families in the SeatSettings parent PBA: seat, cushion depth, backrest width, backrest tilt, headrest, backrest and lumbar. This is a strong semantic correspondence between the page controls and the SeatGrafix scene graph.

The scene references shader/material families including `WI_HwShader61SG` through `WI_HwShader67SG` and `WI_HwShader69SG`, plus `WITex_Seat_Rendering_SG` and shadow materials. The `effects.res.ids` records include `Mat_Seat_Overlay_Seat` and `Mat_Seat_Shadow`.

## Mesh topology

The RAMSES 27 mesh decoder recovered 7 attribute descriptors and 30 attribute declarations across 10 named mesh shapes:

1. Shadow1Shape
2. SeatImageShape
3. Seat_RuekoMassageShape
4. HL_Backrest_OverShape
5. HL_BackrestTilt_OverShape
6. HL_BackrestWidth_OverShape
7. HL_Headrest_OverShape
8. HL_Lumbar_OverShape
9. HL_Seat_OverShape
10. HL_SeatCushion_OverShape

Each mesh shape has a 4-vertex position array, a 4-vertex UV array and a six-index triangle array (two triangles). The visual model is therefore assembled from multiple textured quads/planes, not a single dense 3D seat mesh. This is an important implementation detail: the seat silhouette, shadow, massage region and individual control highlights can be layered and independently shown/hidden or recoloured.

## Texture decode limitation

The three candidate SeatComfort packages were successfully copied into the research artifact and their mesh arrays were decoded. The seat artwork package's `bitmaps.res` did not decode with the current generic bitmap extractor: it returned `Data index 0: incorrect record size`. The raw 4.2 MB bitmap payload and ID table are preserved in the artifact. The failure is specific to the bitmap record format and does not invalidate the decoded mesh topology or scene graph.

The Massage_LOW and Massage_HIGH packages contain distinct wobble, gradient and shadow textures; they are separate massage animation assets and are not treated as the base SeatGrafix artwork.

## Reproducibility

- Expanded extraction workflow commit: `bbb8ead51af40965954b310852f7807fd72750be`.
- Successful Actions run: [46766953363](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46766953363).
- Artifact ID: `15548998543`.
- Artifact SHA-256: `f972f73eb5e4b5a678366b9481a2e82a68e1170d6d7bef1242aa9c8ab7553c04`.

The first attempt failed because the generic bitmap decoder rejected the seat bitmap record size. The workflow was made resilient so that a bitmap decode warning preserves the raw files and does not prevent the remaining asset packages and manifest from being uploaded. The second run completed successfully.

## Conclusions and next steps

1. SeatSettings uses a layered SeatGrafix scene with a base seat image, shadow, massage plane and seven independent highlight overlays.
2. The seven highlight regions correspond semantically to the seven dedicated SeatSettings control widget types.
3. The asset uses simple quad geometry per visual layer, making independent overlay states likely central to the original interaction/rendering design.
4. The three parent AssetId FID candidates still need a numeric join to this and other AssetDB records; semantic naming alone is not enough to assign a FID.
5. The seat bitmap payload requires a format-aware decoder before the original seat artwork and masks can be inspected visually.
