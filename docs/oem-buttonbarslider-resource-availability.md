# MGU22 ID8 — buttonbarslider resource availability and extraction correction

## Confirmed source-tree inventory

A full source-tree inventory for SWFK 0000a6b1_007_023_004 was found inside
the research report archive at:

- mgu22_filesystem/swfk_0000a6b1_007_023_004/file-inventory.json

The inventory contains 14,380 entries and explicitly lists both generic ID8
button-bar slider deliveries under:

    id8/widgetasset/deliveries/buttonbarslider/

This is inventory metadata (path, byte size and SHA-256), not the raw resource
bytes. It proves the resources exist in the source filesystem represented by
that inventory and provides hashes for later verification.

### id8_button_bar_slider

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| bitmaps.res | 3,627 | 78855eaaab083e849c0ce0ac65f04fd827c38dd4bfe240437dc41c335a54eba6 |
| bitmaps.res.ids | 56 | 503eee336849a024396190d0f9f445264319ae048fe84252cf263a507559ef76 |
| effects.res | 6,141 | dfac234b654ec137531a93d21bcf3ca0bb19dcbf1a67eec1c6cae9f9d429a054 |
| effects.res.ids | 97 | f5538d910130f6ad21a3ac49fb7f692288f028030af73428f3dc73132ed3e682 |
| meshes.res | 6,747 | e1f02fbcdf034f4591dd04e6662f98e8082eff608c6e0ff3e2a44ac843661df4 |
| meshes.res.attributes | 1,423 | a386e9f216dfe801875c138575120849ed9d541d36ed1ac316629bacf40f6455 |
| scene.pbx | 3,018 | 83fb6d62925d038c895b069e5bd49991a19bcb5f98931ff8c9b67ebda0c1a4a5 |
| widget.pbw | 6,246 | e61e59638f7b47bd6f4745ce3a1245b3fcb1f732f2fb7214631ae6ead9174594 |

### id8_button_bar_slider_background

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| effects.res | 4,931 | fadac95ee728a6fd0159e271f2ecdba392fb867c31b33724770475960d3f3dd3 |
| effects.res.ids | 54 | 6a2a7434a813829ee415f4d77b4280822dc79e7ee590a3e1c8748fce19fbd997 |
| meshes.res | 3,855 | ef17ef70e19873686365bba384945bdbd498e226a9d4650d3afef4986c7a4d7f |
| meshes.res.attributes | 916 | e9f3a70029f9e63aa4b7eb762592903a1a112a2514daaaa0ead0a7e189f570d8 |
| scene.pbx | 1,980 | f2fb10a1d10e8cfd38a6007f75e2b10d3c21904912fca3ac14e71f01af2c9118 |
| widget.pbw | 2,933 | e213cdc67a209b07591f26a67386fc04060305dcfbf024bf494a94c8b1425bf6 |

The inventory does not list a bitmaps.res under the background delivery. That
absence is recorded as-is; do not infer that its background is textureless
until its PBW/scene/material references are inspected.

## Why the first focused payload omitted these files

The earlier focused extractor selected ID8 assets only when the path contained
one of a fixed set of climate-related tokens. The buttonbarslider folder name
has none of those tokens. The PBW LT_Slider_ClimateMenu_8_2 referenced the
package correctly, but the path filter did not include it.

The original focused payload has 413 files. Its omission is a filtering issue,
not evidence that BMW's source filesystem lacks the resources.

The corrected extractor is:

- tools/extract_mgu22_climate_payload.py

It now explicitly includes buttonbarslider. Regression coverage is in
tests/test_extract_mgu22_climate_payload.py.

## Binary availability limitation

The current workspace contains the focused climate payload and a report ZIP
that carries the source inventory as text, but no original full filesystem ZIP
or extracted raw buttonbarslider directory. I therefore cannot yet decode
these binary resources or verify their hashes against the original bytes.

When the original mgu22_ihka_full.zip (or just the two delivery directories)
is available, run:

~~~bash
python3 tools/extract_mgu22_climate_payload.py /path/to/mgu22_ihka_full.zip \
  --out mgu22_climate_payload_with_buttonbarslider.zip
~~~

Then extract the two deliveries and verify the SHA-256 hashes above before
decoding their bitmap/mesh/effect TOCs and GLSL.

## Evidence boundary

Confirmed:
1. Both package directories exist in the SWFK source-tree inventory.
2. All file sizes and SHA-256 values above are present in that inventory.
3. The ClimateMenu parent PBW references both package asset IDs.
4. The earlier focused extraction logic explains why these files were omitted.

Not yet confirmed:
- The actual decoded geometry, shader source or rendered appearance.
- Texture count and content for the main slider asset.
- Whether the background package uses a generated mesh, embedded constant
  color, or another resource path.
- Any relationship between these slider visuals and the PBA's unresolved
  live Value source.


## Inventory hash verifier

The exact file records are also stored in
research/oem_buttonbarslider_inventory.json. Once the source resources are
available under an extracted SWFK root, verify byte-for-byte identity with:

~~~bash
python3 tools/verify_oem_resource_hashes.py /path/to/extracted/swfk/rootfs \
  --manifest research/oem_buttonbarslider_inventory.json
~~~

A missing file or any size/SHA-256 mismatch produces a non-zero exit status.
The verifier never modifies the source resources.
