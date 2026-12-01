# MGU22 HMI applet manifest and descriptor recovery — 2026-12-02

## Recovery method

The full MGU22 filesystem was already tracked on `research/mgu22-resource-id-joins` using Git LFS. The GitHub file API exposed only the pointer for `plugins.txt`, so a temporary GitHub Actions workflow was added to this research branch. It checked out the branch without bulk LFS hydration, fetched only the required applet descriptor path pattern, verified the manifest's expected SHA-256, and uploaded the recovered files as a short-lived Actions artifact.

- Recovery workflow commit: `8911c2159bb3ac7a4787e7dbff9a32b7782cb0f2`
- Workflow run: [46748901377](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46748901377)
- Artifact: `mgu22-applet-descriptor-recovery` (49,492 bytes; expires 2026-12-04)
- Artifact SHA-256: `2920a02cef5353a303718a134bc3ad07e024a5c02905947fabf09ddd26a30195`
- Source branch/ref: `refs/heads/research/mgu22-resource-id-joins`
- Source commit: `8911c2159bb3ac7a4787e7dbff9a32b7782cb0f2`

The manifest payload was recovered and verified:
- Path: `ivi_fs/rootfs/usr/lib/hmi/applet/plugins.txt`
- Size: 1,909 bytes
- SHA-256: `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e`

The artifact also contains all 99 XML descriptors from `ivi_fs/rootfs/usr/lib/hmi/applet/`. The workflow used `lfs: false` and an explicit LFS include filter; it did not download the full multi-gigabyte filesystem. A first experimental run with `lfs: true` was superseded by this targeted run; only the targeted run produced the descriptor artifact.

## What plugins.txt actually is

The recovered 1,909-byte file is a plain ordered index of XML descriptor filenames. It contains:
- 99 non-empty entries;
- 99 unique filenames;
- 36 entries beginning with `car_`;
- `car_climate.xml` at position 43 (1-based).

It is **not** a plugin-to-shared-library mapping. It contains no library filename, ELF path, module path, or `.so` reference. This corrects the earlier working assumption that parsing `plugins.txt` itself would directly resolve the five climate exports to their owning shared object.

## Descriptor corpus analysis

All 99 indexed XML descriptors were recovered and parsed successfully.

Corpus totals:
- 99 `<Bundle>` roots, each with a distinct `path` attribute;
- 401 `<Plugin>` registrations;
- 809 `<MetaInformation>` entries;
- plugin interface distribution:
  - `hmiplugin::IHmiPluginBundle`: 99
  - `IApplet`: 94
  - `IHmiAppVariantClient`: 78
  - `IAppletPublish`: 130

The registration schema is consistent: each `Plugin` declares `exportedSymbolName`, `implementedInterface`, and `version`, optionally `autostartDelay`; metadata is represented as `MetaInformation key/value`. Across the corpus there are no attributes naming a library, binary, module, or ELF file. Thus the XML corpus identifies registration contracts and bundle groupings, not the physical DSO that supplies each export.

## Climate descriptor, now in corpus context

The manifest includes `car_climate.xml` and its recovered descriptor contains five registrations, all with AppletId `0x00000205`:

| Exported symbol | Interface | DebugIdentifier |
|---|---|---|
| `ClimateAppletServices` | `hmiplugin::IHmiPluginBundle` | `car::climate::ClimatePluginBundle` |
| `ClimateApplet` | `IApplet` | `car::climate::ClimateApplet` |
| `CClimateAppletVariantClient` | `IHmiAppVariantClient` | `car::climate::CClimateAppletVariantClient` |
| `CarClimatePublish` | `IAppletPublish` | `car::climate::CClimatePublish` |
| `CAppletDeveloperSidPublish205` | `IAppletPublish` | `CAppletDeveloperSidPublish` |

This matches the earlier independently recovered `car_climate.xml` payload from `MGU_climate_upload.zip`; the full filesystem LFS identity for that XML is SHA-256 `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171`.

## Consequence for the loader investigation

The XML manifest/index layer is now complete. The remaining question is the binary registration/lookup layer:

1. Identify which loaded ELF images export the five climate symbol names (dynamic symbols, symbol versions, visibility and relocations).
2. Compare those exports with the exact Hmi8 BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`.
3. Trace the loader's XML `exportedSymbolName` resolution path and determine whether registrations are resolved through `dlopen/dlsym`, a generated plugin registry, or a statically linked Hmi8 registration table.
4. Separately trace `ClimateProvider` construction and `IDevCarClimateMaster` acquisition; do not conflate the HMI plugin exports with the ClimateMaster SOME/IP proxy package.

The presence of the climate names in Hmi8's saved ELF string scan remains supporting evidence, not proof of exported dynamic symbols or of implementation ownership. The SOME/IP climate proxy DSOs remain separate runtime dependencies and must not be assigned as the owners of the HMI plugin exports without symbol/relocation evidence.

## Reproducibility and evidence files

The Actions artifact contained:
- `plugins.txt` (verified original bytes);
- `applet-xml/*.xml` (99 XML descriptors);
- `RECOVERY-METADATA.txt`;
- `SHA256SUMS`.

No source filesystem file was edited or replaced by the recovery workflow. The only repository changes for the recovery were the temporary workflow and this research documentation.
