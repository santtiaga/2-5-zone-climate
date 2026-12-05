# ID8 menu-large icon family and class separation — 2026-12-02

## Discovery

The original filesystem has a separate AssetDB icon family root:

```text
MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8/assetDB/icons/class_menu_large/
```

This directory contains 92 icon package directories. It is separate from `class_default`, `class_status`, `class_hud`, `class_ID8_2_large`, and the other icon classes under `assetDB/icons/`.

The `class_menu_large` directory contains dedicated menu-scale assets, including:

- `icon_Menu_Large_Fan`
- `icon_Menu_Large_Navigation`
- `icon_Menu_Large_Settings`
- `icon_Menu_Large_DriveSettings`
- `icon_Menu_Large_LeftSeat`
- `icon_Menu_Large_RearSeatView`
- `icon_Menu_Large_RadioPresets`
- `icon_Menu_Large_ShortMessages`
- `icon_Menu_Large_MyModes`

This establishes that BMW ships a separate icon family for large menu entries. It must not be conflated with the 84×84 `class_default/icon_Fan` outline icon or its `icon_Fan_filled` counterpart. The class name indicates a menu-large presentation family; actual consumer context still needs to be established from applet layouts.

## Exact package inventory: menu-large Fan

Source directory:

```text
.../assetDB/icons/class_menu_large/icon_Menu_Large_Fan/
```

| File | LFS SHA-256 | Payload size |
|---|---|---:|
| `wbitmaps.res` | `d6c7545a264b68f7a02ab27a7932a3c10883acdefdcc7b10eb2f54c60584fade` | 29,815 bytes |
| `wbitmaps.res.ids` | `f57941a59a1ca13e0b4b8d3c643955e5043dd0122d900fc22336b99600705096` | 63 bytes |
| `widget.pbw` | `8550059c95372a3e490252310f93f2e349f3cb464537087b7523226f4bb3c6d9` | 1,107 bytes |

The payload sizes above are the values in Git LFS pointer metadata. The PBW and bitmap contents have not yet been decoded in this pass.

## Class separation observed in the filesystem

The parent `assetDB/icons/` has these class directories:

- `class_default`
- `class_menu_large`
- `class_ID8_2_large`
- `class_hud`
- `class_status`
- `class_speller_round`
- `class_speller_round_preview`

This is evidence that the icon system is organized by presentation class rather than a single flat pool. The dedicated `LT_IconClasses.pbw` registry contains class definitions and size-constant references, including Standard, Slider, Status, Checkbox, OnOffSwitch, Radiobutton, Inline, Large, App_Matrix, Nav_AdditionalInfo, Nav_ChargingType, ID8_2_Large and Dynamic.

## Implications for application shell work

1. Use `class_default` for standard-size icons only when the consuming widget uses the matching Standard/default icon contract.
2. Keep `class_menu_large` resources separate; they are likely intended for larger menu entries/tiles, not automatically for compact side navigation.
3. Do not infer that a selected navigation state should use a `*_filled` bitmap. The common Icon PBW also exposes appearance, color, container-active and image-ID parameters, so selection may be represented by widget state/style rather than a different bitmap.
4. For the compact sidebar, continue to resolve the actual applet's icon class and parameter binding before selecting a resource family.
5. The 84×84 fan outline/filled pair remains visually confirmed, but the large menu fan should be decoded and compared before any UI reuse.

## Next investigation

- Pull and decode the nine representative menu-large packages listed above.
- Compare dimensions, format codes, semantic IDs, widget PBW contracts and actual glyph geometry against the standard fan/default icons.
- Inspect parent applet PBA instances for references to menu-large AssetDB resources and their class bindings.
- Locate compact navigation/side-menu consumer instances to establish the correct resource family for the current shell.
