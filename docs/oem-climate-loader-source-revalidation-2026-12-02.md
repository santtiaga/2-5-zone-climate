# MGU22 climate loader source revalidation — 2026-12-02

Date: 2026-12-02  
Branch: `research/mgu22-resource-id-joins`  
Scope: reuse the previously supplied MGU climate source archive to revalidate the applet registration XML against the LFS-backed full filesystem tree and re-check what is actually available for the next plugin-loader join.

## Source recovered from the existing conversation Library

The earlier user-supplied `MGU_climate_upload.zip` was found and materialized from the Library; no new upload was needed.

- Archive size: 1,702,131 bytes.
- Exact member: `MGU_climate_upload/e6b9fcdb7f/ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml`.
- Extracted XML size: 1,404 bytes.
- SHA-256: `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171`.

This SHA-256 exactly matches the LFS object recorded for
`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml`.
The original applet XML is therefore independently revalidated against the full-filesystem repository object, rather than inferred from the previous text report.

## Confirmed climate applet registrations

All five entries use AppletId `0x00000205`:

| Exported symbol | Implemented interface | DebugIdentifier | autostartDelay |
|---|---|---|---:|
| `ClimateAppletServices` | `hmiplugin::IHmiPluginBundle` | `car::climate::ClimatePluginBundle` | 0 |
| `ClimateApplet` | `IApplet` | `car::climate::ClimateApplet` | default |
| `CClimateAppletVariantClient` | `IHmiAppVariantClient` | `car::climate::CClimateAppletVariantClient` | 0 |
| `CarClimatePublish` | `IAppletPublish` | `car::climate::CClimatePublish` | default |
| `CAppletDeveloperSidPublish205` | `IAppletPublish` | `CAppletDeveloperSidPublish` | default |

The XML is consistent with the previously preserved decoded report and with the Hmi8 string-scan result, which found all five exported symbol names and the bundle namespace in Hmi8 (BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`).

## Related package evidence in the same source archive

The archive also contains the installed package metadata and binaries for:

- `libde.bmw.infotainment.climate.proxy.someip`
- `libde.bmw.infotainment.climate.climatemaster.proxy.someip`

Both package control records identify version
`1:54.1.1+gitr104+f110949-r0.1`, architecture `cortexa76-cortexa55`, OE `iuk-interfaces`, and the same CommonAPI / CommonAPI-SOME/IP / vsomeip runtime dependency family. Their package file lists install versioned shared objects under `/usr/lib`.

This supports the distinction between the **HMI applet registration layer** and the **generated climate SOME/IP proxy libraries**. It does not show that either proxy library implements the five HMI plugin exports.

## LFS boundary and what remains unresolved

The full filesystem repository contains the sibling `plugins.txt` object at:

`MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/applet/plugins.txt`

Its recorded LFS identity remains:

- Git blob: `90294e23621ed5ff36ce6ba2c46cdd37ce8671f3`
- LFS SHA-256: `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`
- Payload size: 1,909 bytes.

The existing climate ZIP does **not** contain `plugins.txt`; it contains `car_climate.xml` and the climate proxy package payloads. The repository connector and raw GitHub URL return the LFS pointer, not the 1,909-byte payload. Do not treat the pointer text as the manifest, and do not invent a plugin-to-library mapping.

## Next investigation

1. Reuse the full MGU22 filesystem source / its Git-LFS checkout route to read the 1,909-byte `plugins.txt` payload.
2. Parse its exact syntax and map its entries to the five exports in `car_climate.xml`.
3. Check whether the mapping names Hmi8 directly, a generic HMI plugin bundle, or a separately named library.
4. Only then join the plugin loader mapping to Hmi8's `ClimateApplet::onInitialize()` / `ClimateProvider` constructor path.

The five applet registrations and the ClimateMaster proxy package are confirmed. The exact `plugins.txt` mapping and implementation-library ownership remain open.
