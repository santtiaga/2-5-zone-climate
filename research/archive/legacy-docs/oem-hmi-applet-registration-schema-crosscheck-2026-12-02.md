# HMI applet registration schema cross-check — 2026-12-02

## Scope and method

Performed a second structural pass over the recovered `mgu22-applet-descriptor-recovery` artifact (all 99 XML descriptors). Parsed each XML file and compared `exportedSymbolName`, `implementedInterface`, `MetaInformation` keys, `DebugIdentifier` and `AppletId` across the full corpus. This is descriptor-level evidence only; it does not inspect ELF symbol tables or loader runtime behavior.

## Corpus-level results

- 99 XML descriptors parsed.
- 401 plugin registrations.
- All 401 `exportedSymbolName` values are unique across the corpus.
- Interface totals: 99 `hmiplugin::IHmiPluginBundle`, 94 `IApplet`, 78 `IHmiAppVariantClient`, and 130 `IAppletPublish`.
- 95 distinct AppletId values occur in the corpus. No AppletId value is shared by two different descriptor files. Four descriptors have no AppletId metadata.
- The `Bundle path` values are unique across the 99 descriptors.

## Important schema distinction: exported symbol vs DebugIdentifier

The full-corpus comparison finds that `DebugIdentifier` is not a unique registration key. In particular, the exact value `CAppletDeveloperSidPublish` is reused by 75 descriptor files, including `car_climate.xml`. The corresponding `exportedSymbolName` values are distinct (for climate: `CAppletDeveloperSidPublish205`; for other applets, the export is applet-specific).

This yields a practical loader-analysis rule:

- Use `exportedSymbolName` as the primary descriptor-side key when tracing the loader's plugin resolution.
- Treat `implementedInterface` as the required interface contract.
- Treat `DebugIdentifier` as diagnostic/logging metadata, not as a globally unique class or DSO key.
- Treat `AppletId` as applet grouping/identity metadata; it does not identify a library.

The result also explains why searching for the generic DebugIdentifier string alone cannot reliably identify the owning implementation image.

## Climate descriptor in corpus context

The five climate exports remain:

| Exported symbol | Interface | DebugIdentifier | AppletId |
|---|---|---|---|
| `ClimateAppletServices` | `hmiplugin::IHmiPluginBundle` | `car::climate::ClimatePluginBundle` | `0x00000205` |
| `ClimateApplet` | `IApplet` | `car::climate::ClimateApplet` | `0x00000205` |
| `CClimateAppletVariantClient` | `IHmiAppVariantClient` | `car::climate::CClimateAppletVariantClient` | `0x00000205` |
| `CarClimatePublish` | `IAppletPublish` | `car::climate::CClimatePublish` | `0x00000205` |
| `CAppletDeveloperSidPublish205` | `IAppletPublish` | `CAppletDeveloperSidPublish` | `0x00000205` |

All five climate export names are unique in the 401-entry descriptor corpus. The last row uses the globally reused diagnostic identifier but a unique exported symbol.

## Consequence for the next binary pass

The Hmi8 dynamic-symbol/relocation scan should key on the five exact `exportedSymbolName` strings, not the DebugIdentifier values. For the generic developer-SID publisher, a hit on `CAppletDeveloperSidPublish` is insufficient: the loader-facing export to test is `CAppletDeveloperSidPublish205`.

This narrows the Hmi8 binary search and prevents false joins between similarly named applet registrations. It still does not establish that the exports are dynamic symbols of Hmi8 or identify their owning DSO.

## Research summary

The descriptor corpus has a globally unique 401-name export namespace, while DebugIdentifier is demonstrably reused. The next ELF analysis must therefore join by exact exported symbol name and required interface, then validate the resulting owner through symbol visibility, relocation and loader evidence.
