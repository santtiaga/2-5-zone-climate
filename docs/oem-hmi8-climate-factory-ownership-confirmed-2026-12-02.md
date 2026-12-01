# Hmi8 climate factory ownership confirmed — 2026-12-02

## Source identity

The focused GitHub Actions workflow recovered the exact Hmi8 LFS object and verified it against the repository pointer:

- File: `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/bin/Hmi8`
- Size: 276,330,896 bytes
- SHA-256: `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`
- BuildID: `2291e169427659d4b5a6abd196f0f10cc54985f1`
- ELF64, little-endian, AArch64, DYN / PIE.

The artifact came from Actions run `46749735339` (job `inspect-hmi8`, success). The ZIP contained full dynamic symbol and relocation listings, ELF metadata and targeted climate string/symbol extracts.

## Main finding: all five climate descriptor exports have Hmi8 factory entry points

The XML descriptor's `exportedSymbolName` maps to a factory entry point named `createFunction<exportedSymbolName>`, accompanied by a destroy function and a global registration-structure object. All five are present as defined GLOBAL symbols in Hmi8's dynamic symbol table:

| Descriptor export | Hmi8 factory symbol | Address | Size | Registration object |
|---|---|---:|---:|---|
| `ClimateAppletServices` | `_Z35createFunctionClimateAppletServicesPPvS0_S0_` | `0x7bbc420` | 136 | `ClimateAppletServicesStruct` at `0x107029f0` |
| `ClimateApplet` | `_Z27createFunctionClimateAppletPPvS0_S0_` | `0x7bbc4a8` | 108 | `ClimateAppletStruct` at `0x107029d8` |
| `CClimateAppletVariantClient` | `_Z41createFunctionCClimateAppletVariantClientPPvS0_S0_` | `0x7c44360` | 96 | `CClimateAppletVariantClientStruct` at `0x10703758` |
| `CarClimatePublish` | `_Z31createFunctionCarClimatePublishPPvS0_S0_` | `0x7c4c400` | 88 | `CarClimatePublishStruct` at `0x10703800` |
| `CAppletDeveloperSidPublish205` | `_Z43createFunctionCAppletDeveloperSidPublish205PPvS0_S0_` | `0x7c5b8c0` | 88 | `CAppletDeveloperSidPublish205Struct` at `0x107039f8` |

Matching destroy functions are also defined in Hmi8:

- `_Z36destroyFunctionClimateAppletServicesPv` at `0x7bbc520`
- `_Z28destroyFunctionClimateAppletPv` at `0x7bbc56c`
- `_Z42destroyFunctionCClimateAppletVariantClientPv` at `0x7c44340`
- `_Z32destroyFunctionCarClimatePublishPv` at `0x7c4c460`
- `_Z44destroyFunctionCAppletDeveloperSidPublish205Pv` at `0x7c5b92c`

This is materially stronger than a string match: the ELF dynamic symbol table identifies defined GLOBAL factory functions and corresponding GLOBAL registration objects. The climate applet classes themselves are also defined in Hmi8, including `car::climate::ClimateApplet`, `car::climate::CClimateAppletVariantClient`, `car::climate::ClimateProvider`, `car::climate::DevClimateMaster` and their vtables/typeinfo.

## Provider evidence

The dynamic symbol table defines:

- `car::climate::ClimateProvider::ClimateProvider()` at `0x7c660e4`, size 3548 bytes.
- The second constructor entry `ClimateProvider::ClimateProvider()` at `0x7c66ec0`, size 3500 bytes.
- `car::climate::DevClimate` constructors taking `IDevCarClimateMaster*` and `THmiPluginUsage<IDevCarClimateMaster>`.
- `car::climate::IDevCarClimateMaster` interface typeinfo and plugin wrapper/registration types.
- `ACTIONURI_CAR_CLIMATE` as a defined GLOBAL object.

This confirms that Hmi8 contains the climate provider implementation and the plugin-facing master interface glue. It does not yet prove the exact runtime service-binding sequence or callback behavior.

## What this disproves / what remains open

**Disproved:** the working theory that the five descriptor exports are implemented only in an external climate DSO. Hmi8 itself defines all five corresponding factories and registration objects.

**Not yet established:** whether the climate service backend is provided by an external SOME/IP proxy library at runtime, how the provider obtains/binds that proxy, which methods/subscriptions are used, and the end-to-end mapping from a status callback to the PBA-facing parameter.

The relocation listing contained no literal hits for the five descriptor export names. That is not evidence against the factory definitions: their functions and registration objects are already directly visible as defined dynamic symbols. The next step is to inspect the factory/registration object contents and static initialization/disassembly rather than rely on string grep of the relocation table.

## Disassembly follow-up

The first analysis runner did not have `llvm-objdump`, so its constructor disassembly output explicitly records that no disassembly was produced. A second workflow revision installs LLVM and targets the provider constructor and all five factory ranges. Its run/artifact must be checked before using disassembly as evidence.

## Next steps

1. Inspect factory function disassembly to determine which concrete C++ types each descriptor factory constructs.
2. Inspect each `*Struct` object and references from Hmi plugin registration tables / static initializers.
3. Disassemble `ClimateProvider` constructor and destructor; identify service acquisition, proxy binding, availability handling, polling timers and subscriptions.
4. Trace `DevClimateMaster` request and status methods into generated CommonAPI ClimateMaster proxy calls.
5. Join the service method/status names to the recovered generated CommonAPI headers, FIDL/FDEPL, deployment and PBA data.
6. Record one complete UI control path and one status-return path with symbol/address evidence.

## Research summary

The exact Hmi8 binary is verified, and all five climate applet descriptor exports are backed by defined Hmi8 factory functions plus global registration objects. Hmi8 also defines the climate applet, provider and developer-master interface implementation. The investigation can now move from descriptor discovery to concrete object construction and the CommonAPI climate service path.
