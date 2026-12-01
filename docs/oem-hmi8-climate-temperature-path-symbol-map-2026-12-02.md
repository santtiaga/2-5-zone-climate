# Hmi8 climate temperature path — symbol map and disassembly plan — 2026-12-02

## Scope

This pass continues from the verified Hmi8 ELF (BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`, SHA-256 `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`). It narrows the next end-to-end trace to the absolute-temperature request/status path and examines the HMI plugin interface registrations.

## New symbol-level findings

### Provider-facing interface has two HMI implementations

The Hmi8 dynamic symbol table defines both:
- `car::climate::DevClimateMaster`, with a constructor at `0x7bde4c4` (19,588 bytes), destructor at `0x7be3148` (2,432 bytes), and HMI registration objects for `CHmiPluginRegistrationAuto` and `CHmiPluginRegistrationCoded`.
- `car::climate::DevClimateLegacy`, also registered against `car::climate::IDevCarClimateMaster`, with its own HMI wrapper-proxy and registration/vtable/typeinfo symbols.

This is important: `IDevCarClimateMaster` is not represented by only one implementation in the binary. The legacy and current implementations are both present in Hmi8. The symbol evidence alone does not establish which registration wins in a given vehicle configuration or whether both are active simultaneously.

### DevClimate is an explicit consumer of IDevCarClimateMaster

Hmi8 defines:
- `car::climate::DevClimate::DevClimate(THmiPluginUsage<IDevCarClimateMaster>)` at `0x7c40be0`, size 408 bytes.
- `car::climate::DevClimate::DevClimate(IDevCarClimateMaster*)` at `0x7c40fa0`, size 72 bytes.

This gives a concrete bridge/consumer type that accepts the plugin usage wrapper or a raw interface pointer. It is a stronger next tracing point than assuming ClimateProvider itself directly owns the CommonAPI proxy.

### Narrow absolute-temperature request/status symbols

The following exact dynamic symbols are present in Hmi8:

| Role | Address | Size | Symbol |
|---|---:|---:|---|
| DevClimate setter | `0x7bcf3a0` | 1108 | `DevClimateMaster::setAbsoluteTemperature(vector<CStatusTemperature> const&)` |
| DevClimate status callback | `0x7bcc370` | 1108 | `DevClimateMaster::onStatusTemperature(vector<ClimateMasterTypes::StatusTemperature> const&)` |
| Single-value mapper | `0x7c31ee0` | 136 | `DevClimateMasterMapper::convert(CStatusTemperature const&)` |
| Vector mapper | `0x7c360c4` | 520 | `DevClimateMasterMapper::convert(vector<CStatusTemperature> const&)` |
| CommonAPI synchronous proxy call | `0x7bf73a0` | 404 | `ClimateMasterProxy::requestTemperature(...)` |
| CommonAPI asynchronous proxy call | `0x7bf1500` | 288 | `ClimateMasterProxy::requestTemperatureAsync(...)` |

The presence of the request and status sides, plus dedicated mapper functions, provides a bounded candidate path for a first round-trip trace. It does not yet prove the call chain between these functions; the machine instructions still need to be inspected.

### Provider constructor data references

The constructor's relevant global references include:
- `0x106468f8`: table/range data used to construct URI-related objects passed to `bindService`.
- `0x10658b10`: global pointer loaded before constructing the first `CHmiPluginUsage`.
- `0x10697bb0`: global provider-related pointer used to build the provider status object and plugin usage state.
- `0x106810540`: another global pointer referenced during `ServiceProviderBase` construction.
- `0xd6dfe58`: static data referenced as the plugin-usage name/context.

These are candidate addresses only. The values and their semantic roles must be confirmed by inspecting the containing ELF sections, relocations and decoded strings. Do not treat them as recovered service names yet.

## Analysis workflow changes

The temporary workflow was extended to collect:
- ELF section headers;
- disassembly of `ClimateProvider::onRearLockChanged`;
- the `DevClimateMaster` absolute-temperature setter and status callback;
- both CommonAPI `requestTemperature` variants;
- the two temperature mapper functions;
- byte dumps around the constructor's global references.

Commits:
- `883786f` — add targeted temperature-path and global-data extraction.
- `016dfae` — correct the target address ranges in that extraction.

The commits exist on `research/mgu22-resource-id-joins`. No workflow run was created for these API-authored commits, so the new extraction has not yet been executed. The existing successful artifact remains the evidence source for the symbol map above. The updated workflow can be run with GitHub Actions `workflow_dispatch`; until then, do not claim that the new function disassembly or byte dumps have been recovered.

## What this tells us

- `IDevCarClimateMaster` has both current and legacy HMI implementations in the same Hmi8 image.
- `DevClimate` explicitly consumes `IDevCarClimateMaster`, giving a likely interface boundary to trace between UI-facing climate code and the master implementation.
- Absolute-temperature request/status processing has named setters, callbacks, mapper functions and generated CommonAPI request methods, each with precise addresses.
- ClimateProvider's service binding and HMI plugin usage data are still unresolved at the byte/string level.

## Next steps

1. Execute the updated temporary workflow and inspect `Hmi8.climate-temperature-paths.disasm.txt` and `Hmi8.climate-provider-data-dumps.txt`.
2. Decode the global pointer/URI table at `0x106468f8`, resolve the plugin context at `0xd6dfe58`, and inspect relocations for the globals at `0x10658b10` and `0x10697bb0`.
3. Disassemble `DevClimate` constructors and `DevClimateMaster` constructor to find where the `IDevCarClimateMaster` instance is acquired and how request/status delegates are registered.
4. Trace `setAbsoluteTemperature` to `ClimateMasterProxy::requestTemperature`, including the mapper and any unit/zone conversion.
5. Trace the return path from the proxy status event into `onStatusTemperature`, mapper conversion and the publish/PBA boundary.
6. Compare the current and legacy registration setup; identify selection/activation conditions before assuming the current implementation is always used.

## Research summary

This pass converts the broad proxy investigation into a concrete interface and temperature-path map. The key new architectural clue is the dual current/legacy implementation of `IDevCarClimateMaster` and the explicit `DevClimate` consumer. A small, address-targeted ELF extraction has been committed; its execution is pending because API-authored commits did not trigger Actions automatically. The next verified result should be instruction-level call-chain evidence for one absolute-temperature round trip.
