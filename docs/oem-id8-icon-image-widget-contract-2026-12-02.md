# ID8 icon/image widget contract — class_default PBW census — 2026-12-02

## Corpus-wide result

Inspected the printable serialized identifiers in all 1,192 class_default widget.pbw packages and counted unique widget types/parameter names per package.

- 1,000 packages use eWidgetType_Icon.
- 192 packages use eWidgetType_Image.
- All 1,192 use eParam_ChildSortOrderRank, eParam_ImageId, eParam_WrapModeU, eParam_WrapModeV, eParam_ScrollAreaFadeParameters, eParam_ScrollAreaDirection, eParam_Color, eParam_Opacity, eParam_Visible and eParam_Brightness.
- 1,108 packages expose eParam_Color_V4.
- Exactly the 1,000 eWidgetType_Icon packages expose eParam_IconType; the 192 eWidgetType_Image packages do not.

This establishes two shared image primitives in the OEM icon corpus: semantic icons with an additional IconType parameter, and generic image widgets without that parameter. Both share the same baseline image/tint/opacity/visibility/brightness/scroll-fade contract.

## Bitmap join

Each widget.pbw exposes eParam_ImageId and a concrete bitmap filename such as icon_CompassPerspective17_V01.png or icon_Accept_V01.png. That filename joins to the package's wbitmaps.res.ids sidecar, whose high-level resource ID joins through the .res high-level TOC to the low-level texture resource and exported PNG.

The correct join chain is therefore:

widget.pbw ImageId filename → wbitmaps.res.ids high-level resource ID → .res high-level TOC object offset → ResourceImpl low-level content hash → low-level TOC texture payload → PNG.

This is now a fully demonstrated end-to-end asset resolution path for the class_default icon corpus.

## Example widget differences

icon_CompassPerspective17 and icon_Accept use eWidgetType_Icon and include eParam_IconType, plus tint/opacity/brightness/visibility and scroll-fade parameters. icon_AirConsole uses eWidgetType_Image and retains the shared image/tint/opacity/brightness/visibility/fade parameters but omits eParam_IconType.

Readable state/value strings in representative icon widgets include Icon_Default and standard. These are retained as literal tokens; their full enum/state semantics still require PBW decoding or runtime evidence.

## Design-system implications

- Icons are not merely static files: the widget package defines how the bitmap is placed and how it responds to tint, opacity, brightness, visibility, scroll fade and child sorting.
- The Icon/Image distinction is a real reusable HMI component boundary and should be reproduced as separate widget primitives in any faithful ID8 implementation.
- eParam_Color and eParam_Color_V4 indicate that tinting exists in both older and V4 colour parameter forms; exact precedence/version selection still needs runtime or PBW schema confirmation.
- Scroll-area fade is part of the baseline icon/image component contract, not a special effect limited to large background panels.

## Next steps

1. Decode PBW field types and value bindings to recover actual defaults, enum domains, geometry and parameter IDs rather than relying only on printable strings.
2. Generate a searchable JSON catalogue joining package name, widget type, ImageId, high-level resource ID, texture hash, dimensions, format and all parameter names.
3. Compare icon/image widgets with shared GraphicFrame, BasicButtonRound, DirectTouchButton and MaskImage widgets to recover button composition, hit areas and focus/pressed states.
4. Trace the consumer of eParam_Color/eParam_Color_V4 and the Icon_Default/standard values to establish the tint and theme rules.

## Confidence

- High: per-package widget type and parameter presence counts, exact identifier strings and ImageId filename joins.
- Medium: interpretation of Icon and Image as separate reusable primitives with different semantics; strongly indicated by their distinct parameter sets.
- Not established: PBW parameter types, numeric defaults, enum values, exact visual size/position, and renderer state transitions.