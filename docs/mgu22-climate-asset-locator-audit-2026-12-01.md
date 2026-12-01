# MGU22 Climate asset locator audit — 2026-12-01

## Purpose

Record the physical filesystem locations found while tracing the Hmi8 Climate Applet's HAXN identifiers into the extracted MGU22 filesystem. This audit deliberately separates a path/name match from a decoded manifest/resource join.

## Confirmed filesystem placement

The extracted ivi filesystem contains the HMI applet registry directory:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/applet/`

Its directory listing includes:

- `car_climate.xml`
- `car_seat.xml`
- `car_core.xml`
- `hmidummyapps.xml`
- the other applet registry XML files.

The same ivi filesystem contains the HMI runtime executable at:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/bin/Hmi8`

and the HMI library subtree at:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/`

This places the Climate Applet registration metadata in the ivi software partition, rather than in the generic root filesystem or the OAP app collection.

## LFS access status

The GitHub Contents API and raw.githubusercontent.com return Git LFS pointer text for these files, but a focused GitHub Actions workflow now hydrates the selected objects with `git lfs pull` and publishes an inspection artifact.

- Workflow: `.github/workflows/mgu22-climate-resource-export.yml`
- Latest successful source export: https://github.com/santtiaga/2-5-zone-climate/actions/runs/46731684047
- Artifact name: `mgu22-climate-source-assets`

Observed pointer for `car_climate.xml`:

- LFS object SHA-256: `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171`
- payload size: 1,404 bytes
- Git blob SHA: `859c01e75cb1a3b0d516c9f26a68cbee60145813`

Observed pointer for `plugins.txt`:

- LFS object SHA-256: `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`
- payload size: 1,909 bytes
- Git blob SHA: `90294e23621ed5ff36ce6ba2c46cdd37ce8671f3`

The LFS payload-access blocker is therefore resolved for the focused climate source set. The manifest has been decoded and its five plugin registrations and AppletId 0x00000205 are recorded in `docs/mgu22-climate-oem-asset-decoding-2026-12-01.md`. The 28 HAXN resource identifiers are available as PBA files; their complete 32-bit FID-to-AssetDB joins remain a separate unresolved task.

## Relation to the Hmi8 resource list

The Hmi8 reverse-engineering report records 28 strings under `applet/car_climate/` returned by `ClimateApplet::getAppletXmlFiles()`. Those are resource/bundle identifiers, not proven filenames.

The newly confirmed filesystem path gives the next resolver anchor:

1. Decode `/usr/lib/hmi/applet/car_climate.xml`.
2. Identify the applet's declared resource package roots, plugin dependencies, and bundle search paths.
3. Search those exact roots for the HAXN identifiers, manifests, PBA roots and PBW dependencies.
4. Follow the production main PBA and its children to the bitmap/effect package IDs.
5. Keep all FID, .res.ids hash, RAMSES TOC, payload-index and SOME/IP namespaces separate.

## Search boundaries

The extracted tree also contains distinct filesystem roots:

- `MGU22_filesystem/extracted/ROOT_rootfs`
- `MGU22_filesystem/extracted/ivi_fs`
- `MGU22_filesystem/extracted/oap_fs`
- `MGU22_filesystem/extracted/ext_fs`
- per-vehicle SWFK package directories.

Do not merge these roots when searching for resource registries. The applet registry is in `ivi_fs`; vehicle- and language-specific resource packages may be resolved through other roots, but that relationship must be demonstrated by the decoded manifest/configuration rather than assumed.

## Evidence status

- **Source-confirmed:** applet registry directory and `car_climate.xml` entry exist in the ivi filesystem; Hmi8 executable and HMI library paths exist; exact LFS pointer hashes/sizes are observable.
- **Not yet confirmed:** manifest XML contents; mapping from `car_climate.xml` to the 28 HAXN resource identifiers; exact physical package containing the production climate PBA; global text/icon FID registry location.
- **Blocking dependency:** read access to the actual Git LFS payload bytes for the manifest and the relevant HMI resource bundles.
