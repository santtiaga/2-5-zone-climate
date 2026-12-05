# MGU22 SeatSettings Rueko, adjustment-point and massage-preview pipeline — 2026-12-02

## Scope and evidence

This pass follows the app-specific SeatSettings / massage path as an example of a complex internal application page. It does not use Start Menu or launcher assets as a visual reference.

Inspected:
- common PBWs: `LT_Table_SeatSettings_Rueko.pbw`, `LT_PreviewTable_SeatMassage.pbw`;
- SeatComfort adjustment package: `id8/widgetasset/deliveries/seatcomfort/frontseats/id8_seatcomfort_points/`;
- SeatBMW / Massage_HIGH / Massage_LOW AssetDB packages;
- parent PBAs: `car_seatruko/seatrukomassagehaxn.pba`, `car_seat/st_car_seat_driver_seat_massage.pba`, `car_seat/st_car_seat_codriver_seat_massage.pba`, plus `car_seat/seathaxn.pba`;
- source GLSL programs decoded from the corresponding `effects.res` resources.

The protobuf readers remain schema-agnostic for undocumented fields. The shader descriptions below are taken from the decoded source and paraphrased; no runtime screenshot was used.

## 1. Rueko seat adjustment is a layered visual + interaction model

`LT_Table_SeatSettings_Rueko` contains separate DriverSeat and CoDriverSeat asset children and a third independent `AdjustmentArrows` asset child. The latter resolves to this exact package path:

`deliveries/seatcomfort/frontseats/id8_seatcomfort_points`

The adjustment child is not simply another part of the seat image. Its inputs include:
- `PointMode=Adjustment` and `FocusedPoint=AdjustmentArrows`;
- four independent directional opacities: `AdjustmentArrowTop`, `AdjustmentArrowBottom`, `AdjustmentArrowFront`, `AdjustmentArrowBack`;
- `SEAT_POINTS_FOCUS1` and `SEAT_POINTS_FOCUS2` content bindings (`Content_CursorA1`, `Content_CursorA2`);
- `Mirrored`, `SizeX`, visibility and opacity inputs;
- visibility/interaction feedback derived from `InteractionFeedbackActive` and `ArrowFeedback`.

The same table has separate `TouchAreaHighlight` handling with semantic modes `SeatDepth` and `SeatLength`. Thus the rendered direction arrows, point/focus markers and touch-area feedback are independently controlled visual layers. The underlying seat artwork is not the hit target.

The normal seat page is a separate archetype: `car_seat/seathaxn.pba` has root `LT_State_SeatSettings`, a `LT_Table_SeatSettings` SeatArea, seven specialized seat-button widgets and a regular titlebar. The Rueko adjustment table is a specialized parallel component family; it should not be collapsed into the standard seat page implementation.

## 2. AllPoints asset: seven semantic zones, three point states and directional geometry

The referenced SeatComfort points widget identifies itself as `AllPoints` and uses an `eWidgetType_Generate / eWidgetType_Model` asset with `scene.ptx`.

Its public controls include:
- `PointMode`: Focused, Adjustment and Pressed branches;
- `FocusedPoint`: semantic point selection (authored default Backrest);
- independent `PointVisible*` flags for Backrest, BackrestTilt, BackrestWidth, Headrest, Lumbar, Seat and SeatCushion;
- independent `PointInactive*` flags for the same seven zones;
- four adjustment-arrow opacity inputs and `AdjustmentArrowFadeOutValue`;
- `Opacity`, `Mirrored`, `ArrowsVisibleSeatDepth` and `ArrowsVisibleSeatHeight`;
- separate arrow/focus content channels: active/inactive arrow content and yellow/red focus content.

The scene and mesh attribute manifest contain 41 unique mesh shapes and 137 attribute declarations (72 unique decoded arrays). Of the 41 meshes, 27 are simple four-vertex / two-triangle quads used by point markers, and 14 are direction/adjustment shapes with richer colored vertex geometry. The arrow geometry includes distinct front/back forms, width-adjustment wide/small shapes, headrest up/down arrows, lumbar up/down/front/back arrows, and seat/cushion four-way direction sets.

The bitmap sidecar identifies 19 textures. All 19 were decoded as single-level RGBA8 images. The 96×96 textures form the small point-state markers; the larger 220×400 to 600×260 textures contain the directional-arrow and adjustment-region artwork. A visual reference sheet of the decoded textures is linked below.

## 3. Point shaders: active/inactive/pressed and arrow states are different materials

The five named effects in `id8_seatcomfort_points/effects.res.ids` are:
- `Mat_Point_Focused_modes`;
- `Mat_Point_none`;
- `Mat_Point_Pressed`;
- `Mat_Points_Arrows_BackrestWidth`;
- `Mat_Points_Arrows_BackrestTilt`.

Their fragment programs expose distinct interaction contracts:

- `Mat_Point_Focused_modes` uses the red channel of one texture as a white contribution and the green/blue channels as two separate color masks (each raised to power 1.41 and multiplied by its own color uniform). It then mixes the resulting focus image with a second texture using `u_inactive`, and applies `u_Opacity`.
- `Mat_Point_none` simply mixes two sampled point images with `u_inactive`, then applies opacity.
- `Mat_Point_Pressed` samples one image and applies opacity, without the two-texture inactive mix.
- The backrest arrow materials mix two images using `blend` and apply opacity. The width variant also multiplies alpha by the red channel of a per-vertex color varying.

This explains why point visibility, inactive state, focus palette and pressed appearance are not one generic tint operation. They are separate shader/material branches. The exact mapping of every numbered bitmap to every sampler instance still depends on the individual scene material bindings; the decoded source makes the material logic explicit without assuming those unresolved pairings.

## 4. Massage preview page and parent PBA choices

`LT_PreviewTable_SeatMassage` is a composite preview widget with three separate asset children:

1. `Seat` — the base seat image, with size, mirror, opacity, focus and Rueko-side addition inputs.
2. `SeatOverlay` — a separately identified overlay asset with independent visibility, opacity and bottom-addition controls.
3. `Massage` — the massage visualization, with independent animation, animation value, double animation value, flow, row types/offsets, spine-points, reverse, Rueko and massage multiplier inputs.

The preview exposes an explicit `seatMassageProgramID8` interface. It carries Program, High, Rueko, animatedProgram, ROW1/ROW2 animation type and offset, SpinePoints, AnimationValue/AnimationValueDouble, Reverse, Rueko side/bottom additions and RandomAnimation. The seat image, seat overlay and animated massage effect therefore remain independently composable.

The parent PBAs provide an important resource-selection join:
- `car_seatruko/seatrukomassagehaxn.pba` uses a `LT_State_ListTable` root and a `ContentPreview` containing `LT_PreviewTable_SeatMassage`. Its authored preview defaults include `Driver=1`, `Rueko=1`, `Program=None`, `High=1`, `AnimationEnabled=1`, and the massage child resource FID candidate `0x50000281`.
- The driver and co-driver massage PBAs each use the same `LT_PreviewTable_SeatMassage` child. In both, the authored resource pair is `Massage=0x50000281` when `High=1`, and `Massage=0x50000282` when `High=0`. Both variants use the same seat resource candidate `0x50000238`.

This is a direct PBA-level correlation between the High boolean and two different massage AssetId candidates. The AssetDB also contains dedicated `ID8_SeatComfort_Massage_HIGH` and `ID8_SeatComfort_Massage_LOW` packages. The FID-to-package registry entry itself was not found in this extraction, so the exact global registry join is still open; do not hardcode the numeric FIDs as universally stable IDs without that registry.

## 5. Massage_HIGH versus Massage_LOW model topology

### Massage_HIGH

The `ID8_SeatComfort_Massage_HIGH` model has a 960-wide scene with ten semantic active flags: five positions in ROW1 and five in ROW2. The scene groups points under Spine, Top, Mid and Bottom regions. Each visible massage point is made of separate wobble and shadow shape layers; left/right and animation-program variants are represented by separate shape nodes. The mesh manifest has 40 named mesh shapes and 160 attribute declarations (33 unique decoded attribute arrays).

Its three bitmaps are:
- wobble RGBA8 texture, 192×192;
- shadow RGBA8 texture, 192×192;
- 128×128 one-byte gradient texture.

### Massage_LOW

The `ID8_SeatComfort_Massage_LOW` model has three active point flags and six named mesh shapes: three wobble surfaces plus three shadow surfaces. It exposes `Mirrored`, `Reverse`, `AnimationValue`, `AnimationValueDouble`, `ROW1_AnimType`, `ROW1_AnimOffset`, `MP_Stretch` and `AnimationFlow`. Its package-level `WidgetNameHint` is also `SeatMassageHigh`; this conflicts with the package directory name and should be treated as an upstream naming/copy artifact, not proof that the LOW package is HIGH.

Its textures are:
- wobble RGBA8 texture, 300×600;
- shadow RGBA8 texture, 300×600;
- 128×128 one-byte gradient texture.

The single-channel gradient payloads are 16,384 bytes each. The corresponding wobble fragment shaders sample the second texture's red channel, which is consistent with the gradient acting as a scalar mask. The source does not establish a GPU internal-format enum for this resource, so the report describes its byte layout and shader use rather than naming a specific hardware texture format.

## 6. Massage shader equations: a shared shadow program and two wobble variants

The HIGH and LOW shadow fragment shaders have identical SHA-256:
`13939d0a3ab37e03f9187340931dcff3c064ba3f9e876ccf276f1ddc5d664dc7`.

They sample the shadow texture's red/green channels and interpolate between them using a highlight factor (reversed when `reverseHighlight` is enabled). Output RGB is black and alpha is multiplied by `u_Opacity × 0.75`. This is a shared shadow-material contract across both massage model variants.

The wobble shaders differ:

- HIGH shader (`Mat_Seat_Massage_2dWobble`) samples RGBA wobble texture plus the gradient's red channel. It blends `wobbleCol` and `wobbleCol2` using the gradient, then mixes to `wobbleColHighlight` using the effective highlight factor. Alpha interpolates the wobble texture's red/green channels and is scaled by opacity and the per-vertex `v_opa`; output RGB is further scaled by `v_int`.
- LOW shader (`Mat_Seat_MassageLOW_2dWobble`) also uses the gradient to blend two base colors and a highlight color, but its fragment contract has no `v_opa` or `v_int` varying. Its alpha interpolation uses the effective (possibly reversed) highlight factor directly.

Consequently, a LOW massage preview is not simply a downscaled HIGH model. It has a different point count, atlas dimensions and a simpler fragment varying contract.

## 7. Seat overlay content is an independent clipped-opacity surface

The shared `seatcomfort_content` package contains a single rectangle mesh and one named effect, `shd_tablet_content`. The fragment program samples `tex0`, sets the sample transparent when UV coordinates lie outside [0,1] in either axis, and multiplies the sampled RGBA value by `u_opacity`. Its PBW exposes offsets, opacity and rectangle/source rectangle inputs.

This is a reusable content surface, separate from the SeatBMW base image, point overlays and massage preview. It is not a full-screen background or an application shell panel.

## 8. Animation and fade controls exposed by the preview

The preview's seat animation has a 0→1 progression with a 4,000 ms duration. Massage fade-in/fade-out uses a 300 ms transition. The PBW also has distinct triggers for random animation, regular animation start, massage-program changes and in-place tablet transitions. These transitions are separate from the list-row selection/focus state.

The 4,000 ms and 300 ms values are authored widget animation values, not a measured runtime timing guarantee for every vehicle/configuration.

## Reusable application reconstruction rules

1. Keep seat artwork, point markers, directional arrows, massage animation and seat overlay as independent layers with independent opacity/visibility/focus inputs.
2. Represent seven focus zones explicitly; do not draw a single generic circle and recolor it for every adjustment.
3. Keep touch-area highlight separate from the visible directional arrows.
4. Model High/Low massage as different AssetId alternatives and different geometry/shader packages.
5. Keep wobble and shadow materials separate. The shadow shader is shared; wobble shader behaviour differs between High and Low.
6. Treat the massage preview as a content-preview region within a common list-table page, not as a separate launcher-style card design.

## Reproducibility

Source package roots:
- `id8/widgetasset/deliveries/seatcomfort/frontseats/id8_seatcomfort_points/`
- `id8/widgetasset/seatcomfort_content/`
- `id8/assetDB/high/3D/Assets/SeatComfort/FrontSeats/ID8_SeatComfort_SeatBMW/`
- `id8/assetDB/high/3D/Assets/SeatComfort/FrontSeats/ID8_SeatComfort_Massage_HIGH/`
- `id8/assetDB/high/3D/Assets/SeatComfort/FrontSeats/ID8_SeatComfort_Massage_LOW/`

Notable source SHA-256:
- `LT_Table_SeatSettings_Rueko.pbw`: `e47a933d10c33e49951d93124ab2811aae277d6dbe35f00e88ea5fe1eafaa73c`
- `LT_PreviewTable_SeatMassage.pbw`: `402beb4774cefc98a9184afb8a235b5214320a2af7c09724c4dc65603a1e7ef7`
- `id8_seatcomfort_points/widget.pbw`: `67e4e3006fecf1c8b7b46440c7e881ff44519e7bdbcc6c9cee1aed833d82ccf9`
- `id8_seatcomfort_points/scene.pbx`: `a9d7020ce495c4996435787117f1169ea46cbf8dfa3fdb9d79e14a457734c8ba`
- Massage_HIGH `effects.res`: `8cfba1bcf2491df84716bb1fb956240cfb34e76a9706bc004c967ab385739b4d`
- Massage_LOW `effects.res`: `9f1eee96475bea7994925fed1cd22795299335b093a7a26edf9fc39b2a604730`
- `seatcomfort_content/effects.res`: `f63e2d8fdd9b6ebc00568598f92ad1177c818dfc2cf65d50784b9aea4b8994f9`
- `seatrukomassagehaxn.pba`: `baa426855d563f25571f7d752435152e1bd34d27511c3e2e5b4f15d587446247`
- Driver massage PBA: `423fce2a344946b2e3781851b394a7c5c779d40c5b577de8f9c678b39df485ec`

The shader source extraction has now been added to the temporary global-ID8 extraction workflow for the SeatComfort point, overlay and 3D packages, using the existing RAMSES mesh/effect decoder's `--effects-res` and `--effects-ids` inputs. The workflow run associated with this change is recorded separately in the research branch history.
