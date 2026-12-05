# MGU22 HMI FID registry hunt — source audit checkpoint

**Checkpoint:** 2026-12-01  
**Branch:** `research/mgu22-resource-id-joins`  
**Scope:** locate the global registry behind PBA-authored 32-bit HMI resource IDs and avoid confusing it with other BMW identifier/resource systems.

## 1. Current repository audit

The tracked branch tree was inspected recursively (103 files). It contains:

- PBA/PBW structural parsers and climate-specific research notes;
- RAMSES `.res` / `.res.ids` hash-join and payload decoders;
- a button-bar-slider inventory manifest;
- Hmi8 applet/activity and native-service notes.

It does **not** currently contain a general HMI FID registry, TextDB catalogue, global icon catalogue, complete SWFK file inventory, or parser for a 32-bit PBA-FID namespace. Repository code search for `0x50000137`, `resource_fids`, `TextDB`, `ClimateAppletServices`, and `HAXN` did not surface a separate registry implementation. The exact FID joins already documented remain PBA-source observations, not registry resolution.

This is a statement about the inspected branch/repository contents, not proof that the original MGU22 filesystem lacks such a registry.

## 2. Important inventory correction

`research/oem_buttonbarslider_inventory.json` identifies itself as **metadata only** and points to an external source inventory:

`mgu22_filesystem/swfk_0000a6b1_007_023_004/file-inventory.json`

It records 14 buttonbarslider paths, sizes and SHA-256 values. It does not contain the raw resource bytes. Therefore this manifest alone cannot establish that the 14 files were extracted or decoded. Any decoded shader/geometry artifacts elsewhere in this repository must be supported by their own source/provenance record; they must not be attributed to this metadata manifest.

The extractor `tools/extract_mgu22_climate_payload.py` explicitly includes `buttonbarslider` as a path filter. That proves the filter correction is implemented, not that a particular source ZIP is currently available or that an extraction has been run successfully.

## 3. Identifier namespaces: keep the boundary strict

The climate work currently encounters at least these distinct systems:

1. **PBA/HMI 32-bit resource references** — examples `0x20033340`, `0x5000090E`, `0x50000A00`, `0x50000A01`, `0x50000137`.
2. **RAMSES resource sidecar IDs** — 128-bit hashes in `.res.ids`, joined to the main `.res` TOC using the verified byte-order rule.
3. **RAMSES TOC and payload indices** — `toc_index`, bitmap `data_index`, and effect `data_resource_index`; these are positions within different tables, not global IDs.
4. **HMI focus/subwidget IDs** — values passed to `eParam_InputSubWidgetFocusId` by slider button widgets; not vehicle commands.
5. **SOME/IP deployment IDs** — wire-level service/method/event/field identifiers; not yet joined to these PBA FIDs.
6. **RHMI/OAP resource and model identifiers** — a separate custom-app mechanism; do not assume its ImageDB/TextDB IDs are the native Climate Applet FIDs.

The prefix pattern of a 32-bit FID is not enough to prove a universal type registry or resource family.

## 4. External architecture cross-check: OAP/RHMI is not the native Climate Applet

The public `idrive7-apps` documentation describes the OAP custom-app route: apps use BMW's RHMI/widget templates, UI descriptions and runtime model updates. It also documents an OAP SOME/IP interface catalogue at `/etc/oap/someip/someip-interfaces.json`. This is useful for understanding OAP applications and vehicle data access, but it does not resolve native Climate Applet PBA/HAXN FIDs.

Source: https://github.com/cauliflowermossgrape/idrive7-apps/blob/main/README.md

The native climate evidence in this repository instead includes the applet registration XML at:

`mgu22_filesystem/ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml`

That XML registers `ClimateApplet`, `ClimateAppletServices`, `CClimateAppletVariantClient` and `CarClimatePublish`. It provides a concrete ivi-side entry point for further native-app research. It does not itself specify the global HMI resource registry path or the methods/fields of those plugin exports.

## 5. Search strategy updated

The next useful work is not another blind scan of the climate-only PBA payload. It is to recover and index the **ivi-side HMI applet/runtime files** and the **complete SWFK asset inventory** as separate sources, then correlate them:

### ivi-side
- Start from the confirmed `usr/lib/hmi/applet/car_climate.xml` registration.
- Identify the actual applet/plugin binaries referenced by that XML and their package manifests.
- Search those binaries and their adjacent HMI libraries for resource lookup/registration APIs, FID tables, text lookup functions, icon lookup functions and HAXN bundle resolution.
- Record exact source path, symbol/string/offset and firmware build for each finding.

### SWFK-side
- Use the full file inventory as a path catalogue only.
- Locate all files under the HMI applet, widgetasset, text/localization, icon/graphic and shared resource directories; do not filter only on the word `climate`.
- Prioritize manifests, resource catalogues, text packages and ID mapping files over additional isolated widget assets.
- Preserve the original path and hash for every extracted item.

### Correlation
- Search exact 32-bit FIDs in candidate registry/catalogue files.
- If the registry uses a different representation (decimal, little-endian bytes, packed protobuf fields), document and test that representation against multiple known PBA FIDs before accepting it.
- Join a FID to a text/icon payload only through a reproducible key or explicit lookup call. A matching filename or suggestive icon name is not sufficient.

## 6. Status of the five climate PBA IDs

| ID | PBA use | Registry result |
|---|---|---|
| `0x20033340` | `Text` | unresolved |
| `0x5000090E` | `IconLeft` | unresolved |
| `0x50000A00` | `IconBottom` | unresolved |
| `0x50000A01` | `IconTop` | unresolved |
| `0x50000137` | `IconRight`, `IconVentilation`, selection-bar `Icon` | reuse confirmed; artwork/semantic registry entry unresolved |

No new semantic mapping is claimed in this checkpoint.

## 7. Conclusion

The global registry has **not** yet been found in the files tracked by the current research branch. The strongest next lead is the native ivi HMI applet/plugin registration and its adjacent runtime libraries, while SWFK should be treated as the asset/content side. OAP/RHMI catalogues are useful comparative material but are not a substitute for the native Hmi8/PBA resource registry.
