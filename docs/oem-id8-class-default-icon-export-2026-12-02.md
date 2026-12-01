# ID8 class_default icon resources — decoded and exported — 2026-12-02

## Result

Using the verified artifact from workflow 46754517056 (artifact 15542784409), I parsed every class_default icon wbitmaps.res file, decompressed its RAMSES LZ4 payload and exported the texture to PNG.

- Icon package directories: 1,192.
- Texture resource entries: 1,194.
- PNGs exported: 1,194.
- Resource-ID sidecar mappings resolved: 1,194 / 1,194 (zero unmapped).
- Unique high-level resource IDs: 1,187; seven IDs are deliberately/repeatedly reused by two named icon packages each.
- Dimensions: 1,190 textures at 84x84, three at 34x34, one at 316x46.
- Internal RAMSES texture formats: 999 format-3 RG8, 195 format-9 RGBA8.

The exported archive is approximately 2 MiB. A 100-icon contact sheet was generated for visual validation; it shows the extracted assets as real BMW icon artwork rather than placeholder boxes.

## Important resource-ID join correction

The .ids sidecar does not contain the low-level content hash from the low-level TOC. It contains the high-level Ramses resource ID. The .res file has two TOCs:
- High-level TOC: 64-bit entry count followed by 24-byte entries (resourceId.high, resourceId.low, serialized-object offset).
- Low-level TOC: 32-bit entry count followed by 36-byte entries (resource type, 128-bit content hash, decompressed size, compressed size, offset and serialized size).

The high-level serialized Texture2D object stores its low-level content hash in ResourceImpl serialization. Joining the high-level resource ID to the low-level content hash through the high-level object record is what resolves .ids names to actual texture payloads. This corrects the earlier simplified description of the sidecar as a direct content-hash-to-filename map.

## Internal texture format mapping

Do not use the public client ETextureFormat numeric enum to decode the serialized texture format field. The internal RAMSES SceneGraph ETextureFormat enum at release 27.0.139 inserts additional formats (R16, RG16, RGB16, etc.) and therefore has different numeric values.

For the recovered icon corpus, the internal enum confirms:
- 3 = RG8; 2 bytes per pixel. Exported as grayscale+alpha (first channel luminance, second channel alpha).
- 9 = RGBA8; 4 bytes per pixel.

All 1,194 icon texture resources used one of these two formats and the default channel swizzle [0,1,2,3]. This made a small Python decoder sufficient; no ETC2/ASTC decoder or full RAMSES SDK build was needed for this corpus.

## Parser implementation

Added scripts/research/mgu22_ramses_res_extract.py to the research branch. It:
1. Reads the RAMSES two-line version header and both TOC offsets.
2. Resolves high-level resource IDs through serialized Texture2D objects to low-level content hashes.
3. Parses low-level TOC metadata and texture dimensions/format/swizzle/mip sizes.
4. Decompresses LZ4 resource blobs.
5. Uses the matching .ids sidecar to restore original PNG filenames.
6. Exports RG8 and RGBA8 PNGs plus a JSON manifest; unsupported formats are skipped rather than guessed.

Dependencies: Python, lz4, Pillow.

## Deliverables

- Extracted PNG package: mgu22-id8-icons-export.zip (1,194 PNGs plus textures.json).
- Visual sample: mgu22-id8-icon-sample-sheet.png (first 100 alphabetically sorted icons).
- Source extractor: scripts/research/mgu22_ramses_res_extract.py.

## Limits and next steps

- The exporter currently targets the observed default icon corpus formats RG8 and RGBA8. It does not yet decode ETC2, ASTC, floating-point, cube or 3D textures found elsewhere in widgetasset.
- Extend the extractor to parse bitmap resources in Stage, GraphicFrame, IC background, SuperStack and other widgetasset packages.
- Parse the corresponding widget.pbw files to join icon resource IDs to widget parameters, states, tint/opacity and visibility rules.
- Generate a semantic icon catalogue with package name, localized role where recoverable, dimensions, format, widget type and source path.

## Confidence

- High: all 1,194 icon resource entries were parsed, LZ4-decompressed, joined to .ids names and exported; counts, dimensions, formats and zero-unmapped result were measured from the recovered files.
- High: high-level and low-level TOC structures and resource-ID join are supported by the 27.0.139 source implementation.
- Medium: interpretation of RG8 as grayscale+alpha is supported by its two-channel pixel distribution and visual previews; confirm exact shader sampling/tint behavior when decoding eWidgetType_Icon.
- Not established: complete assetDB icon inventory beyond class_default, non-icon widgetasset bitmap decoding and all per-icon runtime state/tint rules.