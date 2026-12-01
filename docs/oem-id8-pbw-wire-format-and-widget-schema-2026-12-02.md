# MGU22 PBW wire-format structure and shared widget schema — 2026-12-02

## Result

Inspected the recovered PBW files as protobuf wire-format messages without assuming a .proto schema. The binary begins with a single length-delimited field 1 wrapper; its payload is the widget descriptor message. This is directly visible in the byte stream (for example Stage widget.pbw starts `0A D0 16`, followed by the length-delimited field-1 body).

The `id8/` subtree contains 1,208 PBW files (1,192 class_default icon/image widgets plus 16 widgetasset PBWs). The separately extracted `ivi/common/id8/widget/` shared library contains another 16 PBWs, bringing the currently recovered total to 1,224. The field census below is scoped to the 1,208 files under `id8/`; shared-shell PBWs are analyzed separately in `oem-id8-shared-shell-widget-contracts-2026-12-02.md`. Counts below are field occurrences across those 1,208 `id8/` files, not counts of files:

| Root field | Wire type | Occurrences | Observed content |
|---:|---:|---:|---|
| 1 | length-delimited | 1,208 | widget category/type descriptors; e.g. eWidgetType_Generate |
| 2 | length-delimited | 14 | secondary widget type, notably eWidgetType_Model |
| 3 | length-delimited | 1,196 | compact widget descriptor/identity block; icon/image packages expose names and eWidgetType_Icon/Image here |
| 4 | length-delimited | 8,455 | named parameters and parameter defaults/values |
| 5 | length-delimited | 2,498 | additional named values/overrides and structured references; often includes V4 variants and child transforms |
| 6 | length-delimited | 1 | external source/package path (cursor package) |
| 7 | length-delimited | 76 | structured component/model composition data; observed in model-driven and render packages |
| 9 | length-delimited | 1 | tile-background metadata, including `default`, `Image:` and `Graphic:` entries |
| 14 | length-delimited | 2 | import/interface declarations: `ImportTileBackgroundAsset`, `ListEntryInterface` |
| 19 | length-delimited | 16 | named animation/player tracks with state and keyframe-like data |
| 23 | length-delimited | 39 | named render/effect/material wiring blocks; includes shader/effect and uniform-to-widget-parameter joins |

All observed fields use protobuf wire type 2 (length-delimited) at this root level. Nested messages contain varints, fixed32 floats, nested length-delimited records and strings. This is strong evidence that PBW is a protobuf-wire serialization, although the exact message schema and enum definitions have not yet been recovered.

## Concrete value recovery: Stage background

`id8_Background_Stage/widget.pbw` declares `SizeX=1920.0` and `SizeZ=720.0` as fixed32 float values. This matches the 1920×720 target panel geometry already observed in the Stage scene metadata.

The same file exposes named states `Standard`, `MainMenu`, `Tablestack` and `Dimmed`; `SpotBrightness` defaults to 1.0 and `Dimmed` to 0.0. Six background variants `Content_Background_B1` through `B6` have V4 counterparts. The PBW also contains named animation/player tracks `player_mix`, `list_mix`, `list_opa`, `anim_standard_add/mul` and `anim_tablestack_add/mul`. These are actual serialized data values, not only printable strings.

## Concrete value recovery: Icon widget

`icon_Accept/widget.pbw` has a descriptor identifying `eWidgetType_Icon`, the `icon_Accept` instance name and the `Icon_Default` colour/state token. Its `eParam_Opacity` default is serialized as fixed32 float 1.0. `eParam_IconType` carries the `standard` token. It also contains `eParam_ScrollAreaDirection`, `eParam_ScrollAreaFadeParameters`, `eParam_ScrollAreaInverseWorldTransformation` and a `Color_V4` companion record.

This moves the icon research beyond parameter-name census: the PBW stores typed nested value records and concrete defaults, which can be recovered generically even before the full semantic schema is known.

## Render wiring: field 23

Field 23 is observed in blur, background, GraphicFrame, PowerGauge and colorbackground PBWs. Its nested printable identifiers include names such as `copy_pass`, `blur_pass_1_horizontal`, `fx_background__wiring`, `mat_backgroung`, `fx_band__wiring`, `mat_band`, `u_ScrollAreaFadeParameters` and `eParam_ScrollAreaFadeParameters`.

This field is the bridge between the widget-level PBW descriptor and the renderer's effect/material vocabulary. It carries effect/wiring names, material names and nested parameter associations. It can therefore be used to build a cross-reference between widget controls, PBX scene materials and shader uniforms.

## Inspector utility committed

Added `scripts/research/mgu22_pbw_inspect.py`. It:
- validates and unwraps the outer PBW field-1 wrapper;
- parses protobuf wire types 0, 1, 2 and 5;
- recursively decodes nested messages when structurally valid;
- preserves field numbers and wire types;
- reports printable strings and fixed32 values as float32;
- exports JSON without pretending the complete `.proto` schema is known.

Example:

`python scripts/research/mgu22_pbw_inspect.py path/to/widget.pbw -o widget.json`

Use this as a schema-discovery tool. It is not yet a lossless semantic editor or PBW reserializer.

## Next steps

1. Decode field 4 and field 5 nested record variants into named typed parameters, defaults, enum domains, and references.
2. Decode field 7 component/model trees and field 23 effect/material wiring into a graph, joining PBW references to PBX scene objects and `.res.ids` names.
3. Decode field 19 animation track/keyframe records and recover timing/interpolation/value semantics.
4. Search the firmware or public BMW/RAMSES tooling for the matching PBW schema/message names to replace inferred field labels with confirmed definitions.
5. Apply the same parser across shared shell widgets (BasicFullscreen, BasicOverlay, BasicPopup, BasicTile, BasicButtonRound, DirectTouchButton, OnOffSwitch, GraphicFrame) and build a global component catalogue.

## Confidence

- High: outer wrapper, protobuf wire-type framing, observed root field numbers/counts, concrete strings and fixed32 float values are directly parsed from recovered PBW bytes.
- Medium: semantic interpretation of fields 1–23 is based on repeated structures and cross-package identifiers; fields 4, 5, 7, 19 and 23 require deeper schema validation.
- Not established: complete protobuf schema, all nested field meanings, enum domains, default inheritance, runtime override precedence, and exact renderer lifecycle semantics.