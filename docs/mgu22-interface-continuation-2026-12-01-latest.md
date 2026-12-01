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
