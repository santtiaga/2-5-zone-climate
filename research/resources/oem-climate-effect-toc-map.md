# ID8 climate round — exact effect and bitmap main-TOC identity map

**Status:** exact .ids → main-TOC joins recovered for all 14 effects and all 14 bitmaps in this source build.

**Source build:** RAMSES 27.0.140, GitHash 30966; asset id8_climate_slider_round.
**Source archive:** BMW_MGU22_ID8_Climate_Resource_Research_2026-12-01.zip.
**Archive SHA-256:** 5385a183c45c25887a983b48ae2b35593712e14cbae86336213d7014f77b768a.
**Extracted map:** climate_round/resources/resource_toc_map.json.
**Map SHA-256:** 9a081cebd36dc391bcea72081447620533a694f6f381dc1bad0544f7aaf462e9.

This document supersedes the earlier candidate-only mapping. It corrects a namespace error: the earlier table labelled the sequential shader payload index as the main resource TOC index. The shader extraction itself was valid; several numeric labels and name assignments were not.

## 1. Identifier namespaces — keep them separate

The decoded resource map contains several distinct indices and hashes:

- **toc_index** — zero-based position in the main .res table. This is the semantic resource index to use when referring to a named effect or bitmap.
- **data_index / data_resource_index** — position in the separate compressed bitmap payload or shader payload sequence. It is not the main TOC index.
- **toc_hash** — hash stored by the main TOC entry and repeated by its metadata record.
- **shader_resource_hash** — nested hash in effect metadata; joins the named effect to its extracted GLSL payload pair.
- **data_hash** — bitmap metadata identity; joins metadata to a payload-index record. Payload order must not be used as a semantic-name lookup.
- **Semantic name** — name from the matching .res.ids sidecar.

### Exact .ids → main TOC join

For each .ids line:

1. Decode the printed 128-bit ID into 16 bytes.
2. Reverse bytes 0–7 and bytes 8–15 independently (the two little-endian uint64 halves).
3. The resulting 16 bytes exactly match one main-TOC hash.

This produces one-to-one coverage of all 14 bitmap and all 14 effect entries. No alphabetical ordering or shader-appearance guess is used. The bitmap decoder additionally checks the metadata TOC hash, metadata/data-hash join, dimensions, payload boundaries and decoded byte counts.

## 2. Exact effect main-TOC map

| Main TOC | Semantic effect | Shader pair | data_resource_index | Main toc_hash |
|---:|---|---|---:|---|
| 0 | fx_reflection_mid | effect_resource_02.vert/.frag | 2 | 092a8cb2a87fe47dd321e972a6e28600 |
| 1 | fx_progress_outline | effect_resource_12.vert/.frag | 12 | 437c32b22c12b3a59e75906918a951c9 |
| 2 | fx_reflection_frame | effect_resource_13.vert/.frag | 13 | 4260bdac48c1b63d41a8e783df4ac1e2 |
| 3 | fx_outline_round | effect_resource_04.vert/.frag | 4 | 89288b07538e6ee3f41b6d1d0da5773b |
| 4 | fx_outline_mid | effect_resource_00.vert/.frag | 0 | ebdcbfdedf4a72ff30092ac1ad71c85f |
| 5 | fx_glow | effect_resource_07.vert/.frag | 7 | 14437b6b25924ac13b47a5690ef8f3e4 |
| 6 | fx_progress_outerglow | effect_resource_03.vert/.frag | 3 | 3b8f5f42aad55cb3177498aadecc8db7 |
| 7 | fx_divisions_Lieber_einzel_elemente_bauen | effect_resource_08.vert/.frag | 8 | e3d1dff1e7cdedd325dc859d99b3fc75 |
| 8 | fx_progress_background | effect_resource_01.vert/.frag | 1 | 131642bf48da7ed5cd17f5a7045c642d |
| 9 | fx_outline_left | effect_resource_09.vert/.frag | 9 | d2f6d30b5ed6c34567b7ca7f223304eb |
| 10 | fx_progress_innerglow | effect_resource_11.vert/.frag | 11 | 9858f3026d16a63dd26256fb99c8e92c |
| 11 | fx_background | effect_resource_05.vert/.frag | 5 | 59c0f33bb487890f8ec46e5c80957334 |
| 12 | fx_progress | effect_resource_10.vert/.frag | 10 | ebcc4d3ca6b76c19b2731b1e3c2b1d40 |
| 13 | fx_reflection | effect_resource_06.vert/.frag | 6 | b6bbf8d4366271cecc1fd3122dd8ad81 |

The previous candidate table's 0–13 sequence was actually the shader payload sequence. For example, fx_background is **main TOC 11**, with shader payload data_resource_index=5; the division shader is **main TOC 7**, with data_resource_index=8. The formerly ambiguous pairs are now resolved by the nested shader-resource hash:
- fx_reflection_frame = 2; fx_reflection_mid = 0.
- fx_progress_outerglow = 6; fx_progress_innerglow = 10.
- fx_progress_outline = 1; fx_progress = 12.
- fx_outline_round = 3; fx_outline_left = 9.

## 3. Exact bitmap main-TOC map

| Main TOC | Semantic bitmap | Dimensions | Decoded payload | data_index | Main toc_hash |
|---:|---|---:|---|---:|---|
| 0 | tex_reflection_mid_bitmap | 320 × 520 | RGB | 8 | a3fbbb26f0fd2e3659ba539436bb2738 |
| 1 | tex_background_bitmap | 208 × 176 | RGB | 9 | 12f7c9c5acfb8a5b8b8f44fdedb5101f |
| 2 | tex_outline_mid_bitmap | 16 × 256 | RGB | 4 | b49b1dd6a2484b5d554e50dde694ddc0 |
| 3 | tex_divisions_Lieber_einzel_elemente_bauen_bitmap | 4 × 64 | raw, 256 bytes | 3 | 1b1d419f4ec665df7461a2011682d20a |
| 4 | tex_reflection_frame_bitmap | 320 × 520 | RGB | 2 | 5f0f59967388c0861650cb291059ade4 |
| 5 | tex_progress_bitmap | 512 × 128 | RGB | 11 | ceae95509a46be67c89b9dca90c4aab1 |
| 6 | tex_glow_bitmap | 320 × 520 | RGB | 0 | dddc228ee4230effac329ecafd27175a |
| 7 | tex_progress_background_bitmap | 256 × 256 | RGB | 7 | 8ee6b644fdb0def9397568e560b29659 |
| 8 | tex_outline_round_bitmap | 512 × 128 | RGB | 1 | 07f3e65b80763a93254d877c932654a8 |
| 9 | tex_progress_innerglow_bitmap | 512 × 128 | RGB | 12 | 303a1dee8409b6f0eee2ca920e7a9655 |
| 10 | tex_outline_left_bitmap | 16 × 256 | RGB | 5 | 6755cfd41b9c2f37bc2555bcd5023f69 |
| 11 | tex_progress_outerglow_bitmap | 512 × 2 | raw, 1,024 bytes | 6 | 76ec4804fa0828ea962d896f349a457b |
| 12 | tex_progress_outline_bitmap | 512 × 128 | RGB | 10 | c4ee57ffd72ee9156ad751dbacebebb3 |
| 13 | tex_reflection_bitmap | 320 × 520 | RGB | 13 | 05fafaf92fd6c51ad8ef031d914280b3 |

The two raw entries are not PNG images in this export: the division bitmap is a 4×64 single-channel mask; the outer-glow bitmap is a 512×2 single-channel strip. Preserve their byte/channel semantics.

## 4. Complete scene object → effect TOC → bitmap TOC join

The named relationships below come from scene.pbx; numeric indices come from the exact .ids/main-TOC maps above.

| Scene object | Material | Effect | Effect TOC | Texture | Bitmap TOC |
|---|---|---|---:|---|---:|
| backgroundShape | mat_background | fx_background | 11 | tex_background_bitmap | 1 |
| reflectionShape | mat_reflectionSG | fx_reflection | 13 | tex_reflection_bitmap | 13 |
| reflection_frameShape | mat_reflection_frame | fx_reflection_frame | 2 | tex_reflection_frame_bitmap | 4 |
| reflection_midShape | mat_reflection_mid3SG | fx_reflection_mid | 0 | tex_reflection_mid_bitmap | 0 |
| progress_backgroundShape | mat_progress_backgroundSG | fx_progress_background | 8 | tex_progress_background_bitmap | 7 |
| outline_roundShape | mat_outline_roundSG | fx_outline_round | 3 | tex_outline_round_bitmap | 8 |
| glow_reflectionglowShape | mat_glowSG | fx_glow | 5 | tex_glow_bitmap | 6 |
| progress_outerglowShape | mat_progress_outerglowSG | fx_progress_outerglow | 6 | tex_progress_outerglow_bitmap | 11 |
| progress_innerglowShape | mat_progress_innerglowSG | fx_progress_innerglow | 10 | tex_progress_innerglow_bitmap | 9 |
| progressShape | WI_HwShader1SG | fx_progress | 12 | tex_progress_bitmap | 5 |
| progress_outlineShape | fx_progress_outlineSG | fx_progress_outline | 1 | tex_progress_outline_bitmap | 12 |
| divisions_Lieber_einzel_elemente_bauenShape | mat_divisions_Lieber_einzel_elemente_bauen | fx_divisions_Lieber_einzel_elemente_bauen | 7 | tex_divisions_Lieber_einzel_elemente_bauen_bitmap | 3 |
| outline_midShape | mat_outline_mid | fx_outline_mid | 4 | tex_outline_mid_bitmap | 2 |
| outline_leftShape | mat_outline_left | fx_outline_left | 9 | tex_outline_left_bitmap | 10 |
| outline_rightShape | mat_outline_left | fx_outline_left | 9 | tex_outline_left_bitmap | 10 |

## 5. Evidence boundaries

**Joined / confirmed for this source build:**
- All 14 bitmap sidecar IDs map one-to-one to the main bitmap TOC.
- All 14 effect sidecar IDs map one-to-one to the main effect TOC.
- Each effect's nested shader-resource hash joins to the extracted GLSL pair and its payload index.
- Each bitmap's metadata data-hash joins to the payload index; dimensions and decoded byte counts are checked.
- All 14 scene effect names and 14 scene texture names now join to their exact main TOC entries.

**Still unresolved:**
- The actual round mesh attribute-ID → packed mesh payload identity join and the exact mapping of the exported geometry arrays to each semantic mesh attribute.
- Per-object runtime transforms, draw order, blend/depth state and live uniform values as used by the target HMI runtime.
- Pixel parity against a captured OEM screen. Exact resource identity alone is not a render validation.

Do not turn this resource map into a claim that the full round scene is already pixel-perfect or that the geometry arrays have been completely assigned.

## 6. Reproducibility

The source archive contains RESOURCE_INDEX_FINDINGS.md, climate_round/resources/resource_toc_map.json, the original bitmaps.res / bitmaps.res.ids / effects.res / effects.res.ids, PBW/PBX and extracted shader/bitmap payloads. The exact bitmap identity method is implemented in tools/decode_ramses_27_bitmaps.py. The archive SHA-256 above pins the evidence package used for this correction.
