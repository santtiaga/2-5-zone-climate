# OEM ID8 panel mesh payloads — exact attribute joins and local transforms

**Status:** all 21 source meshes across PanelBasic, SelectionBar and Functionbar have decoded position, UV, optional color and index payloads. All 21 index buffers validate against their vertex counts.

**Source firmware:** RAMSES 27.0.140, GitHash 30966.
**Original source archive:** Archive_id8_panel_.zip; SHA-256 d96bc9a026b09b7eb78b3912c1894b1053027b17dbc1925595daf764327b6cf8.
**Extracted panel payload package:** mgu22-oem-panel-payloads-extracted.zip; SHA-256 7f29d89d18f53e47ec71d89c5f808f4fd2783108a646896009865b1dd6c38090.

## 1. Result summary

| Delivery | Meshes | Attribute rows | Unique attribute IDs | Main mesh TOC entries | Decoded arrays |
|---|---:|---:|---:|---:|---:|
| id8_panel_basic | 7 | 29 | 25 | 32 | 25 |
| id8_panel_selectionbar | 7 | 28 | 15 | 22 | 15 |
| id8_panel_functionbar | 7 | 32 | 24 | 31 | 24 |
| **Total** | **21** | **89** | **64** | **85** | **64** |

Every attribute row resolves to a main mesh TOC hash and then to a data-hash entry in the payload index. All 64 unique attribute payloads decode with a byte count consistent with their declared type/count. The TOC/data-index counts also include resource records not referenced by the .attributes manifest; they are not counted as decoded attribute arrays here. For every mesh, the maximum decoded UInt16 index is less than the vertex count.

The mesh coordinates are overwhelmingly planar: the local Y component is zero or only floating-point noise around zero. These are 2.5D surfaces, not volumetric models.

## 2. Exact ID → TOC → payload join

The same 128-bit identifier transformation used for RAMSES .ids sidecars applies to the mesh .attributes IDs:

1. Parse the 16-byte attribute ID.
2. Reverse bytes 0–7 and bytes 8–15 independently.
3. Match the result to one 16-byte hash in the main meshes.res TOC.
4. Read that TOC entry's metadata offset and resource record.
5. Join the metadata data_hash to the 36-byte payload-index entry.
6. Decode the payload after its per-record metadata header.

This yields a one-to-one mapping for all 64 unique attribute IDs in the three panel deliveries. It is not inferred from array ordering, mesh filename hashes or vertex counts.

### Payload header correction

Do not hardcode a 32-byte payload header for every mesh resource.

- Ordinary Vector2fArray / Vector3fArray / Vector4fArray resources have a 32-byte metadata prefix in this build.
- UInt16Array resources have a 53-byte prefix. The additional 21 bytes are the serialized GFXIDENTIFIER_INVALID field.
- The robust prefix calculation is: total_size − (compressed_size if non-zero, otherwise raw_size).

If compressed_size is non-zero, the remaining payload is a raw LZ4 block and is decompressed to raw_size. If compressed_size is zero, the payload is copied directly. This header-length correction removes the spurious 0xFFFF values seen when the UInt16 payload was read 21 bytes too early.

### Byte-count checks

- Vector2fArray: count × 2 × 4 bytes.
- Vector3fArray: count × 3 × 4 bytes.
- Vector4fArray: count × 4 × 4 bytes.
- UInt16Array: triangle_count × 3 × 2 bytes.

The attribute count for UInt16Array is the triangle count in these mesh records, not the number of individual indices.

## 3. Per-mesh exact resource mapping

The resource identifiers below are shown as main TOC index / data-index pair. These are different namespaces: the first value is the authoritative main TOC index; the second is the payload sequence index.

### PanelBasic

| Mesh | Vertices / triangles | Position | UV channels | Color channels | Index | Max index |
|---|---:|---:|---|---|---:|---:|
| shadowselectionnaviShape | 8 / 4 | 17 / 17 | UV0 14/4; UV1 6/9 | — | 26 / 23 | 7 |
| shadowSidesShape | 8 / 4 | 12 / 8 | UV0 20/12; UV1 10/5 | Color 9/7 | 26 / 23 | 7 |
| shadowEarsShape | 8 / 4 | 7 / 1 | UV0 8/11 | Color 18/16 | 26 / 23 | 7 |
| panelShape | 4 / 2 | 21 / 15 | UV0 19/6 | Color 15/2 | 22 / 22 | 3 |
| trianglebotShape | 7 / 3 | 24 / 14 | UV0 16/10 | Color 11/3 | 29 / 21 | 6 |
| triangletopShape | 7 / 3 | 24 / 14 | UV0 30/0 | Color 31/18 | 29 / 21 | 6 |
| edgeRightLeftShape | 16 / 8 | 5 / 19 | UV0 25/20 | Color 0/13 | 23 / 24 | 15 |

### SelectionBar

| Mesh | Vertices / triangles | Position | UV channels | Color channels | Index | Max index |
|---|---:|---:|---|---|---:|---:|
| shadowShape | 4 / 2 | 10 / 3 | UV0 13/0 | Color 5/8 | 14 / 14 | 3 |
| selectionbarShape | 4 / 2 | 16 / 5 | UV0 13/0 | Color 11/7 | 14 / 14 | 3 |
| selectionbarMenubarShape | 4 / 2 | 16 / 5 | UV0 7/1 | Color 11/7 | 14 / 14 | 3 |
| triangleShape | 7 / 3 | 20 / 12 | UV0 15/6 | Color 3/9 | 17 / 13 | 6 |
| triangleMenubarShape | 7 / 3 | 20 / 12 | UV0 15/6 | Color 3/9 | 17 / 13 | 6 |
| edge_rightShape | 4 / 2 | 9 / 11 | UV0 13/0 | Color 8/10 | 14 / 14 | 3 |
| shadow_edgeShape | 4 / 2 | 0 / 4 | UV0 12/2 | Color 8/10 | 14 / 14 | 3 |

### Functionbar

| Mesh | Vertices / triangles | Position | UV channels | Color channels | Index | Max index |
|---|---:|---:|---|---|---:|---:|
| panelsShape | 8 / 4 | 11 / 2 | UV0 13/11; UV1 13/11; UV2 10/3; UV3 23/1 | Color0 8/18; Color1 5/16 | 6 / 22 | 7 |
| shadowearleftShape | 4 / 2 | 25 / 19 | UV0 4/15 | — | 12 / 21 | 3 |
| shadowsecondlevelShape | 4 / 2 | 21 / 8 | UV0 15/4 | Color 19/6 | 12 / 21 | 3 |
| shadowLeftShape | 4 / 2 | 21 / 8 | UV0 15/4 | Color 19/6 | 12 / 21 | 3 |
| triangletopShape | 7 / 3 | 3 / 14 | UV0 9/7 | Color 26/17 | 27 / 20 | 6 |
| trianglebotShape | 7 / 3 | 3 / 14 | UV0 29/13 | Color 16/9 | 27 / 20 | 6 |
| edgesShape | 16 / 8 | 22 / 0 | UV0 17/12; UV1 30/5 | Color 0/10 | 2 / 23 | 15 |

### Functionbar UV alias correction

panelsShape has four named UV attributes, but UV0 (a_TextureCoordinate) and UV1 (a_TextureCoordinate1) carry the **same 128-bit attribute ID** and resolve to the same main TOC 13 / data index 11 payload. They are aliases of one source array, not two independent UV buffers. UV2 and UV3 are distinct payloads. The mesh therefore has four named UV slots but only three unique UV arrays.

This corrects the earlier renderer note that described all four as independent UV sets. The shader's use of the named UV slots remains a separate question from whether their backing data is aliased.

## 4. Local-space bounds

Bounds are decoded directly from the float32 position arrays. Values are source mesh units, not CSS pixels or final display coordinates. Y is effectively zero for all meshes.

| Delivery / mesh | X min…max | Z min…max |
|---|---:|---:|
| PanelBasic / shadowselectionnaviShape | -80…80 | -0.000776…0 |
| PanelBasic / shadowSidesShape | -1…0.999978 | -0.000776…0.00000036 |
| PanelBasic / shadowEarsShape | -311…310.9997 | 0…542.0001 |
| PanelBasic / panelShape | 0…0.155991 | 0…0.151566 |
| PanelBasic / trianglebotShape | -0.000000075…2 | 0…2 |
| PanelBasic / triangletopShape | -0.000000075…2 | 0…2 |
| PanelBasic / edgeRightLeftShape | 0…4.999999 | 0…1 |
| SelectionBar / shadowShape | -0.000519…0.999481 | 0.000122…1.000122 |
| SelectionBar / selectionbarShape | 0…1 | 0…1 |
| SelectionBar / selectionbarMenubarShape | 0…1 | 0…1 |
| SelectionBar / triangleShape | -1…1 | -1…1 |
| SelectionBar / triangleMenubarShape | -1…1 | -1…1 |
| SelectionBar / edge_rightShape | 0.00000048…3.0000005 | 0…1 |
| SelectionBar / shadow_edgeShape | 0…50 | 0…1 |
| Functionbar / panelsShape | 0…2 | 0…1 |
| Functionbar / shadowearleftShape | -311…0.000015 | 0…542 |
| Functionbar / shadowsecondlevelShape | 0…1 | 0…1 |
| Functionbar / shadowLeftShape | 0…1 | 0…1 |
| Functionbar / triangletopShape | -0.000000075…2 | 0…2 |
| Functionbar / trianglebotShape | -0.000000075…2 | 0…2 |
| Functionbar / edgesShape | 0.000267…7.000267 | 0…1 |

## 5. Scene graph local transforms

The scene.pbx node messages contain three repeated float32 vectors:
- field 4: scale (all listed nodes use 1,1,1);
- field 5: Euler rotation;
- field 6: translation.

The vectors below are local to their parent node. Shape leaf nodes themselves use identity transforms; placement is carried by their parent scene nodes.

### PanelBasic

| Scene node / mesh | Rotation | Translation |
|---|---:|---:|
| shadowselectionnavi / shadowselectionnaviShape | 0,0,0 | 0,0,0 |
| shadowSides / shadowSidesShape | 0,0,0 | 0,0,0 |
| shadowEars / shadowEarsShape | 0,0,0 | 0,0,0 |
| panel / panelShape | 0,0,0 | 0,0,0 |
| trianglebot / trianglebotShape | 0,0,0 | 3,0,0 |
| triangletop / triangletopShape | 180,0,-180 | 587,0,700 |
| edgeRightLeft / edgeRightLeftShape | 0,0,0 | 0,0,0 |

### SelectionBar

| Scene node / mesh | Rotation | Translation |
|---|---:|---:|
| shadow_t / shadowShape | 0,0,0 | 286,0,0 |
| selectionbar / selectionbarShape | 0,0,0 | 0,0,0 |
| selectionbarMenubar / selectionbarMenubarShape | 0,0,0 | 0,0,0 |
| triangle_t / triangle / triangleShape | 0,180,0 | child -282,0,-959 |
| triangle_t / triangleMenubar / triangleMenubarShape | 0,180,0 | child -282,0,-959 |
| edge_right_t / edge_right_t2 / edge_rightShape | 0,0,0 | 286,0,0 then -3,0,0 |
| shadow_edge / shadow_edgeShape | 0,0,0 | 286,0,0 |

### Functionbar

| Scene node / mesh | Rotation | Translation |
|---|---:|---:|
| panels / panelsShape | 0,0,0 | 0,0,0 |
| translation / shadowearleft / shadowearleftShape | 0,0,0 | parent 204.2553253,0,0; child -204.2553253,0,0 |
| translation / shadowsecondlevel / shadowsecondlevelShape | 0,0,0 | parent 204.2553253,0,0; child -204.2553253,0,0 |
| translation / shadowLeft / shadowLeftShape | 0,0,0 | parent 204.2553253,0,0; child 0,0,0 |
| translation / triangletop / triangletopShape | 0,180,0 | parent 204.2553253,0,0; child 600,0,600 |
| translation / trianglebot / trianglebotShape | 0,0,0 | parent 204.2553253,0,0; child 3,0,0 |
| edges / edgesShape | 0,0,0 | 0,0,0 |

The RAMSES Composer documentation establishes the transform convention applicable to this source generation: right-handed coordinates, Y-up, -Z camera look direction, Euler X-Y-Z rotations, and scale → rotation → translation composition (the scale/rotation order change shipped in RAMSES 27.0.111; this archive is RAMSES 27.0.140). With unit scales in these panel nodes, the parent→child world transforms can therefore be composed without a non-uniform-scale ambiguity. The derived scene-space world transforms are listed below. They remain scene units, not screen pixels.

References: [Ramses Composer conventions](https://ramses-composer.readthedocs.io/en/latest/basics/conventions/README.html) (coordinate system, Euler XYZ and depth-first mesh render order); [Ramses Composer changelog](https://github.com/bmwcarit/ramses-composer/blob/main/CHANGELOG.md) (RAMSES 27.0.111 scale/rotation order change); [Ramses Core API](https://ramses-sdk.readthedocs.io/en/latest/classes/core.html) (default Euler_XYZ rotation type).

## 6. What this closes — and what remains

**Closed for this source build:**
- Attribute IDs for all 89 attribute records map to exact main mesh TOC entries.
- All 64 unique attribute IDs map to a payload-index record by data hash.
- Position, UV and optional color arrays decode to the byte counts declared by their Vector2f/3f/4f types.
- All UInt16 index arrays decode after using the 53-byte metadata prefix and validate against the associated vertex counts.
- All 21 mesh objects now have source position/UV/color/index arrays and local bounds.
- The scene.pbx local transform vectors are decoded for the hierarchy nodes that place the 21 meshes.

**Still open:**
- Convert the derived scene-space world transforms into the target display coordinate system, including verified camera/projection and viewport scaling.
- Join every material sampler alias to the exact bitmap main TOC and decode/inspect the bitmap pixels for these panel deliveries.
- Recover blend/depth/cull state, render-pass boundaries and runtime uniform/color-registry overrides. The depth-first mesh sequence is now documented separately.
- Render all 21 real meshes with their source attributes and effects; compare against an OEM capture. Decoded geometry alone is not pixel-parity proof.

No CSS replacement geometry or guessed runtime constants are used in this mapping.


### Derived world transforms (scene units)

For this table, the hierarchy is composed as parentWorld × childLocal. All listed mesh leaf nodes have identity local transforms. The 180-degree Y rotations are shown as their equivalent diagonal rotation matrix diag(-1, 1, -1); PanelBasic's (180, 0, -180) rotation resolves to the same matrix under Euler XYZ.

| Delivery / mesh | Derived world translation | Derived world rotation |
|---|---:|---|
| PanelBasic / shadowselectionnaviShape | 0, 0, 0 | I |
| PanelBasic / shadowSidesShape | 0, 0, 0 | I |
| PanelBasic / shadowEarsShape | 0, 0, 0 | I |
| PanelBasic / panelShape | 0, 0, 0 | I |
| PanelBasic / trianglebotShape | 3, 0, 0 | I |
| PanelBasic / triangletopShape | 587, 0, 700 | diag(-1, 1, -1) |
| PanelBasic / edgeRightLeftShape | 0, 0, 0 | I |
| SelectionBar / shadowShape | 286, 0, 0 | I |
| SelectionBar / selectionbarShape | 0, 0, 0 | I |
| SelectionBar / selectionbarMenubarShape | 0, 0, 0 | I |
| SelectionBar / triangleShape | 282, 0, 959 | diag(-1, 1, -1) |
| SelectionBar / triangleMenubarShape | 282, 0, 959 | diag(-1, 1, -1) |
| SelectionBar / edge_rightShape | 283, 0, 0 | I |
| SelectionBar / shadow_edgeShape | 286, 0, 0 | I |
| Functionbar / panelsShape | 0, 0, 0 | I |
| Functionbar / shadowearleftShape | 0, 0, 0 | I |
| Functionbar / shadowsecondlevelShape | 0, 0, 0 | I |
| Functionbar / shadowLeftShape | 204.2553253, 0, 0 | I |
| Functionbar / triangletopShape | 804.2553253, 0, 600 | diag(-1, 1, -1) |
| Functionbar / trianglebotShape | 207.2553253, 0, 0 | I |
| Functionbar / edgesShape | 0, 0, 0 | I |

**Important distinction:** this closes scenegraph local→world composition for the 21 mesh nodes using the documented RAMSES convention. It does not yet convert scene units into the 1920×720 display coordinate system, prove per-mesh camera/projection state, or establish alpha blend/depth/cull state. The Composer documentation says mesh rendering order follows scene-graph depth-first order (parents before children, siblings in serialized tree order); the exact per-delivery depth-first mesh order is transcribed in [OEM panel scene defaults and depth-first mesh order](../materials/oem-id8-panel-scene-default-uniforms-and-draw-order.md).
