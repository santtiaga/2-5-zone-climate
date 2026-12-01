# Hmi8 current versus legacy climate plugin architecture — 2026-12-02

## New finding: two generations of climate master interface

The Hmi8 dynamic symbol table exposes two concrete implementations of the same HMI-facing interface, `car::climate::IDevCarClimateMaster`:

- `car::climate::DevClimateMaster` — newer implementation built around `de3::bmw::infotainment::climate::climatemaster::ClimateMasterTypes` and generated CommonAPI `ClimateMasterProxy`.
- `car::climate::DevClimateLegacy` — legacy implementation built around older climate API namespaces, including `de3::bmw::infotainment::climatetypes::ClimateTypes` and `de3::bmw::body::climate::Climate`.

Both have HMI plugin registration/typeinfo/wrapper-proxy symbols targeting `IDevCarClimateMaster`. This is a strong indication that the codebase supports a compatibility/alternative implementation boundary, but symbol presence alone does not establish activation rules, vehicle coding selection, or whether both can be active concurrently.

## Legacy implementation symbols

| Function | Address | Size |
|---|---:|---:|
| `DevClimateLegacy::createProxies()` | `0x7c1a824` | 9,204 |
| `DevClimateLegacy::DevClimateLegacy()` | `0x7c21b80` | 3,700 |
| `DevClimateLegacy::setAbsoluteTemperature(vector<CStatusTemperature> const&)` | `0x7c0c4a4` | 1,684 |
| `DevClimateLegacy::isCoded()` | `0x7c09688` | 548 |

The presence of an explicit `createProxies()` entry point is useful: it gives a concentrated target for identifying which older climate proxy services are acquired and subscribed. The current `DevClimateMaster` has a much larger constructor (19,588 bytes) and an `isCoded()` function at `0x7bc4ccc` (480 bytes), but no separately named `createProxies()` symbol in the dynamic symbol table. This difference should be checked in disassembly rather than interpreted as proof that the current implementation does not create proxies.

## Consumer bridge

`DevClimate` provides two constructor forms:
- `DevClimate(THmiPluginUsage<IDevCarClimateMaster>)` at `0x7c40be0`, 408 bytes.
- `DevClimate(IDevCarClimateMaster*)` at `0x7c40fa0`, 72 bytes.

This is the explicit bridge from plugin usage/interface acquisition to the concrete climate master API. The next step is to inspect how this object is created and whether it is shared by the applet services and other climate components.

## Workflow extension

The temporary Hmi8 extraction workflow was extended in commit `541bb89` to disassemble:
- the complete current `DevClimateMaster` constructor;
- the complete `DevClimateLegacy` constructor and `createProxies()`;
- the legacy absolute-temperature setter;
- both implementations' `isCoded()`;
- both `DevClimate` constructors.

The workflow is committed on `research/mgu22-resource-id-joins`. As noted in the preceding report, the GitHub contents-API commits do not automatically start Actions runs in this repository. The updated workflow still requires a manual `workflow_dispatch` run before its new instruction-level output can be treated as evidence.

## What is established versus open

Established from ELF symbols:
- Current and legacy climate master implementations both exist in Hmi8.
- Both implement the same HMI-facing `IDevCarClimateMaster` interface through plugin registration types.
- They use different climate API generations/namespaces.
- The legacy implementation has an explicit proxy-creation function.
- `DevClimate` consumes the common interface through a plugin-usage wrapper or raw interface pointer.

Open:
- Exact plugin registration activation/selection conditions.
- Whether `isCoded()` gates registration, runtime use, or a feature-specific subset.
- Exact proxies and subscriptions created by each implementation.
- Whether the current implementation acquires ClimateMasterProxy through the HMI plugin resolver or a different service locator.
- Mapping from each API generation to PBA resource IDs.

## Next steps

1. Run the updated workflow and inspect `Hmi8.climate-plugin-implementations.disasm.txt`.
2. Compare `DevClimateLegacy::createProxies()` with the current `DevClimateMaster` constructor to enumerate service acquisitions and event subscriptions.
3. Inspect both `isCoded()` functions and their callers to recover configuration/vehicle-option gates.
4. Trace `DevClimate` construction to identify which implementation instance is injected at runtime.
5. Compare the legacy absolute-temperature setter with the current setter and mapper path to isolate semantic changes (zone mapping, units, value ranges, and callback direction).
6. Trace one current and one legacy request/status round trip to the applet/PBA boundary.

## Research summary

The new architecture-level result is that Hmi8 contains two generations of climate master implementation behind one HMI plugin interface. The old implementation still contains explicit proxy creation and older climate service types; the current implementation uses the newer ClimateMasterTypes/CommonAPI surface. This creates a strong comparative reverse-engineering route: inspect both implementations side by side, then recover the selection gate and map old/new methods to shared HMI/PBA behavior.
