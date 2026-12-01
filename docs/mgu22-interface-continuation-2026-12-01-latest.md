# MGU22 research continuation checkpoint — 2026-12-01 (latest)

Branch: `research/mgu22-resource-id-joins`  
Parent branch HEAD before this checkpoint: `f5f8527d45c752f567ebfb72b2fc38410f2de8f3`

## Work completed in this continuation

1. Updated the root `README.md` with the current MGU22 native climate research state, explicit confirmed/unresolved boundaries, references to the research documents, and the next investigation priority.
2. Added [Hmi8 ClimateProvider and filesystem cross-check](oem-climate-hmi8-provider-filesystem-crosscheck-2026-12-01.md).
3. Added [HMI applet loader inventory and LFS retrieval boundary](oem-hmi-applet-loader-inventory-2026-12-01.md).
4. Updated `MGU22_filesystem/README.md` with the climate applet paths, LFS object limitations and research links.
5. Confirmed the branch before the filesystem README update was at `3a7af87e7a12d0c4034455853c4cca83afc82d38`; filesystem README update committed as `f5f8527d45c752f567ebfb72b2fc38410f2de8f3`.
6. Updated the root README link to this latest checkpoint in commit `16e9eacd1fefc3cc67d4004ea20b7555aeb36c55`.

## New confirmed observations

- The recursive filesystem tree contains 99 XML descriptors under `ivi_fs/rootfs/usr/lib/hmi/applet/`, including 36 `car_*.xml` descriptors.
- The same directory contains `plugins.txt`; its Git LFS payload is 1,909 bytes.
- The Hmi8 executable is represented by a 276,330,896-byte LFS object.
- The `car_climate.xml` LFS payload is 1,404 bytes and its object SHA-256 matches the hash recorded from the earlier user-supplied climate archive.
- GitHub's file API returns LFS pointers for Hmi8, `plugins.txt`, and `car_climate.xml`; it does not expose their underlying payloads in this workflow.
- No separately named ClimateApplet/CarClimatePublish shared object was identified by the filename/path audit. This does not prove that the implementation is absent; HMI plugin code may be statically linked into Hmi8 or live in a generically named library.
- The earlier Hmi8 report establishes that `ClimateApplet::onInitialize()` constructs and stores a `ClimateProvider`, and that the provider obtains `IDevCarClimateMaster`. The constructor's internal call/subscription graph remains unresolved.

## Do not regress these evidence distinctions

- PBA resource IDs, HMI focus IDs, RAMSES sidecar IDs, SOME/IP deployment objects and SOME/IP wire IDs are separate namespaces.
- ClimateMenu `Value` is not yet proven to mean fan speed or AirBlowLevel.
- Generated ClimateMaster deployment objects reside in runtime-initialized `.bss`; their ELF virtual addresses or zero-filled on-disk bytes are not numeric service/method/event IDs.
- The 28 HAXN resource identifiers are not automatically literal XML/PBA filenames.
- A Git LFS pointer is not the underlying binary. Record object hash and size, but do not claim that the payload was inspected.

## Next actions (priority order)

1. Retrieve the LFS payload for `ivi_fs/rootfs/usr/lib/hmi/applet/plugins.txt` (1,909 bytes) in an environment with Git LFS access. Parse plugin/library registration and resolve the class names from `car_climate.xml`.
2. Retrieve the exact `car_climate.xml` payload and compare its full plugin registrations with the already recorded analysis.
3. Recover the Hmi8 disassembly for `ClimateProvider::ClimateProvider()` at build-specific address range `0x7c660e4..0x7c66ec0`. Trace service bind, plugin acquisition, proxy construction/access, subscriptions and callback registration.
4. Follow one status/request pair end-to-end (AirBlowLevel is a candidate; temperature is another) from provider callback through the HMI widget parameter. Do not infer the ClimateMenu `Value` mapping without a direct join.
5. Update this checkpoint and add a dated research summary for every subsequent investigation pass.

## Additional investigation pass — Hmi8 ELF identity and plugin registration

Added `docs/oem-hmi8-elf-identity-and-climate-plugin-registration-2026-12-01.md` and updated the root README.

New evidence cross-checked from the saved source artifacts:
- Hmi8 is an AArch64 ELF shared object with BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`.
- ClimateMaster proxy is an AArch64 ELF shared object with BuildID `cb5e96d5839380e34f17f1427f65b2d46b73cd72`.
- The applet registration report lists five plugin entries, all AppletId `0x00000205`: `ClimateAppletServices`, `ClimateApplet`, `CClimateAppletVariantClient`, `CarClimatePublish`, and `CAppletDeveloperSidPublish205`.
- The ELF string scan of 3,087 ELF files reports all five names plus `ClimatePluginBundle`, `car::climate::`, `car_climate`, `ClimateMaster` and `ClimateMenu` inside Hmi8.
- The ClimateMaster proxy scan separately finds `ClimateMaster`, `airBlowLevel` and `temperatureAbsolute`.

Interpretation: registration names present in Hmi8 strings strongly associate the climate plugin bundle with this Hmi8 build, but do not prove dynamic symbol exports, instantiation, relocation targets or implementation location. The earlier constructor disassembly addresses have not yet been independently tied to this exact BuildID.

The research note records the exact registration interfaces and the next required checks: recover the matching Hmi8 payload, inspect dynamic symbols/relocations, validate the constructor against the same BuildID, and retrieve the 1,909-byte `plugins.txt` LFS object. Three saved climate-focused research ZIPs were also inspected (118, 413 and 18 entries); none contains Hmi8, plugins.txt, ClimateProvider, or SOME/IP deployment metadata, confirming these archives cover visual resources rather than the native loader/binary layer.

## Repository state

All research changes from this continuation were made on `research/mgu22-resource-id-joins`. The app's primary development branch was not changed. The branch HEAD before the Hmi8 identity note was `f156dd6c05bcbafbb62056883dbc5d64217dbab5`; the Hmi8 identity note was committed as `0bb4130b70874375868ad6aee76e59be5b28459e`, and the README update as `ea98b58fb61e2ed8346a68aee5ca500d9d01d849`. Verify the branch ref after this checkpoint update.


## Source revalidation pass — 2026-12-02

Reused the existing Library source archive `MGU_climate_upload.zip`; no new user upload was required.

- Extracted the exact `ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml` member (1,404 bytes).
- Computed SHA-256 `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171`, which exactly matches the LFS object identity recorded for the full filesystem tree.
- Revalidated all five plugin exports and their interfaces / DebugIdentifiers for AppletId `0x00000205`.
- Reconfirmed that the same archive contains the climate and ClimateMaster SOME/IP proxy package metadata and binaries. Both package control records identify version `1:54.1.1+gitr104+f110949-r0.1`, architecture `cortexa76-cortexa55`, OE `iuk-interfaces`, and the CommonAPI / CommonAPI-SOME/IP / vsomeip dependency family.
- The archive does not contain `plugins.txt`. Its LFS pointer in the full repository identifies the real manifest as 1,909 bytes with SHA-256 `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`. GitHub connector/raw access still returns only the LFS pointer.

New report: `docs/oem-climate-loader-source-revalidation-2026-12-02.md`.

**Interpretation:** the climate applet XML is now independently byte-for-byte identity-checked against the full filesystem LFS object. The five exports and their interfaces are confirmed. The plugin-to-library mapping in `plugins.txt` remains unresolved; do not infer it from the Hmi8 strings or from the separate SOME/IP proxy packages.

Next step remains to use the original full MGU22 filesystem / Git-LFS checkout route to read the actual 1,909-byte `plugins.txt`, then resolve each export to its owning loaded image.


## HMI manifest and descriptor recovery — 2026-12-02

A temporary targeted GitHub Actions workflow recovered the actual LFS payload for `ivi_fs/rootfs/usr/lib/hmi/applet/plugins.txt` and all 99 XML descriptors without hydrating the full filesystem. Workflow run: [46748901377](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46748901377); artifact `mgu22-applet-descriptor-recovery`, SHA-256 `2920a02cef5353a303718a134bc3ad07e024a5c02905947fabf09ddd26a30195`.

- `plugins.txt`: 1,909 bytes; SHA-256 `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`.
- It is an ordered list of 99 unique XML filenames, including 36 `car_*.xml` entries; `car_climate.xml` is entry 43. It is not a DSO mapping.
- All 99 XML descriptors parse successfully: 401 plugin registrations, 809 MetaInformation entries, interface totals `IHmiPluginBundle=99`, `IApplet=94`, `IHmiAppVariantClient=78`, `IAppletPublish=130`.
- The descriptor schema has no binary/library/module/ELF path attributes. The five climate exports and AppletId `0x00000205` remain confirmed, but the owning ELF image is still unresolved.

New report: `docs/oem-hmi-applet-manifest-and-descriptor-recovery-2026-12-02.md`.

Next step: use the exact Hmi8 and other relevant ELF payloads to inspect dynamic symbol tables, visibility/versioning, relocations and loader resolution logic; do not infer DSO ownership from the XML list or from the separate SOME/IP proxy libraries.
