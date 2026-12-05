# ID8 Selectionbar text-color and cross-applet FID corpus audit — pass 15 (2026-12-02)

## Scope

This pass searched the full 6,406-entry nested archive `mgu22-global-id8.zip` from the existing Library artifact, not just the seven-PBA selective audit. It inspected the shared Selectionbar/MenuBar PBWs, generic text-class importers, text-class catalog, system color registry and every PBA binary in the archive for the climate icon FID byte sequences.

## 1. Selectionbar color imports are shared with MenuBar

The exact string `ImportTextClass_ColorAsExternal_Selectionbar_Primary` occurs in exactly two PBWs:

- `ivi/common/id8/widget/LT_Button_SelectionBar.pbw`
- `ivi/common/id8/widget/LT_Button_MenuBar.pbw`

The companion `ImportTextClass_Color_Selectionbar_Primary` also occurs in exactly those two PBWs. No other PBW/PBA/PBC/PBX/XML/TXT entry in the archive contains either full provider name.

This is a useful architectural clue: the primary Selectionbar text/color treatment is a shared menu-navigation style, not a climate-only customization. The MenuBar button is the best next comparative widget for determining whether the same text/glyph color path is used in another navigation component.

## 2. Generic ImportTextClass exposes external-color inputs, but not the missing provider

The archive's `ivi/common/id8/widget/ImportTextClass.pbw` is a generic text-class import wrapper. Its decoded strings include:

- `ExternalColor`, `UseExternalColor`;
- `eParam_Text`, `eParam_TextVariant`, `eParam_FontSize`, `eParam_FontStyle`, `eParam_LineHeight`, `eParam_BaseLineOffset`;
- text alignment, cutting, format, trim, scroll/fade and opacity inputs;
- `ImportTextClass_Bindings`.

The generic importer therefore has an explicit external-color interface, consistent with the name of the Selectionbar provider import. But the actual `ImportTextClass_ColorAsExternal_Selectionbar_Primary` provider implementation is not present as a separately named PBW in this archive. `ImportCustomTextclass.pbw` includes other concrete color imports (for example `ImportTextClass_ColorAsExternal_Dtb_Icon` and `ImportTextClass_Color_Dtb_Icon`) but no Selectionbar-primary implementation.

The small `LT_TextClasses.pbw` catalog only exposes generic Text and ColorText widget types; it does not resolve the missing provider.

## 3. System color registry is not the semantic Selectionbar palette

The shared `system_colorregistry.pbc` contains only the small generic set:

`COLOR_BLACK`, `COLOR_BLACK_TRANSLUCENT`, `COLOR_BLUE`, `COLOR_GREEN`, `COLOR_RED`, `COLOR_WHITE`, `COLOR_YELLOW`, `COLOR_GRAY25`, `COLOR_GRAY50`, `COLOR_GRAY75`.

No Selectionbar-specific semantic color token is visible in this registry. The exact imported primary color provider is therefore still unresolved; do not substitute a generic system color as the native selected color.

## 4. Cross-applet FID corpus scan

The full nested archive contains 6,406 entries and includes substantially more applet PBAs than the previous seven-file audit. Searching all file payloads for the little-endian 32-bit FID byte sequences produced:

| FID | PBA files containing the byte sequence | Non-climate consumers observed |
|---|---:|---|
| `0x50000137` | 8 | `car_seat/seathaxn.pba`, `car_charging/charginghaxn.pba`, `car_mymodes2/moments_happykids_haxn.pba`, `ipaapplet/ipa.pba`, `hmidummyapps/hmicoredummyid8.pba` |
| `0x50000911` | 1 | none in this archive; only climate Selectionbar PBA |
| `0x5000002A` | 14 | parking applets, communication device list, My Modes, FESRUEKO, personalization, Alexa, MPP, and others |

The scan found the exact four-byte little-endian sequence in PBA payloads, not a decoded semantic mapping. It does **not** by itself prove that every occurrence is an icon resource field; PBA protobuf payloads may contain the same scalar in different contexts. Treat this as a corpus-wide candidate join signal only.

The cross-applet recurrence of `0x50000137` means the value is not unique to the climate applet. It is likely a shared/global resource identifier or a reused scalar value. To prove its icon identity, the next pass must parse each consumer PBA's component instance and parameter context, then join the authored icon parameter to the global resource provider/registry.

## 5. Updated findings

Confirmed:
- Selectionbar primary color imports are shared with `LT_Button_MenuBar`.
- Generic text-class import supports `ExternalColor` / `UseExternalColor`.
- No concrete Selectionbar-primary provider definition was found in the complete nested archive.
- FID byte sequences recur across multiple applet PBAs, including non-climate applets.

Not confirmed:
- exact selected/inactive colors;
- whether Selectionbar glyphs are tinted via the imported text class;
- whether every cross-applet occurrence of a FID is an icon field;
- the FID-to-AssetDB package/resource mapping;
- a native outline-to-filled icon swap.

## Next steps

1. Decode `LT_Button_MenuBar.pbw` side by side with `LT_Button_SelectionBar.pbw`, focusing on color imports and child Icon bindings.
2. Parse every PBA containing `0x50000137` and `0x5000002A` to identify the owning component/parameter field.
3. Search global resource/provider payloads outside the applet-PBA archive for a numeric FID index; the PBA recurrence alone is insufficient.
4. Inspect the Selectionbar/ MenuBar color class delivery and text color token source before choosing any selected-state tint in the prototype.


## 6. MenuBar comparison narrows the shared icon-color hypothesis

A direct string-level comparison of `LT_Button_MenuBar.pbw` (1,070 bytes) and `LT_Button_SelectionBar.pbw` (2,582 bytes) shows that both widgets use:

- `LT_TextClass_Selectionbar_Primary`;
- `LT_IconClass_Standard` with `Graphic` mapped from `Icon`;
- `ImportTextClass_ColorAsExternal_Selectionbar_Primary`;
- `ImportTextClass_Color_Selectionbar_Primary`;
- `ListEntryInterface`, `ListEntryBindings` and vertical scroll-area animation imports.

The MenuBar variant has a simpler layout: `Layout_2`, `Button_Menubar_Top_Margin`, `Button_Menubar_Spacing`, `Button_Menubar_Text_Margin`, `TextVisible` and `ElementSizePolicy`. It also exposes a second text slot `Text2`. Unlike the Selectionbar base PBW, the MenuBar PBW does not contain the dedicated `OnOffSwitch` variant or a `Checked`→`eParam_Selected` binding.

This is strong structural evidence that the external-color import is a shared style dependency of both standard navigation glyphs and their primary text. It makes a shared tint/color treatment for the standard icon child more plausible than a fan-specific image swap. However, the importer is named as a text-class import and the provider implementation is absent, so the exact target child and color-state logic are still not proven.

The next useful source is not another fan bitmap: it is the missing provider/color-class delivery or its generated runtime resource definition.
