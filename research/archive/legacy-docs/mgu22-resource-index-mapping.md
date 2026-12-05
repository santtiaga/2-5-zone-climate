# BMW MGU22 ID8 climate widgets — resource-index recovery

**Firmware asset build:** RAMSES 27.0.140 / GitHash 30966  
**Widgets inspected:** `id8_climatecontrol` and `id8_climate_slider_round`

## The indexing error that had to be corrected

The sequence in the payload/data-resource index is not the same as the main resource TOC order. Some earlier research JSON called the payload sequence `toc_index`. The extracted bytes were valid, but numeric labels could refer to the wrong semantic asset.

Use these names distinctly:

- `toc_index`: zero-based entry in the main `.res` TOC.
- `data_index`: position in the bitmap payload index.
- `data_resource_index`: position in the separately extracted effect/shader payload collection.
- `name`: semantic name from the matching `.res.ids` sidecar.

## Exact semantic ID join

Each `.res.ids` record contains a 128-bit ID. Reverse the first eight bytes and the second eight bytes independently. The resulting 16-byte value matches the main TOC hash exactly.

This match is one-to-one for all entries in the four checked sidecars:

- round-slider `bitmaps.res.ids`: 14/14
- round-slider `effects.res.ids`: 14/14
- horizontal-bar `bitmaps.res.ids`: 7/7
- horizontal-bar `effects.res.ids`: 5/5

No alphabetical ordering or inferred shader role is used to establish these identities.

## Bitmap payload structure

For the examined bitmap packages:

- The preamble is followed by three little-endian uint64 values: resource type 57, payload-index offset, and main TOC entry count.
- A main TOC record is 24 bytes: a 16-byte hash plus a uint64 metadata offset.
- Each bitmap metadata record is 72 bytes. Its data hash joins to one payload-index record.
- Each payload has a 49-byte header. The remaining bytes are either a raw LZ4 block or uncompressed pixel bytes.
- The decoder checks dimensions, header fields, data hashes, compressed/uncompressed sizes, and the payload-index boundary before writing output.

The included `tools/decode_ramses_27_bitmaps.py` accepts a `.res` file and its matching `.ids` sidecar. It writes semantically named PNG/RAW files and a manifest where `toc_index` and `data_index` remain separate.

## Round slider: exact scene resource indices

The exact bitmap and effect maps are now documented in:

- `docs/oem-climate-round-scene-bindings.md`
- `docs/oem-climate-effect-toc-map.md`

The corrected name-to-main-TOC map resolves every 14-effect pair and every 14-bitmap entry. The effect metadata's embedded shader-resource hash additionally connects each semantic effect name to the corresponding extracted GLSL pair.

## Horizontal climate bar: texture identity and channel correction

The main TOC bitmap mapping is:

| Main TOC | Semantic bitmap | Dimensions | Pixel layout | Data index |
|---:|---|---:|---|---:|
| 0 | `tex_cool_touch3_bitmap` | 128 × 4 | RGBA | 1 |
| 1 | `tex_cool_touch4_bitmap` | 128 × 4 | RGBA | 0 |
| 2 | `tex_cold_gradient_pulse2_bitmap` | 128 × 4 | RGBA | 4 |
| 3 | `tex_cold_gradient_pulse_bitmap` | 128 × 4 | RGB | 5 |
| 4 | `tex_cold_gradient2_bitmap` | 254 × 105 | RGBA | 2 |
| 5 | `tex_cold_gradient_bitmap` | 254 × 105 | RGB | 6 |
| 6 | `WI_Texture2d7_bitmap` | 512 × 512 | RGB | 3 |

The base texture is the 512 × 512 `WI_Texture2d7_bitmap`. Its R channel is zero; G and B are independently populated horizontal masks. Their nonzero X extents are G: 0–306 and B: 205–511, with a smooth overlap region. This is compatible with the base fragment shader's G/B sampling.

The earlier apparent contradiction—shader samples G/B but the base PNG seemed R-only—came from the shifted numeric preview labels. It is withdrawn. The remaining sampler question is narrower: the scene material uses the label `tex02`, whereas the extracted effect declares `tex0`. The actual legacy appearance input-index mapping still needs to be decoded; neither label should be silently renamed.

The horizontal bar's exact five-effect semantic ID → main TOC map is included in `climate_bar/resources/resource_toc_map.json` in the companion research archive.

## Scene sampler bindings — resolved by protobuf wire parsing

The apparent `tex02` / `tex12` / `tex32` spellings were caused by treating the next protobuf tag byte as part of the preceding string.

In the raw PBX bytes, the sampler field is tag `0x4A` (field 9, length-delimited). For the base layer the bytes are:

```text
4a 04 74 65 78 30 32 24 ...
   └─ 4 ─┘ └─tex0┘  ↑
                    next protobuf tag: 0x32 (field 6, wire type 2)
```

Thus the stored sampler string is exactly `tex0`; `0x32` is the next field tag, not a trailing character. The same parsing across both supplied scenes yields:

- Horizontal bar PBX: 7 sampler bindings; values `tex0` (3), `tex1` (2), and `tex3` (2).
- Round slider PBX: 14 sampler bindings; all 14 values are exactly `tex0`.

These values agree with the sampler uniforms declared in the corresponding shader effects. The earlier `tex02` versus `tex0` discrepancy is therefore closed; no alias, rename or index-based reinterpretation is required.

## Remaining reverse-engineering tasks

1. Decode remaining PBW logic-node and condition operation enums for state/visibility transitions.
2. Validate tangent interpolation and shader outputs against an OEM runtime capture.
3. Extend the hash-join and PBX parsing to additional ID8 widgets only after checking their resource metadata layout.
