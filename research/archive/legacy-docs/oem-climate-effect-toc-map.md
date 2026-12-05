# ID8 climate round — exact effect TOC identity map

**Status: all 14 semantic effect names are now mapped to their exact main-TOC entries.**

The mapping comes from the original MGU22 `effects.res` and `effects.res.ids`, not from shader appearance or alphabetical ordering.

## Join method

1. Read the 128-bit ID from each `.ids` line.
2. Reverse bytes 0–7 and bytes 8–15 independently. The result exactly matches one 16-byte hash in the main `.res` TOC.
3. Read the matched effect metadata record. Its embedded shader-resource hash links to the previously extracted effect payload manifest.
4. Use that hash to associate the semantic effect name with the extracted vertex/fragment GLSL pair.

The number labelled `toc_index` below is the zero-based main TOC position. `data_resource_index` is the separate position used by the extracted shader-payload collection. They are not interchangeable.

## Exact map

| Main TOC | Semantic effect | Extracted shader pair | Data-resource index |
|---:|---|---|---:|
| 0 | `fx_reflection_mid` | `effect_resource_02.vert/.frag` | 2 |
| 1 | `fx_progress_outline` | `effect_resource_12.vert/.frag` | 12 |
| 2 | `fx_reflection_frame` | `effect_resource_13.vert/.frag` | 13 |
| 3 | `fx_outline_round` | `effect_resource_04.vert/.frag` | 4 |
| 4 | `fx_outline_mid` | `effect_resource_00.vert/.frag` | 0 |
| 5 | `fx_glow` | `effect_resource_07.vert/.frag` | 7 |
| 6 | `fx_progress_outerglow` | `effect_resource_03.vert/.frag` | 3 |
| 7 | `fx_divisions_Lieber_einzel_elemente_bauen` | `effect_resource_08.vert/.frag` | 8 |
| 8 | `fx_progress_background` | `effect_resource_01.vert/.frag` | 1 |
| 9 | `fx_outline_left` | `effect_resource_09.vert/.frag` | 9 |
| 10 | `fx_progress_innerglow` | `effect_resource_11.vert/.frag` | 11 |
| 11 | `fx_background` | `effect_resource_05.vert/.frag` | 5 |
| 12 | `fx_progress` | `effect_resource_10.vert/.frag` | 10 |
| 13 | `fx_reflection` | `effect_resource_06.vert/.frag` | 6 |

## Corrections to the earlier candidate table

The old candidate table used the shader payload sequence as though it were the main TOC. That made several earlier pairings appear ambiguous and shifted the unique matches too. The direct hash join resolves the full set:

- `fx_background` is main TOC **11**, with shader payload index **5**.
- `fx_progress_background` is main TOC **8**, with shader payload index **1**.
- `fx_glow` is main TOC **5**, with shader payload index **7**.
- `fx_divisions_Lieber_einzel_elemente_bauen` is main TOC **7**, with shader payload index **8**.
- The five formerly ambiguous pairs are each resolved by the same direct hash join.

The semantic name → main TOC index → shader payload hash → GLSL pair chain is also recorded in `climate_round/resources/resource_toc_map.json` in the companion research archive.

## What this does and does not prove

This establishes exact resource identity and file association. It does not by itself prove the correctness of every scene uniform value, runtime logic-node operation, or the final on-screen rasterization. Those remain separate reconstruction tasks.
