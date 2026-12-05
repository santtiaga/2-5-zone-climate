# ID8 extracted-filesystem AssetDB coverage and LFS boundary — pass 18 (2026-12-02)

## Scope and method

This pass used the Git tree metadata for the committed `MGU22_filesystem/extracted/ivi_fs` source on branch `research/mgu22-resource-id-joins`. The recursive tree was fetched from GitHub and filtered by file extension and path. This is a path/metadata audit only: it does not decode binary payloads.

Source tree:
- repository path: `MGU22_filesystem/extracted/ivi_fs`
- tree SHA: `0a37788f2e57c9bf43697270425c364422715661`
- recursive tree entries: 12,682
- recursive tree response: not truncated

## 1. HMI/ID8 serialized resource coverage visible in the committed tree

The recursive tree contains 1,533 files with these extensions:

| Extension | Count |
|---|---:|
| `.pbw` | 905 |
| `.pba` | 403 |
| `.pbx` | 47 |
| `.res` | 104 |
| `.ids` | 72 |
| `.pbc` | 2 |

The majority of relevant HMI payloads appear as Git LFS pointer blobs in the repository tree. The observed blob sizes are typically 127–133 bytes, not the original payload sizes. Therefore, tree metadata can establish presence, exact path, Git blob SHA and package coverage, but cannot provide the binary contents needed to parse a resource table.

This is an important distinction from the separate recovered nested archive `mgu22-global-id8.zip` (6,406 entries), whose payloads were available locally and were used for the previous PBW/PBA audits. Do not combine counts from these two source sets as if they were one identical corpus.

## 2. AssetDB directory coverage is a subset, not the full icon catalog

The committed `ivi_fs` tree contains 121 entries beneath:

`rootfs/usr/share/hmi/data/ro/common/id8/assetDB/`

Visible branches include:
- `EEW/baukasten/baukasten/` — four arrow packages (`arrow_down`, `arrow_left`, `arrow_right`, `arrow_up`);
- `EEW/icons/` — ten named icon package directories:
  - `icon_Batterystatus`
  - `icon_Colored`
  - `icon_ContactReplacementInitials`
  - `icon_Favorite`
  - `icon_Networkstatus`
  - `icon_NorthindicatorDirection`
  - `icon_NorthindicatorPerspective`
  - `icon_QQAddFav`
  - `icon_TrafficInfo`
  - `icon_twoIconStack`
- additional EEW IPA, layer-widget, MyVehicle, navigation and speech widget packages;
- a separate `assetDB/icon_dummy/` package with `icon_dummy.pbw`, `wbitmaps.res` and `wbitmaps.res.ids`.

The generic icon packages `icon_Fan`, `icon_Fan_filled` and `icon_Fan_Small` are not present in this committed `ivi_fs` AssetDB subtree. Their exact package paths and payload metadata were previously recovered from the separate extracted source root `swfk_0000a6b1_007_023_004` and the local all-applet archive. This is not a contradiction: the sources represent different filesystem/package slices.

## 3. Why the current tree cannot close the FID join

The PBA-side resource references are already structurally confirmed:
- `0x50000137` — 15 authored references in eight PBA files, including climate `IconVentilation`;
- `0x5000002A` — 20 authored references in 14 PBA files;
- `0x50000911` — one authored climate SelectionBar icon reference.

But the repository's `ivi_fs` LFS pointer blobs do not expose the `.ids` / `.res` payload bytes to the GitHub contents API. Also, the small AssetDB subset visible in this filesystem slice does not contain the three Fan package directories. Consequently, this pass cannot establish a direct mapping from any of the three 32-bit PBA FIDs to the package-local 128-bit semantic bitmap IDs.

## 4. Architecture and research implications

1. Keep the PBA FID namespace and package-local semantic bitmap IDs separate until a real registry/index join is found.
2. Keep the Fan package findings sourced to the separate package archive and source root; do not relabel them as contents of the `ivi_fs` AssetDB slice.
3. Treat the current repository tree as a provenance and coverage index, not as a substitute for LFS payload extraction.
4. The next viable resource-ID route is to recover the relevant AssetDB `.ids` / `.res` payloads from a source that already has their bytes, or locate a generated/global resource registry outside this limited `ivi_fs` AssetDB subset.
5. The SelectionBar selected-state conclusion is unchanged: 72 regular SelectionBar instances contain no authored alternate/selected icon parameter, and the base PBW does not wire button-level `eParam_Selected` into the regular icon child.

## Evidence boundary

**Confirmed:** recursive tree entry count, extension counts, AssetDB path coverage, visible icon package names, LFS pointer-sized blob metadata, and the separation between the committed `ivi_fs` slice and the independently available nested archive.

**Not confirmed:** any binary `.ids` / `.res` table content from this tree, global resource registry semantics, or a direct PBA FID → Fan package join.

## Next targets

- Inspect the non-LFS text/runtime configuration and loader paths around `Hmi8`, AssetDB and resource-manager setup to identify where package roots and resource indexes are registered.
- Compare the separate package archive's exact Fan `.ids` / `.res` metadata against any additional registry or manifest from the extracted source trees.
- Continue mapping the shared SelectionBar/MenuBar color provider and parent cursor/focus state without inventing a selected icon swap.
