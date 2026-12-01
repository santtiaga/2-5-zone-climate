# ClimateProvider constructor and ClimateMaster proxy evidence — 2026-12-02

## Source and reproducibility

This pass analyzes the verified Hmi8 ELF payload (BuildID `2291e169427659d4b5a6abd196f0f10cc54985f1`, SHA-256 `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`) from GitHub Actions run `46750299370`.

The second run completed successfully after installing LLVM. Artifact:
- Name: `mgu22-hmi8-elf-analysis`
- Artifact ID: `15542516231`
- Size: 26,429,585 bytes
- ZIP digest: `sha256:782716495a9a25d6f6c2fb3628793836065bd361c163d847fb1a3be96188f89a`
- Contains `Hmi8.climate-factory-functions.disasm.txt` and `Hmi8.ClimateProvider-constructor.disasm.txt` in addition to ELF metadata, dynamic symbols, relocations and climate strings.

## Confirmed constructor behavior

Disassembly of `car::climate::ClimateProvider::ClimateProvider()` at `0x7c660e4` (3548 bytes) reveals a concrete provider lifecycle:

1. Constructs `soil::ServiceProviderBase` as its base class.
2. Constructs `hmiplugin::CHmiPluginUsage` using a plugin usage/dependency context.
3. Calls `soil::ServiceProviderBase::registerProvider(soil::ProviderStatus)` at `0x7c66198`.
4. Builds a service URI from static/global data and calls `soil::ServiceProviderBase::bindService(soil::URI, soil::ServiceStatus)` at `0x7c662ac`.
5. On successful binding, obtains the current HMI plugin thread scope and constructs a second `CHmiPluginUsage` with `PluginFramework::IDependencyResolver`, `IPluginUser` and `IPluginProxy` context.
6. Performs dependency/proxy resolution through an indirect virtual call (vtable slot loaded at runtime) and installs a delegate callback.
7. Calls `ClimateProvider::onRearLockChanged()` at `0x7c65670` as part of initialization.
8. Has explicit error/exception cleanup paths, including URI and plugin-usage destruction.

This proves that ClimateProvider is an HMI service-provider object which registers itself with the SOIL service framework, binds a service URI, and uses the HMI plugin dependency resolver/proxy mechanism. It does **not** by itself prove the exact SOME/IP transport binding or identify the resolved proxy object; those require following the dependency resolver and the generated proxy call sites.

## Factory disassembly: concrete construction

The five factory functions have now been disassembled, not just located in the symbol table:

- `createFunctionClimateAppletServices` allocates 40 bytes and calls `hmiplugin::CHmiAbstractPluginBundle::CHmiAbstractPluginBundle()`.
- `createFunctionClimateApplet` allocates 64 bytes and calls `car::climate::ClimateApplet::ClimateApplet()`.
- `createFunctionCClimateAppletVariantClient` allocates a 16-byte interface/client object and initializes two vtable/interface pointers.
- `createFunctionCarClimatePublish` allocates an 8-byte publish object and initializes its vtable pointer.
- `createFunctionCAppletDeveloperSidPublish205` allocates an 8-byte publisher object and initializes its vtable pointer.

Thus the XML registrations resolve to real Hmi8 factory functions that instantiate concrete objects or interface wrappers.

## ClimateMaster generated proxy evidence

The Hmi8 dynamic symbol table and demangled strings contain a large set of generated CommonAPI symbols in namespace:

`v1::de3::bmw::infotainment::climate::climatemaster::ClimateMasterProxy`

Evidence includes concrete proxy request methods, such as:

- `requestAirBlowStyle`
- `requestAirDistribution`
- `requestAutoMode`
- `requestSurfaceHeating`
- `requestSeatClimateCoolingStratification`
- `requestRearClimateLock`
- `requestSteeringWheelHeating`
- `requestAirQualityIonizer`
- `requestParkingFunctionsOn`
- async variants of several request methods.

The same binary defines `car::climate::DevClimateMaster` methods and status handlers, plus `DevClimateMaster::Polling<...>` types for available values. For example, the symbol corpus includes:
- `DevClimateMaster::setAbsoluteTemperature`
- `DevClimateMaster::setAuto`
- `DevClimateMaster::setSeatClimateHeating`
- `DevClimateMaster::setSeatClimateCooling`
- `DevClimateMaster::setParkingFunctionsRESE`
- `DevClimateMaster::onStatusAirCondAc`
- `DevClimateMaster::onStatusStratificationSeatHeating`
- `DevClimateMaster::getStatusClimateSystemOn`

This establishes that the climate feature implementation and generated CommonAPI ClimateMaster proxy implementation coexist inside Hmi8. It also exposes a substantial status/request vocabulary. It does not yet show which particular provider callback invokes each proxy method.

## Interpretation and boundaries

Confirmed:
- The climate provider inherits SOIL ServiceProviderBase and calls registerProvider and bindService.
- The provider uses the HMI plugin dependency resolver/proxy context.
- The binary contains generated CommonAPI ClimateMaster proxy request implementations.
- The binary contains the developer-facing adapter methods and typed status/polling handlers.
- All five descriptor factory functions construct real objects/wrappers.

Not yet confirmed:
- Exact service URI string and its resolved service identifier/instance.
- Which plugin dependency key resolves to the ClimateMaster proxy.
- Exact proxy acquisition call and lifecycle.
- Exact event subscription list and mapping to DevClimateMaster callbacks.
- PBA parameter IDs/values associated with individual climate controls and status fields.

## Next steps

1. Recover the exact service URI and dependency identifier from the constructor's referenced global data and nearby read-only strings.
2. Identify the virtual interface/vtable behind the indirect dependency-resolution call at `0x7c6632c`; trace its resolver implementation and returned object type.
3. Locate `DevClimateMaster` construction and its registration under `IDevCarClimateMaster`; establish the provider-to-master pointer handoff.
4. Disassemble one narrow end-to-end request path, preferably absolute temperature or air-blow level: UI/publish event → DevClimateMaster setter → mapper → ClimateMasterProxy request.
5. Disassemble the matching status path: generated proxy event/subscription → DevClimateMaster onStatus/polling → PBA publish.
6. Compare the recovered method/event names against generated CommonAPI headers/FIDL/FDEPL and the repository's PBA resource-ID research.

## Research summary

The successful LLVM-enabled artifact now provides instruction-level evidence. ClimateProvider registers and binds through SOIL, then resolves HMI plugin dependencies/proxies and attaches a callback. Hmi8 contains the generated CommonAPI ClimateMaster proxy and the DevClimateMaster request/status adapter. The next investigation is to recover the exact service URI/dependency key and trace one request plus its corresponding status return through to the PBA parameter.
