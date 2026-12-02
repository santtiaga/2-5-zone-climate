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
