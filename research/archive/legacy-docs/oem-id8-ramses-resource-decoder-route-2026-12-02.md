# RAMSES 27.0.139 compatibility and resource-file extraction route — 2026-12-02

## Exact version match

The recovered MGU22 resources identify themselves as [RamsesVersion:27.0.140] with GitHash 30966. The public BMW Car IT RAMSES repository has a signed release tag 27.0.139 (tag object 6dee0317d0aba718ea37629c4a3d8daa154e59e5, commit 3b3dc95ca9b63a167b36dfe00b74c41275aab0e1). This is one patch revision below the MGU payload.

Crucial compatibility detail: in the 27.0.139 source, RamsesVersion::MatchesMajorMinor compares only major and minor components; it deliberately does not require the patch component to match. ResourceDataPoolImpl::addResourceDataFile calls ReadRamsesVersionAndPrintWarningOnMismatch before parsing resource data. Therefore a 27.0.139 loader should accept a 27.0.140 resource file at the version gate (both are 27.0). This does not yet prove that every binary detail is compatible, but it removes the patch-number mismatch as a blocker.

## Confirmed resource-file layout from source

At tag 27.0.139, ResourceDataPoolImpl::addResourceDataFile performs the following:
1. Reads the two-line RAMSES version/GitHash header.
2. Reads two uint64 offsets: the high-level resource TOC and the low-level resource block/TOC.
3. Seeks to the low-level block and reads ResourceTableOfContents.
4. The TOC entries contain resource type, 128-bit content hash, decompressed size, compressed size, byte offset and serialized size.
5. Individual resources are loaded lazily from their indexed offsets.

ResourcePersistation::WriteNamedResourcesWithTOCToStream writes the low-level TOC first and then serialized resources. ResourceTableOfContents writes a uint32 entry count followed by fixed metadata records. SingleResourceSerialization serializes a resource header and then the raw or compressed data blob.

ResourceSerializationHelper defines the per-resource header fields in order: uint32 resource type, resource name string, uint32 compression status, uint32 compressed size, uint32 decompressed size, uint32 cache flag, then type-specific metadata. TextureResource metadata includes width/height (and depth for 3D), format, four channel swizzle values, mip count, per-mip byte sizes and a generate-mip-chain flag.

TextureResource exposes width, height, depth, mip sizes, pixel format and swizzle. ResourceBase exposes the raw data blob and supports decompression through the SDK's LZ4CompressionUtils. These interfaces provide a concrete path to a decoder without reverse-engineering the whole binary format from scratch.

## Official tools and limitations

The 27.0.139 source tree contains utils/ramses-resource-tools (resource packer) and utils/ramses-shader-tools (GLSL-to-effect resource compiler). ResourcePacker loads each input resource file through ResourceDataPool::addResourceDataFile and re-saves a combined resource file. The shader tool writes .res effect payloads and an effect hash sidecar.

The packer is not itself an exporter: it combines resource files rather than exporting their texture pixels. For a usable icon atlas, the next step is a small companion extractor built against the same SDK internals, using ResourceTableOfContents and SingleResourceSerialization/ResourcePersistation to enumerate resources, decompress texture blobs, and emit PNG plus metadata. A parallel effect extractor can dump effect source/config where the payload retains it, but compiled shader binaries may not contain original GLSL text.

## Practical extraction design

1. Pin BMW Car IT RAMSES source to signed tag 27.0.139 (commit 3b3dc95ca9b63a167b36dfe00b74c41275aab0e1).
2. Build the SDK and its resource tools in a disposable GitHub Actions job or local Linux environment; do not vendor or patch the user's application.
3. Add a separate read-only utility that opens each .res file, enumerates TOC entries and calls the SDK deserializer for each resource.
4. For Texture2D resources, output PNG per mip level, preserving width, height, format, swizzle, resource hash and original .ids mapping.
5. For Effect resources, export resource hash/name and parsed effect metadata; retain compiled shader binaries if original GLSL is not recoverable.
6. Compare outputs against .res.ids and .attributes sidecars before generating a searchable icon atlas.

## Source references

- RAMSES release tag 27.0.139: https://github.com/bmwcarit/ramses/releases/tag/27.0.139
- Tag commit: https://github.com/bmwcarit/ramses/commit/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1
- ResourceDataPoolImpl.cpp: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/client/ramses-client/impl/ResourceDataPoolImpl.cpp
- RamsesVersion.cpp: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/client/ramses-client/impl/RamsesVersion.cpp
- ResourceTableOfContents.cpp: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/framework/Components/src/ResourceTableOfContents.cpp
- ResourcePersistation.cpp: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/framework/Components/src/ResourcePersistation.cpp
- SingleResourceSerialization.cpp: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/framework/Components/src/SingleResourceSerialization.cpp
- ResourceSerializationHelper.cpp: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/framework/Components/src/ResourceSerializationHelper.cpp
- TextureResource.h: https://github.com/bmwcarit/ramses/blob/3b3dc95ca9b63a167b36dfe00b74c41275aab0e1/framework/SceneGraph/Resource/include/Resource/TextureResource.h

## Confidence

- High: MGU payload version 27.0.140/GitHash 30966; existence of signed 27.0.139 release; version gate compares major/minor only; resource-file and texture metadata serialization fields are explicit in source.
- Medium: expectation that 27.0.139 can deserialize 27.0.140 assets; version gate accepts them, but runtime/resource parser compatibility still needs a test against the actual files.
- Not yet done: compiling the SDK, running the decoder against MGU resources, exporting texture pixels or validating visual previews.