# ID8 fan icon resource discovery and variant join — 2026-12-02

## Result

The exact OEM AssetDB directories requested for the fan navigation icon are present in the uploaded MGU22 filesystem. They are not project-side SVGs or guessed names:

- `icon_Fan` — neutral/default candidate.
- `icon_Fan_filled` — filled-state candidate.
- `icon_Fan_Small` — additional small-size family; do not substitute it for the regular icon without checking its dimensions and consumers.

All three are under:

```text
MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8/assetDB/icons/class_default/
```

This confirms that the intended default/filled pair exists in the source filesystem. The visual appearance, dimensions, and actual consumer binding still need payload decoding and comparison.

## Exact source package inventory

| Family | Source files | LFS payload sizes |
|---|---|---:|
| `icon_Fan` | `wbitmaps.res`, `wbitmaps.res.ids`, `widget.pbw` | 1,851 / 52 / 1,099 bytes |
| `icon_Fan_filled` | `wbitmaps.res`, `wbitmaps.res.ids`, `widget.pbw` | 1,594 / 59 / 1,045 bytes |
| `icon_Fan_Small` | `wbitmaps.res`, `wbitmaps.res.ids`, `widget.pbw` | 1,729 / 58 / 1,041 bytes |

The GitHub tree records these package files as LFS pointers. Their SHA-256 object IDs are:

| Family | File | LFS SHA-256 |
|---|---|---|
| `icon_Fan` | `wbitmaps.res` | `605f5db9f8e31c49f2109c38e605b69c9a972278d981705c58a11bda07f69464` |
| `icon_Fan` | `wbitmaps.res.ids` | `1128fd895cc8d6e09ef2077df996412f08460f2ac4283b07065254da100d9dd6` |
| `icon_Fan` | `widget.pbw` | `1dd9fd60247b27f9b509b07e2befd1c831ea20f1b51cc960d40b1e7fc84c1fa2` |
| `icon_Fan_filled` | `wbitmaps.res` | `d8ec6af413512c7acc4182b966efa29ba8f77bd32d480fe488c69ff3c575ec55` |
| `icon_Fan_filled` | `wbitmaps.res.ids` | `59b582fbece626ca1b93745cb5c160f1de482c6a8d32c58025d758e935080ba4` |
| `icon_Fan_filled` | `widget.pbw` | `41cd7f795c6da168d9bab37072ee7231c88255d1ac584b9160ee5ba7741ede35` |
| `icon_Fan_Small` | `wbitmaps.res` | `1585a9ff330853d979c8a8c226122b8cfc70b00b8a6dd9431503166ad221747a` |
| `icon_Fan_Small` | `wbitmaps.res.ids` | `a993c7a76ca04e8ac0b25bb9af86ccc88dd87f5a3eae632aa2d02f74bc1fc1dc` |
| `icon_Fan_Small` | `widget.pbw` | `9467489c5d719f610cde0d1efba510b45c2b881fa8f9a20f6e50dbfa559d0644` |

## Related source structure

The common ID8 HMI tree also contains:

- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/Icon.pbw`
- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/LT_IconClasses.pbw`
- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widgetasset/icon/icon.pbw`

These are separate from the per-icon AssetDB packages above. The three common-widget files are also LFS-backed in the repository. Treat them as the next link in the chain: icon class definition → icon widget/asset contract → AssetDB RES/IDS payload. Do not assume the names alone prove the exact class binding.

## Evidence boundary

Confirmed from the repository tree and LFS pointer metadata:
- exact directory names and source paths;
- existence of the default, filled and small families;
- presence of each family's RES, IDS and PBW files;
- LFS object SHA-256 and declared payload size.

Not yet confirmed:
- decoded bitmap names/resource IDs;
- PNG dimensions, pixel format and alpha;
- whether the regular and filled assets are identical geometry with different fill, or separate designs;
- exact PBW/class-to-AssetDB binding and consuming applet;
- selected/active state conditions.

A temporary GitHub Actions audit was added on this research branch to pull the original icon AssetDB LFS objects, scan PBW/IDS metadata for fan/airflow-related names and preserve source packages in an inspection artifact. The artifact result must be checked before recording bitmap dimensions or declaring the pair ready for application use.

## Next steps

1. Inspect the Actions artifact and extract the three fan packages.
2. Decode each `wbitmaps.res` with its exact `wbitmaps.res.ids` sidecar; preserve the original files and hashes.
3. Render a side-by-side contact sheet for `icon_Fan`, `icon_Fan_filled` and `icon_Fan_Small`.
4. Decode the three common icon PBWs and trace class/resource references to the AssetDB IDs.
5. Find actual applet consumers and verify whether default/filled is the correct state pair for a selected navigation item.
6. Only after that, replace the shell's temporary icon glyphs with the original assets and record the integration commit separately.


## Decoded bitmap results (2026-12-02)

A selective GitHub Actions LFS pull completed successfully for the fan and climate icon packages. The original RES/IDS/PBW files were downloaded and decoded with the repository's RAMSES 27 bitmap decoder. The decoder output was independently checked against the exact sidecar IDs.

| Asset | Semantic bitmap | Resource ID | Canvas | RAMSES format | Preview interpretation |
|---|---|---|---:|---:|---|
| `icon_Fan` | `icon_Fan_V01.png` | `0xf08c872a9b341c7db2d134e3881aa81c` | 84×84 | code 2, 2 bytes/pixel | Luminance/alpha (LA) reconstruction; thin outline |
| `icon_Fan_filled` | `icon_Fan_filled_V01.png` | `0xc45ceebfd0bafbec826366307f2886bf` | 84×84 | code 5, RGBA8 | Filled white fan |
| `icon_Fan_Small` | `icon_Fan_Small_V01.png` | `0x740c04ced5e50a226df6bbc50c3fd464` | 84×84 | code 5, RGBA8 | Smaller outline glyph in the same canvas |
| `icon_Climate_AC` | `icon_Climate_AC_V01.png` | `0x936aa874a0fd06c8d5886265bd107d08` | 84×84 | code 2, 2 bytes/pixel | LA preview reconstruction |
| `icon_Climate_Airdistribution` | `icon_Climate_Airdistribution_V01.png` | `0x751ec8a9a852835f7aad103c395459e8` | 84×84 | code 2, 2 bytes/pixel | LA preview reconstruction |

The format-2 raw payloads are two-channel and have not yet been assigned a formal enum name from BMW's format registry. For visual inspection they were interpreted as luminance + alpha (LA), which produces the expected monochrome transparent glyph. The original raw payloads are retained; do not rewrite the OEM data as RGBA or discard it.

The regular fan and filled fan are a strong visual pair: the first is outline-only and the second is solid-filled, both with the same 84×84 canvas. `icon_Fan_Small` is visibly smaller inside that canvas and is a distinct size variant. This supports using the regular outline and filled pair for the side-menu default/selected visuals, while keeping the small variant separate.

## Widget-definition observations

The decoded PBW strings establish a subtle implementation difference:

- `icon_Fan` declares `eWidgetType_Icon`, `eParam_IconType`, `Icon_Default`, and the `standard` icon type, alongside Color/Opacity/Visible/Brightness parameters.
- `icon_Fan_filled` and `icon_Fan_Small` declare `eWidgetType_Image` and bind their named PNG through `eParam_ImageId`; they expose Color/Opacity/Visible/Brightness parameters but do not expose the same IconType field in the decoded strings.

Thus the source names and previews prove the visual variants, but do not prove that the two PBWs share an identical runtime class contract. A shell integration should use the correct widget/image path for each asset rather than forcing them through one assumed IconType API.

The selective audit workflow completed successfully and produced a reproducible source/decoder artifact. The source files, decoded raw payloads, and manifests were included. A separate preview/contact-sheet pass is being added so the 2-channel format-2 icons are rendered consistently alongside the RGBA8 variants.

## Updated status

- [x] Exact source paths and LFS object IDs recorded.
- [x] Fan outline, filled and small bitmap resources decoded.
- [x] Sidecar semantic IDs joined to the main RES TOC by the repository decoder.
- [x] 84×84 dimensions and raw pixel formats recorded.
- [x] PBW widget-type differences inspected.
- [ ] Resolve the formal RAMSES format-code-2 name from the source format registry.
- [ ] Resolve parent applet consumers and the precise selected-state condition.
- [ ] Integrate the verified regular outline/filled pair into the application shell and visually validate it.


## Common icon framework and consumer scan (2026-12-02)

The follow-up LFS extraction also recovered the common definitions:

- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/Icon.pbw`
- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widget/LT_IconClasses.pbw`
- `ivi_fs/rootfs/usr/share/hmi/data/ro/common/id8/widgetasset/icon/icon.pbw`

Decoded string observations:

- `Icon.pbw` declares both `eWidgetType_Icon` and `eWidgetType_Image`, with Color, Visible, ImageId, Opacity, Brightness, TextureScaleU/V, ContainerActive, Appearance and preferred-size parameters.
- `LT_IconClasses.pbw` defines reusable classes including Standard, Slider, Status, Checkbox, OnOffSwitch, Radiobutton, Inline, Large, App_Matrix, Nav_AdditionalInfo, Nav_ChargingType, ID8_2_Large and Dynamic. Most classes resolve width/height through named constants such as `IconClass_Standard_Width` and `IconClass_Standard_Height`.
- The generic `widgetasset/icon/icon.pbw` exposes an Image-based asset contract with Color, Visible, Opacity, ContainerActive and ImageId.

A raw-string scan of the recovered applet PBA corpus produced **no direct references** to `icon_Fan`, `icon_Fan_filled` or `icon_Fan_Small`. This is a negative string-level result only: it does not prove that the assets are unused, because consumers may refer through class/resource IDs, imported asset IDs, or runtime data rather than semantic filenames.

The audit artifact now includes the source packages, decoder manifests, 2-channel preview reconstructions, the RGBA previews, the common icon PBWs, a consumer-scan report and an indexed contact sheet. See the [successful icon-audit workflow run](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46919268108).

## Remaining work after the common-framework pass

1. Resolve the common Icon / IconClass parameter contract against the fan PBW's `Icon_Default` and `standard` fields.
2. Search parent applet PBA instance records and AssetDB ID registries for indirect consumers; the semantic-name grep is not enough.
3. Identify the formal RAMSES format-code-2 enum and validate LA interpretation against the renderer or an OEM capture.
4. Integrate the outline/filled visual pair in the application shell only after the class and state mapping is understood.
