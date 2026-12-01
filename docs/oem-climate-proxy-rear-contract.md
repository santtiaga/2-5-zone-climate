# MGU22 climate SOME/IP proxy — rear-zone contracts from the recovered ELF

**Checkpoint:** 2026-12-01  
**Source package:** `MGU_climate_upload.zip`  
**Scope:** generated CommonAPI/SOME-IP proxy symbols and embedded interface strings. This is not a BMW service specification.

## 1. Exact binary provenance

Both non-empty proxy DSOs were present in the supplied archive and were extracted for inspection.

| DSO | Bytes | SHA-256 | ELF Build ID |
|---|---:|---|---|
| `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1` | 1,726,504 | `6453ec3c1e1b22bd0adb76e0b60e9adb952acc93f20e84c4a1e50505c896d3df` | `14b1ab9163becc0bc75f43e0a667b46b1b47cbe7` |
| `libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1` | 2,615,352 | `c4cb732aa7572ab781d3b367c5855847930ff96221a18f4db4790ec27c0de6fb` | `cb5e96d5839380e34f17f1427f65b2d46b73cd72` |

Both are stripped AArch64 ELF shared objects. Their dynamic dependencies include CommonAPI-SomeIP, CommonAPI, vsomeip3, libstdc++, libc and the AArch64 loader.

The exact exported BSS symbol names and ELF virtual addresses for the rear wrapper/member deployment objects are also recorded in [`research/climate_proxy_rear_symbols.json`](../research/climate_proxy_rear_symbols.json). These addresses identify generated deployment objects in the binary; they are not SOME/IP IDs.

The climate proxy contains the literal interface identifiers:

- `de.bmw.infotainment.climate.Climate:v1_0`
- `de.bmw.infotainment.climate.Climate2:v1_1`

The ClimateMaster proxy contains generated deployment symbols for `v1::de::bmw::infotainment::climate::climatemaster::ClimateMaster_`.

## 2. Rear climate structures visible in the climate proxy

The following names are exported as generated deployment objects in the `de::bmw::infotainment::climatetypes::ClimateTypes_` namespace. The names establish the generated type/member vocabulary; they do not, by themselves, establish the exact SOME/IP service/event IDs or the live payload values on the target G31.

### StatusClimateFondWrapper

The generated status wrapper has these member deployment symbols:

- `statusDisplayModeAirConditioningRearCompartment`
- `statusDisplayBlowerSettingAirConditioningRearCompartment`
- `statusDisplayAirInjectionManifoldAirConditioningRearCompartment`
- `statusDisplayMaximumAirconAirConditioningRearCompartment`
- `statusDisplayTemperatureLeftHandAirConditioningRearCompartment`
- `statusDisplayTemperatureRightHandAirConditioningRearCompartment`

The wrapper appears in both a CommonAPI `Event` and a CommonAPI `ReadonlyAttribute` instantiation. Its generated deployment type contains two `IntegerDeployment<uint8_t>` and four `EnumerationDeployment<uint8_t>` members; the mapping of those primitive types to the six named members is not yet resolved. This is direct evidence of a rear-climate read-only status/event structure in the recovered proxy.

### ControlClimateFondWrapper

The generated control payload wrapper has these member deployment symbols:

- `controlTemperatureLeftHandAirConditioningRearCompartment`
- `controlTemperatureRightHandAirConditioningRearCompartment`
- `controlBlowerSettingAirConditioningRearCompartment`
- `controlOperationPushButtonModeAirConditioningRearCompartment`
- `controlOperationPushButtonMaximumAirconRearCompartment`
- `controlOperationPushButtonAirInjectionManifoldAirConditioningRearCompartment`

This wrapper appears as a CommonAPI `Attribute` with both `setValueAsync` and `getValueAsync` symbols. Its generated deployment type contains two `IntegerDeployment<uint8_t>` and four `EnumerationDeployment<uint8_t>` members; the member-to-type order is not yet resolved. This is a concrete writable rear-control attribute in the recovered proxy. It is separate from the generic ClimateMenu `Value` input in the PBA/PBW graph. No direct HMI-to-structure binding has been recovered yet.

### StatusACFond2Wrapper

A second rear/row-oriented status wrapper exposes these generated members:

- `statusAircon3Tier`
- `statusModeAirConditioning2Tier`
- `statusModeAirConditioning3Tier`
- `statusLock2Tier`
- `statusLock3Tier`
- `statusOn2Tier`
- `statusOn3Tier`
- `statusTemperatureTarget2TierDR`
- `statusTemperatureTarget2TierPS`
- `statusTemperatureTarget3Tier`
- `statusBlowerSettingAirConditioning2Tier`
- `statusBlowerSettingAirConditioning3Tier`
- `statusAirDistributionProgramClimate2SeatRow`
- `statusAirDistributionProgramClimate3RowOfSeat`
- `statusManualBlowerLevel2RowOfSeats`
- `statusManualBlowerLevel3RowOfSeats`

This wrapper appears in CommonAPI `Event` and `ReadonlyAttribute` instantiations. Its deployment signature contains mixed 8-bit enum and integer members. This shows that the proxy contains separate two-tier/three-tier rear-climate status vocabulary. It does not prove that the target G31 exposes all of these fields.

### ControlACFondWrapper

The related control wrapper contains operation members for:

- rear-compartment on/off and default mode;
- 2-tier and 3-tier temperature targets (driver/passenger for 2-tier);
- 2-tier and 3-tier manual blower levels;
- 2-tier and 3-tier blower settings;
- 2-tier and 3-tier air-distribution programs;
- 2-tier and 3-tier mode selection;
- 2-tier and 3-tier lock.

The wrapper appears as a CommonAPI `Attribute` with `setValueAsync` and `getValueAsync` symbols, confirming a writable attribute contract in the proxy. The exact member-to-type order, owning interface and target-car availability still need to be joined to the generated interface deployment data.

## 3. Stratification and SYNC — important separation

The climate proxy contains a `StatusOperatingElementStratificationWrapper` with two members:

- `statusOperatingElementStratificationDR`
- `statusOperatingElementStratificationPS`

The DR/PS naming is explicit. Its generated deployment signature contains two `EnumerationDeployment<uint8_t>` members, and the wrapper appears as a CommonAPI `Event` plus `ReadonlyAttribute`. The structure does **not** name a rear/FOND zone. It must not be equated with the BDC coding label `AIC_FOND_SCHICHT_POT` without another join.

The sync deployments are more specifically attached to the front A/C wrapper types: `StatusACFrontWrapper_statusSyncDeployment` and `OperationACSpecialFunctionWrapper_operationSyncDeployment`. This points to front A/C SYNC semantics, not to the rear `ClimateFond` structures. It does not establish:
- any relationship to the user's observed rear 100% special state;
- the numeric enum values;
- any relationship to IHKA RoutineControl selector `0x17` or byte `0x64`.

The separate ClimateMaster proxy exposes `requestStratificationTemperature` and `statusTemperatureStratification`; the method takes an 8-bit `OperationZone` and a vector of `TemperatureStratification` records. Their structure and unresolved zone mapping are documented in [the ClimateMaster stratification contract](oem-climatemaster-stratification-contract.md). Their relation to the rear BDC parameter `AIC_FOND_SCHICHT_POT` remains unresolved.

## 4. What this corrects in the earlier research

Earlier notes described the two proxy DSOs as inventory-only leads because their raw bytes were not in the focused climate payload. That statement is now obsolete: the separate `MGU_climate_upload.zip` contains both raw libraries, and their SHA-256 values have been checked.

The current state is:

| Question | Status |
|---|---|
| Raw Climate and ClimateMaster proxy bytes | **Recovered and inspected** |
| Interface names and versions | **Confirmed from embedded strings** |
| Rear status/control wrapper member names | **Confirmed from dynamic symbols** |
| Read-only vs writable CommonAPI attribute contracts | **Confirmed from template symbols** |
| Rear field enum values and units | Unresolved |
| SOME/IP service/instance/event/method IDs | Unresolved |
| Which interface owns each rear wrapper | Not yet joined conclusively |
| Target G31 availability of each field | Unvalidated |
| Mapping to `AIC_FOND_SCHICHT_POT` | Unresolved |
| Mapping from ClimateMenu `Value` to a rear field | Unresolved |

## 5. Next binary-analysis steps

1. Build a complete symbol-to-wrapper inventory for both proxy DSOs, preserving ELF virtual address, symbol size, demangled name and source SHA-256.
2. Identify the generated interface-registration functions and trace the `Climate` and `Climate2` registration tables.
3. Decode the 24-byte deployment objects and their constructor writes. Do not label a word as service/event/method ID until it is validated against multiple known generated objects.
4. Join each wrapper to the correct proxy interface and CommonAPI attribute/event/method.
5. Extract the field serialization order and primitive/enum deployment types.
6. Compare the recovered rear fields with the target car's live catalog and raw payloads before adding them to the app's `signals.watch()` list.
7. Separately trace the HMI plugin publish layer. The existence of rear control structures in the proxy does not prove that the ClimateMenu slider uses them.

## 6. Negative evidence

A search of the supplied climate PBA string index and the 413-file focused climate payload found no literal occurrences of:

- `AIC_FOND`
- `SCHICHT`
- `Stratification`
- `ClimateFond`
- `OperatingElementStratification`

This is expected for a separation between HMI assets and generated service types; it is not evidence that the vehicle does not implement these concepts.


## 3a. Additional stratification-related contracts found in the same Climate proxy

A deeper symbol/string pass of the same raw DSO found two additional families that were not included in the first rear-contract pass. They materially refine the candidate map, but they still do not prove a direct BDC-to-SOME/IP join.

### ControlExtendedClimateFunctionalities2Wrapper

Exported member deployment symbols:

| Member | ELF VA |
|---|---:|
| `controlStratificationDR` | `0x1b6750` |
| `controlStratificationPS` | `0x1b6748` |
| `statusRequestDisplayScent` | `0x1b6758` |
| `operationAUC` | `0x1b6760` |
| `operationIndirectVentilation` | `0x1b6768` |
| `operationIonizer` | `0x1b6770` |

The generated type appears as a CommonAPI `Attribute` with `setValueAsync` and `getValueAsync`; therefore this is a writable attribute wrapper in the recovered proxy. The type's generated struct deployment is mixed 8-bit integer/enum fields. The exact member-to-field order and enum domain remain unresolved.

The matching driver/passenger status families expose:

- `AirConditionDRStatusWrapper::statusStratificationDR` at `0x1b6ae0`
- `AirConditionPSStatusWrapper::statusStratificationPS` at `0x1b6a68`

Both parent wrappers appear in read-only/event CommonAPI forms. Their other members include per-side temperature target, blower automatic/setting and air-distribution program; the DR wrapper additionally names air-injection-manifold program and bottom/middle/top status members. These are driver/passenger zone-specific status structures. The names do not explicitly identify a rear/FOND zone.

This is a distinct possible *air stratification* path from both `ControlClimateFondWrapper` and the ClimateMaster `requestStratificationTemperature` method. Do not merge them without payload/ID evidence.

### OperationStratificationSeatHeatingWrapper

The same DSO exposes a separate writable CommonAPI attribute wrapper with `setValueAsync`. Its exported members include:

- `oPStratificationSeatHeaterAICDriverRear` — `0x1b5ea0`
- `oPStratificationSeatHeaterAICPassengerRear` — `0x1b5e98`
- `oPStratificationSeatHeaterAICDriver` — `0x1b5eb0`
- `oPStratificationSeatHeaterAICPassenger` — `0x1b5ea8`
- `oPFunctionStageSeatClimateAICDriverRear` — `0x1b5e68`
- `oPFunctionStageSeatClimateAICPassengerRear` — `0x1b5e58`
- `oPFunctionStageSeatHeaterAICDriverRear` — `0x1b5e70`
- `oPFunctionStageSeatHeaterAICPassengerRear` — `0x1b5e60`

The explicit `SeatHeater` / `SeatClimate` vocabulary means this family concerns seat-heating/seat-climate stratification stages, not automatically rear cabin-air stratification or a flap position. It is nevertheless an important rear AIC-related candidate family and should be retained when investigating the literal BDC parameter name.

### Evidence classification

| Candidate | What the binary proves | What it does not prove |
|---|---|---|
| `ControlExtendedClimateFunctionalities2Wrapper.controlStratificationDR/PS` | Writable DR/PS stratification controls exist in the generated proxy | Rear applicability, numeric values, mapping to BDC potentiometer |
| `AirConditionDR/PSStatusWrapper.statusStratificationDR/PS` | Read-only DR/PS stratification status fields exist | Rear applicability or exact meaning/scale |
| `OperationStratificationSeatHeatingWrapper.*AIC*Rear` | Writable rear seat-heater/seat-climate stratification members exist | Relation to rear air-distribution flap or `AIC_FOND_SCHICHT_POT` |
| `ControlClimateFondWrapper` | Writable rear climate mode/blower/temperature/air-injection wrapper exists | A named rear stratification member (none is exported in this wrapper) |

Consequently, the earlier statement that the Climate proxy had no stratification-related writable controls was too broad. The corrected statement is: the *generic rear climate wrappers* do not expose a member explicitly named rear air stratification, but the same DSO does expose separate writable DR/PS stratification controls and rear seat-heater stratification operations.
