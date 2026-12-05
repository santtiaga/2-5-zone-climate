# Hmi8 ELF identity and climate plugin registration cross-reference

Date: 2026-12-01  
Branch: `research/mgu22-resource-id-joins`  
Scope: cross-check the preserved full-filesystem ELF inventory and climate decoded report against the Hmi8 string-scan output. This is static inventory/string evidence; no new Hmi8 disassembly was performed in this pass.

## Research summary

The saved filesystem inventory identifies the actual Hmi8 module as an ARM64 ELF shared object with BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`. The same inventory identifies the ClimateMaster CommonAPI/SOME/IP proxy library with BuildID `cb5e96d5839380e34f17f1427f65b2d46b73cd72`.

The preserved climate decode report contains the full applet registration block for AppletId `0x00000205`. The separate ELF string-scan report finds the exported-symbol names, debug namespace and climate identifiers from that registration inside Hmi8. This cross-reference materially strengthens the association between the climate applet registration and Hmi8, but strings alone do not prove that every implementation is compiled into Hmi8 or that the strings are exported dynamic symbols.

## Exact binary identities from the filesystem inventory

| Object | Path in extracted filesystem | ELF type / architecture | BuildID |
|---|---|---|---|
| Hmi8 | `ivi_fs/rootfs/usr/bin/Hmi8` | ELF64 shared object, AArch64 | `2291e169427659d4b5a6abd196f0f10cc54985f1` |
| ClimateMaster proxy | `ROOT_rootfs/usr/lib/libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1` | ELF64 shared object, AArch64 | `cb5e96d5839380e34f17f1427f65b2d46b73cd72` |
| CommonAPI runtime | `ROOT_rootfs/usr/lib/libCommonAPI.so.3.2.3` | ELF64 shared object, AArch64 | `9bc421c5ba53a63ed636eda986708a3bd23cb908` |

The inventory describes Hmi8 as stripped. The Hmi8 entry is not a PIE executable but an ELF shared object. Do not describe it as a conventional standalone executable when documenting ELF type.

## Applet plugin registration recovered from the decoded climate report

The decoded `car_climate.xml` report lists five plugin registrations, all with AppletId `0x00000205`:

| exportedSymbolName | implementedInterface | DebugIdentifier | autostartDelay |
|---|---|---|---|
| `ClimateAppletServices` | `hmiplugin::IHmiPluginBundle` | `car::climate::ClimatePluginBundle` | `0` |
| `ClimateApplet` | `IApplet` | `car::climate::ClimateApplet` | not specified |
| `CClimateAppletVariantClient` | `IHmiAppVariantClient` | `car::climate::CClimateAppletVariantClient` | `0` |
| `CarClimatePublish` | `IAppletPublish` | `car::climate::CClimatePublish` | not specified |
| `CAppletDeveloperSidPublish205` | `IAppletPublish` | `CAppletDeveloperSidPublish` | not specified |

The same XML report records the plugin interfaces and DebugIdentifier values. This is registration metadata, not proof of the physical library filename or class implementation location.

## Hmi8 string-scan cross-reference

The preserved ELF scan examined 3,087 ELF files. It reports these strings in the Hmi8 ELF:

- `ClimateAppletServices`
- `ClimateApplet`
- `CClimateAppletVariantClient`
- `CarClimatePublish`
- `CAppletDeveloperSidPublish205`
- `ClimatePluginBundle`
- `car::climate::`
- `car_climate`
- `ClimateMaster`
- `ClimateMenu`

The ClimateMaster proxy ELF scan separately reports the strings `ClimateMaster`, `airBlowLevel` and `temperatureAbsolute`. These are consistent with the previously analyzed proxy symbol/API inventory.

### What this proves

- The filesystem inventory identifies a specific Hmi8 ELF build and a specific ClimateMaster proxy ELF build.
- The climate registration names are present as strings in that Hmi8 build.
- The Hmi8 module and ClimateMaster proxy are both AArch64 ELF shared objects from the same collected software filesystem set.
- The climate applet registration uses AppletId `0x00000205` for all five listed plugin registrations.

### What this does not prove

- A string occurrence is not the same as a dynamic symbol export, relocation, constructor call or instantiated plugin object.
- The scan does not prove all five plugins are implemented in Hmi8; it only proves their names occur in Hmi8's string table/data.
- The scan does not reveal the loader's plugin-to-library mapping or the contents of `plugins.txt`.
- It does not prove the disassembly addresses previously reported for `ClimateProvider::ClimateProvider()` belong to this exact BuildID. The disassembly report must be tied to the same binary by hash/BuildID before address-level conclusions are considered reproducible.
- The proxy strings alone do not establish which events Hmi8 subscribes to.

## Available research-archive coverage check

Three saved climate-focused ZIP artifacts in the user's Library were materialized and their central directories inspected:

| Archive | ZIP entries | Total uncompressed bytes | Relevant Hmi8/plugin/deployment filenames |
|---|---:|---:|---|
| `BMW_MGU22_ID8_Climate_Resource_Research_2026-12-01.zip` | 118 | 5,028,722 | none found |
| `mgu22_climate_payload.zip` | 413 | 15,521,198 | none found |
| `id8_climatecontrol_oem.zip` | 18 | 114,673 | none found |

These are climate UI/resource research packages, not copies of the complete IVI executable filesystem. Their contents are useful for PBA/PBW, RAMSES scene, mesh, bitmap and shader work, but they do not supply the Hmi8 ELF or the plugin-loader manifest. The filename scan was scoped to entries containing `hmi8`, `plugin`, `climateprovider`, `climateapplet`, `someip`, `climatemaster`, `car_climate.xml`, `fidl` or `fdepl`; no such entries were present in those three archives. This is a filename inventory result, not a byte-level scan of every archive member.

## Important correction to investigation strategy

The earlier broad filename search for a separately named climate plugin shared object is insufficient. Since all five registration names occur inside Hmi8, the next investigation should first verify whether Hmi8's dynamic symbol table, relocation table or constructor graph contains these symbols/references. A plugin implementation may be statically linked into Hmi8, exported from it, or loaded through another module; the string scan alone cannot distinguish these possibilities.

## Next actions

1. Recover the exact Hmi8 ELF payload corresponding to BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`.
2. Run `readelf -Ws`, `readelf -rW`, `readelf -d` and targeted AArch64 disassembly around the previously reported `ClimateProvider::ClimateProvider()` address range. Preserve the tool output and the ELF SHA-256/BuildID.
3. Recover `plugins.txt` (LFS object SHA-256 `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`, 1,909 bytes) and parse loader mappings.
4. Compare the five registration names against Hmi8 dynamic symbols and relocations; classify each as exported, locally referenced, string-only, or unresolved.
5. Tie the ClimateProvider constructor to the exact Hmi8 BuildID before tracing its CommonAPI/SOME/IP proxy calls.
6. Continue from one end-to-end status path only after the constructor/proxy wiring is established.

## Source artifacts used

- Saved `mgu_file_inventory.txt`: Hmi8 and proxy ELF type/BuildID entries.
- Saved `mgu_elf_string_scan.txt`: 3,087-ELF scan summary and climate string hits.
- Saved `mgu22_climate_decoded_report.txt`: applet registration block and decoded climate resources.
- Existing research documents on Hmi8 applet lifecycle and ClimateMaster proxy symbols.

## Research summary for continuation

This pass ties the climate applet registration metadata to strings in a specifically identified Hmi8 ELF build, and records the exact BuildIDs of Hmi8 and the ClimateMaster proxy. The next decisive step is symbol/relocation/disassembly analysis against that exact Hmi8 binary. The small `plugins.txt` LFS object remains a separate high-value loader artifact; its contents have not yet been recovered.
