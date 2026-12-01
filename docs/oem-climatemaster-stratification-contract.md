# ClimateMaster stratification API — recovered proxy contract

**Checkpoint:** 2026-12-01  
**Binary:** `libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1`  
**SHA-256:** `c4cb732aa7572ab781d3b367c5855847930ff96221a18f4db4790ec27c0de6fb`  
**Build ID:** `cb5e96d5839380e34f17f1427f65b2d46b73cd72`

## 1. Recovered method signature

The generated proxy contains:

```cpp
requestStratificationTemperatureAsync(
    const uint8_t& operationZone,
    const std::vector<TemperatureStratification>& values,
    callback<CallStatus, std::vector<Acceptance>>
)
```

This is derived from the embedded AArch64 mangled symbol/string. The exact enum values and wire-level service/method IDs have not yet been decoded.

### TemperatureStratification type

The generated deployment signature for `TemperatureStratification` is:

```
StructDeployment<
  IntegerDeployment<uint8_t>,
  EnumerationDeployment<uint8_t>,
  EmptyDeployment
>
```

Thus the struct contains an 8-bit integer member and an 8-bit enum member plus an empty deployment marker. The semantic names, scale and mapping of those two members are not established from the available proxy symbols alone.

### Status path

The proxy also exposes:

- `statusTemperatureStratificationDeployment`
- `stratificationTemperatureOperated_statusTemperatureStratificationDeployment`

The status attribute/event carries a vector of `TemperatureStratification` records. The operated callback is the associated update/operation signal. The raw payload has not been captured on the target G31.

## 2. Zone semantics

The method's first argument is the generated `OperationZone` type, represented as an 8-bit integer in the proxy call signature.

The proxy does not expose human-readable enum member names or numeric values in the scanned strings. Public MGU app implementations use values such as `DRIVER`, `PASSENGER` and `ALL_ZONES` for other ClimateMaster status methods, but that is not sufficient to assign numeric values or prove the complete enum domain for this method.

The separate native `Climate` proxy has `StatusOperatingElementStratificationWrapper` with two members:

- `statusOperatingElementStratificationDR`
- `statusOperatingElementStratificationPS`

Both are 8-bit enum deployments. The DR/PS naming points to driver/passenger operating-element state. It does not identify a rear/FOND field.

## 3. Do not confuse the different stratification APIs

The ClimateMaster proxy also contains separate methods:

- `requestSeatClimateHeatingStratification`
- `requestSeatClimateCoolingStratification`

These are explicitly seat-climate operations and must not be mixed with the air/temperature stratification method.

The same proxy exposes rear climate methods and status:

- `requestRearClimateLock`
- `requestRearClimateDefault`
- `statusRearClimateLock`
- `statusRearClimateDefault`

These confirm separate rear-climate lock/default contracts, but do not by themselves establish a rear stratification temperature control.

## 4. Relationship to AIC_FOND_SCHICHT_POT

The available evidence does **not** yet join `requestStratificationTemperature` to `AIC_FOND_SCHICHT_POT`.

- The ClimateMaster request accepts an `OperationZone` plus a vector of `TemperatureStratification` records.
- The related `StatusOperatingElementStratificationDR/PS` fields are driver/passenger, not explicitly rear.
- The generic rear `ControlClimateFondWrapper` has rear left/right temperature, blower, mode, MAX A/C and air-injection members; it has no member explicitly named rear stratification.
- The public BDC_BODY2 parameter-name list contains `AIC_FOND_SCHICHT_POT`, but the target vehicle's SVT identifies BDC_BODY3. The BDC_BODY2 parameter-name occurrence is not a target BDC_BODY3 FDL definition.

Therefore the most defensible current interpretation is that the ClimateMaster stratification API is a separate zone-aware climate function whose precise zones and semantics remain unresolved. It must not be used as proof of the rear potentiometer signal without a zone/value join.

## 5. Next steps

1. Decode the generated deployment objects and constructors for `requestStratificationTemperature`, `statusTemperatureStratification` and `OperationZone`.
2. Establish the exact `OperationZone` enum domain and numeric values.
3. Establish the two fields in `TemperatureStratification`: field order, scale, enum domain and units.
4. Compare the method with the DR/PS operating-element status wrapper and determine whether it is front-only or accepts additional zones.
5. Search the exact BDC_BODY3 CAFD/FDL definitions from the target vehicle for `AIC_FOND_SCHICHT_POT`.
6. Only after these joins, compare a live status payload with the rear vent control and the target IHKA routine.

No write request should be sent from this app based on the proxy signature alone.


## 6. Cross-check against additional Climate proxy stratification families

A second pass over `libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1` found additional generated types:

- writable `ControlExtendedClimateFunctionalities2Wrapper`, including `controlStratificationDR` and `controlStratificationPS`;
- read-only `AirConditionDRStatusWrapper.statusStratificationDR` and `AirConditionPSStatusWrapper.statusStratificationPS`;
- writable `OperationStratificationSeatHeatingWrapper`, including rear members `oPStratificationSeatHeaterAICDriverRear` and `oPStratificationSeatHeaterAICPassengerRear`.

These are separate generated contracts, not proof that they share the ClimateMaster method's `OperationZone` or `TemperatureStratification` types. The DR/PS air-stratification controls are not explicitly rear-specific. The rear AIC members explicitly belong to seat-heater/seat-climate stratification stages. They must not be relabelled as rear air-distribution flap controls.

This narrows the next investigation: decode the deployment IDs and field serialization for all three families, then compare their semantic domains with the BDC_BODY3 CAFD/FDL entry for `AIC_FOND_SCHICHT_POT`. A shared word such as `Stratification` or `AIC` is not a sufficient join.

The ClimateMaster API remains independent until an exact shared field, enum domain, deployment ID or observed payload establishes a relationship.
