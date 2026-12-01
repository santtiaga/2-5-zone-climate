# IHKA / MGU22 climate research — consolidated checkpoint

**Date:** 2026-12-01  
**Repository branch:** `research/mgu22-resource-id-joins`  
**Target vehicle:** BMW G31 LCI 520d MHEV (2021)

## Scope and traceability

This is a source-grounded consolidation of the available `Проверка данных IHKA` conversation context, the saved research notes, the uploaded archives and the current repository. The conversation retrieval available in this session did not expose the full verbatim bodies of all 30 numbered threads. I therefore do not invent a per-thread chronology or claim that unavailable messages were re-read. The evidence below is tied to the files that could be reopened and inspected.

The important source groups audited for this checkpoint:

| Artifact | What it contains | What was verified |
|---|---|---|
| `backup_bmw.zip` | E-Sys backup, SVT, FA, NCDs, DTC report | Archive integrity; exact IHKA4/BDC_BODY3 SVT records; NCD names, sizes and hashes |
| `MGU_climate_upload.zip` | Selected MGU filesystem files | Raw Climate/ClimateMaster proxy DSOs and `car_climate.xml`; SHA-256 and ELF metadata |
| `mgu22_ihka_report.zip` | Report from the full 334.8 MB MGU22 archive | 3,638 indexed entries, 403 PBAs, 712 climate-named paths, 1,107 PBA strings, 410 text resources, zero skipped relevant files |
| `mgu22_climate_payload.zip` | Focused 413-file climate payload | Main climate PBA/PBW resources and associated widget/asset deliveries |
| `BMW_MGU22_ClimateMenu_ButtonBarSlider_Research_2026-12-01.zip` | Decoded research bundle plus source files | 14 source resource files; 14/14 SHA-256 matches against the SWFK inventory |
| `mgu_file_inventory.txt` and `mgu_elf_string_scan.txt` | Full filesystem inventory and ELF string scan | 3,087 ELF files scanned; Climate/Hmi8 string matches recorded |

The full original `mgu22_ihka_full.zip` is represented by its inventory/report in this workspace, not by the full 334.8 MB raw archive. The focused climate payload is available separately. The raw `sqltext.db` and `sqlspeech.db` files appear in the full inventory, but their database bytes are not part of the report ZIP or focused climate payload.

## 1. Exact vehicle snapshot from E-Sys backup

The E-Sys report records I-Step `S15A-24-07-530` (current and last), with shipment I-Step `S15A-20-11-528`. The FA identifies the vehicle as `G31 520d ECE LL RWD B47D20`, series `G031`, type key `31BN`. Its SA list contains `534` and does not contain `4NB`; keep the vehicle's actual rear-zone capability separate from generic multi-row structures found in the MGU22 proxy.

### IHKA

The SVT ECU record confirms:

- Base variant: `IHKA4`
- Diagnostic physical offset: decimal 120 = `0x78`
- Bus: `IK_CAN`
- HWEL: `000051C7_001_000_000`
- CAFD: `000051C9_004_028_002`
- BTLD: `0000AC95_001_009_012`
- SWFL: `000051C4_001_057_001`

The DTC snapshot separately labels the ECU `IHKA_G05` and records `80130B — AC-LIN2 No communication` (snapshot timestamp 2025-09-06 09:12:51). This supports using `IHKA_G05` as the diagnostic-family lead while retaining `IHKA4` as the SVT base variant.

The backed-up IHKA NCD is:

- `CAFD_000051C9_004_028_002.ncd`
- 811 bytes
- SHA-256: `34d77c1787eff4e1a918a5996ef9023833e675548279eb37dea9f287e5709db9`

### BDC

The SVT confirms:

- Base variant: `BDC_BODY3`
- Diagnostic physical offset: decimal 64 = `0x40`
- Bus: `SYSTEMBUS_ETHERNET`
- HWEL: `00004159_013_001_000`
- Seven CAFD variants are present in the SVT/NCD backup.

The backed-up BDC CAFD NCD files are:

| CAFD | Bytes | SHA-256 |
|---|---:|---|
| `000051DD_017_074_007` | 11,130 | `781cbec549e5030fdeeac309e49c528c8821c4bfd9c95f368e7a2498e5ef1cf2` |
| `00004694_016_057_010` | 7,073 | `056a29a653e0af0fd651b603bd16e912690304d52200b44d89bebae543209abf` |
| `00005665_013_077_001` | 5,150 | `74bdc6e9dea6e04e17166187d916aa494646958c3d6bda48fbd283ba6431226c` |
| `000044ED_008_034_240` | 1,739 | `c551e61d9526ce8c0ded550fca64bf1e2102363d0984733791e6647b3e01482e` |
| `00007083_032_083_011` | 6,206 | `579478ffcff6f94fef86847f3bbc81578f6193b2948d343d36cd0d3fe90a15e1` |
| `00001DF8_016_069_003` | 2,402 | `0a89285a497503e861258fe70cfef83a6db9f298e4dff1116c35d7b3d8252c74` |
| `000017BD_203_070_002` | 663 | `e94680f20fc732b4f56667de1f98b1571f8d60c038dc29976bf5f848b1d71463` |

The NCDs are coding data, not a readable FDL parameter dictionary. Without the matching CAFD/FDL definitions, the binary records cannot safely be labelled `AIC_FOND_SCHICHT_POT` or any other semantic parameter.

A public third-party BDC_BODY2 configuration guide does contain the literal parameter name `AIC_FOND_SCHICHT_POT` in its BDC_BODY2 parameter-name list ([source](https://www.scribd.com/document/787374530/BDC-BODY), around the indexed entry at line 4779). This is only name-level corroboration: the guide is for BDC_BODY2, while this vehicle's SVT says BDC_BODY3; the visible entry does not provide the target CAFD, value, data type, coding range or runtime signal. Do not copy a BDC_BODY2 value into the target BDC_BODY3 NCD.

### New BDC_BODY3 CAFD-map cross-check (2026-12-01)

A second public source was checked: [OpenCAFDMap](https://github.com/shamair28/OpenCAFDMap), specifically its [BDC_BODY3 community-name table](https://github.com/shamair28/OpenCAFDMap/blob/2baae8d11a037bc6229b5b95e17cbfc8a20bd448/names/BDC_BODY3.tsv) and [ECU-to-CAFD association table](https://github.com/shamair28/OpenCAFDMap/blob/2baae8d11a037bc6229b5b95e17cbfc8a20bd448/data/ecu_cafd.tsv). This adds a useful lead but does not yet resolve the parameter:

- OpenCAFDMap associates BDC_BODY3 with CAFD IDs `000017BD`, `00001DF8`, `000044ED`, `00004694`, `000051DD`, `00005665` and `00007083`; these match the seven CAFD IDs present in this vehicle's backup (the versions are vehicle-specific).
- Its BDC_BODY3 name table identifies group `30A0` in CAFD `00007083` as `AirConditioning`, with provenance stated as BimmerCode BDC_BODY3 expert-mode screenshots. This is the strongest public lead so far that the climate-related BDC coding area to inspect first is CAFD `00007083_032_083_011`, rather than assuming the BDC_BODY2 parameter's location carries over.
- The same public BDC_BODY3 name table does **not** contain the literal `AIC_FOND_SCHICHT_POT`. That absence is not proof the parameter is absent from the CAFD: the file is a partial community naming dataset, not a complete BMW FDL dictionary.
- The table labels the whole group only; it does not identify a field within `30A0`, nor a value, bit mask, coding range or connection to the rear IHKA flap. Therefore `AIC_FOND_SCHICHT_POT` remains unresolved for this vehicle.

Important distinction after checking the OpenCAFDMap format documentation: `definitions/untrimmed/00007083.tsv.gz` is **not a complete CAFD/FDL definition**. It is a compressed name/layout pack (BMW untrimmed names plus transferred E-Sys Plus reference names, with layout keys); the repo's `names/BDC_BODY3.tsv` itself has only one entry for this group: `00007083 / 30A0 / AirConditioning`, sourced from BimmerCode Expert Mode screenshots. Thus `defdb.py show ... --group 30A0` only works after building the project's local definition database from its available inputs; it cannot manufacture missing OEM function definitions. The OpenCAFDMap README says the reliable route for current CAFDs is to let OpenLauncher work with the user's own PSdZData: open the CAFD in E-Sys launched through OpenLauncher, which builds the definition from local PSdZData and overlays community names. This is the best next route for the exact `00007083_032_083_011` already present in the user's SVT/NCD backup. The public pack can still provide partial names, but it does not prove `AIC_FOND_SCHICHT_POT` or its byte layout.

## 2. IHKA RoutineControl hypothesis

The existing research identifies the `IHKA_G05` SGBD routine:

- Routine ID: `A122` (`KLAPPENMOTOREN_POSITIONEN`)
- Selector: `0x17`
- SGBD label: `TEMPERATUR_LUFTVERTEILUNG_HINTEN`
- Candidate request: `31 01 A1 22 17 XX`

This remains a reconstruction from the SGBD argument table, not a captured ISTA request/response and not a proven physical-actuator mapping on this G31.

The user's observed position semantics remain the working hypothesis:
- 0–70%: ordinary working range;
- 100%: SYNC/special state, not an ordinary mechanical end-stop.

The current test code maps `16–28 °C` linearly to `0–70%` and maps SYNC to `0x64`. The linear temperature-to-position relationship and the SYNC byte have not been calibrated or confirmed on the target vehicle. They are experimental UI/request mappings, not an OEM transfer function.

The current app includes an isolated experimental writer. It is not a production climate-control implementation:
- startup performs read-only UDS ECU discovery (`22 F1 50`) and VIN reads (`22 F1 90`);
- the separate IHKA test page initializes the TASU diagnostic transport;
- an explicit Arm/Recover action is required before the test slider can issue a request;
- after a positive ordinary response, the temperature slider remains armed for subsequent user touch/release actions;
- touch release triggers the request after a 500 ms debounce;
- no transport-level retries are enabled;
- a timeout/NRC locks the test until manual recovery;
- the parser currently expects positive response bytes beginning `71 01 A1 22 17`;
- no RoutineControl stop (`31 02`) or result request (`31 03`) is implemented;
- positive acknowledgement is not proof of physical movement or read-back.

The SYNC button is gated on an accepted ordinary request and a fresh arm action. The code must only mark the ordinary prerequisite satisfied after one of the explicit reference positions 0%, 35% or 70% is accepted; this checkpoint corrects that guard so an arbitrary intermediate slider position cannot satisfy the SYNC prerequisite.

## 3. Recovered native SOME/IP rear-climate structures

The two raw proxy libraries are now available and inspected; details are in [the rear proxy contract](oem-climate-proxy-rear-contract.md), with exact exported symbol addresses in [`research/climate_proxy_rear_symbols.json`](../research/climate_proxy_rear_symbols.json).

The `Climate:v1_0` / `Climate2:v1_1` proxy DSO contains generated rear status/control structures:

- `StatusClimateFondWrapper`: rear mode, blower, air-injection, MAX A/C and left/right rear temperature status members.
- `ControlClimateFondWrapper`: rear left/right temperature, rear blower, rear mode, MAX A/C and air-injection control members.
- `StatusACFond2Wrapper`: 2-tier/3-tier rear-zone statuses, temperatures, blower and air-distribution members.
- `ControlACFondWrapper`: 2-tier/3-tier rear-zone control operation members.
- `StatusOperatingElementStratificationWrapper`: DR/PS operating-element stratification statuses.

Important negative result: the DR/PS stratification wrapper is not explicitly rear/FOND-specific, and the recovered `ControlClimateFondWrapper` does not expose a member explicitly named rear stratification. Its two fields are 8-bit enum deployments. The proxy also has `requestStratificationTemperature` / `statusTemperatureStratification` in the separate ClimateMaster API, but their relation to `AIC_FOND_SCHICHT_POT` is unproven.

A deeper pass also found a separate writable `ControlExtendedClimateFunctionalities2Wrapper` with `controlStratificationDR/PS`, read-only `AirConditionDR/PSStatusWrapper.statusStratificationDR/PS`, and writable `OperationStratificationSeatHeatingWrapper` members `oPStratificationSeatHeaterAICDriverRear` / `...PassengerRear`. This corrects the scope of the earlier negative result: the generic `ControlClimateFondWrapper` has no explicitly named rear air-stratification member, but the same DSO contains other stratification control families. The `AIC*Rear` members are explicitly seat-heater/seat-climate operations and must not be mistaken for a rear air flap. Detailed evidence is in [the expanded proxy contract](oem-climate-proxy-rear-contract.md#3a-additional-stratification-related-contracts-found-in-the-same-climate-proxy).

The generated CommonAPI contracts distinguish status from control: `StatusClimateFondWrapper` and `StatusACFond2Wrapper` appear as events/read-only attributes; `ControlClimateFondWrapper` and `ControlACFondWrapper` appear as writable attributes with `setValueAsync`. The proxy's Sync deployments are attached to `StatusACFrontWrapper` and `OperationACSpecialFunctionWrapper`, i.e. front A/C SYNC vocabulary. They do not validate the user's rear 100% special-state interpretation or candidate IHKA byte `0x64`.

## 4. MGU22 HMI findings retained

The production main Climate PBA is `st_car_climate_2023_main_player_haxn.pba`. It instantiates the manual/automatic climate tables, ClimateMenu side sliders and center touch slider. It does not instantiate `LT_Slider_ClimateRound`; the round slider belongs to a separate reusable/demo asset.

The ClimateMenu `Value` chain is:

`main PBA → LT_State_ClimateMenu_8_2 → LT_Slider_ClimateMenu_8_2 → id8_button_bar_slider.Value`.

The button-bar asset has five visual positions and Value-driven progress/glow curves. Its semantic vehicle property remains unknown. The separate ClimateBar slider has an explicit `Temperature` input and is not proof that ClimateMenu `Value` is temperature.

The ClimateMenu `LeftButtonFID` / `RightButtonFID` and manual slider button FIDs route to `eParam_InputSubWidgetFocusId`: they are HMI focus/navigation IDs, not vehicle command IDs.

The HMI resource namespace must remain separate from RAMSES `.res.ids` 128-bit hashes, mesh/effect resource indexes, SOME/IP deployment IDs and RHMI/OAP resource IDs. The five tracked PBA IDs and the 28 HAXN names are not a global HMI registry or complete navigation graph.

The full archive report lists `db/sqltext.db` (57,020,416 bytes) and `db/sqlspeech.db` (67,776,512 bytes), but their raw database bytes are not in the report ZIP. The extracted `version_textdb.txt` identifies `HU_ID8_2025-07_A530_KW46X_060525_1308`. The 410 text-resource files extracted into the report do not constitute a complete TextDB dump. The global FID/TextDB/icon registry therefore remains unresolved.

## 5. Corrections applied in this checkpoint

1. Corrected the app README and `main.js` header: the app is not purely read-only. It performs read-only UDS identification and contains a separately isolated experimental IHKA RoutineControl writer.
2. Corrected the signal-monitor notes: SOME/IP climate monitoring remains read-only, but the application also has a separate diagnostic writer.
3. Replaced the obsolete claim that the raw climate proxy DSOs were unavailable with their recovered SHA-256/build-ID provenance and the rear-zone symbol findings.
4. Updated the button-bar inventory note: the original inventory remains metadata, but the separate 2026-12-01 research bundle contains the 14 raw files and all 14 match the inventory hashes.
5. Tightened the SYNC prerequisite so only an accepted 0%, 35% or 70% reference position satisfies the guard.

## 6. Research plan — next steps

### P0 — finish the diagnostic contract before any vehicle actuation

1. Obtain/inspect the exact `IHKA_G05` SGBD routine definition corresponding to the backed-up `IHKA4` CAFD and compare the argument/result tables with the existing `A122/0x17` reconstruction.
2. Map the exact ISTA actuator test to the routine selector and result fields. Establish whether the request is start-only, whether it requires stop/result requests, and the precise positive-response layout.
3. Open exact target CAFD `00007083_032_083_011` in E-Sys launched through OpenLauncher, using the user's own PSdZData; inspect/export the complete `30A0 AirConditioning` group (function names, byte ranges, masks, value labels). Search the decoded result for `AIC_FOND_SCHICHT_POT`, then cross-check other BDC/IHKA CAFDs. Do not infer the owning ECU or value semantics from the parameter name alone.
4. Keep SYNC disabled for target-car use until the physical behavior and `0x64` encoding are independently captured.

### P1 — complete the SOME/IP proxy contract

1. Map `Climate` vs `Climate2` ownership for every rear wrapper.
2. Decode deployment-object constructors and extract service/instance/event/method IDs and versions for `ControlExtendedClimateFunctionalities2Wrapper`, `AirConditionDR/PSStatusWrapper`, `OperationStratificationSeatHeatingWrapper`, rear climate wrappers and ClimateMaster `OperationZone` / `TemperatureStratification`.
3. Decode the exact serialization order, primitive widths and enum values for `StatusClimateFond`, `ControlClimateFond`, `StatusACFond2` and `ControlACFond`.
4. Only then add optional raw watchers to `app.json` and `main.js`.

### P2 — correlate the OEM HMI to live climate data

1. Trace Hmi8 `ClimateApplet` / `ClimateAppletServices` / `CarClimatePublish` through the plugin implementation and provider.
2. Map `ClimateMenu.Value` and `Text` to their actual provider data, without assuming fan speed or temperature.
3. Build the HAXN-to-activity registration graph from exact `createActivities()` evidence.
4. Recover the full TextDB/icon/FID registry if the raw database and HMI resource files become available.

### P3 — validate and normalize on the target G31

1. Capture live `ClimateMaster.statusTemperature` and rear proxy status payloads with each zone at distinct setpoints.
2. Change one rear control at a time and correlate the UI, payload and physical state.
3. Confirm rear zone identifiers and all units/enums before normalizing the app state.
4. Run the actuator test only while stationary, with a known safe state, raw request/response logging and physical observation.

## 7. Current blockers and explicit unknowns

- Full verbatim text of every numbered IHKA conversation (1–30) was not available in this retrieval context; this document is a source-based consolidation, not a fabricated transcript index.
- Exact SGBD/CAFD routine result-field mapping is not captured on the target car.
- The rear flap's 0–70% mapping and SYNC=100% remain user-observed working semantics; their UDS byte encoding is not validated.
- `AIC_FOND_SCHICHT_POT` is present by name in a public BDC_BODY2 parameter list, but no matching BDC_BODY3 function/value is established. OpenCAFDMap identifies `00007083 / 30A0 AirConditioning` only at group level; its compressed `untrimmed` pack is a name/layout pack, not a complete CAFD/FDL. The exact function and byte layout must be recovered by opening CAFD `00007083_032_083_011` with OpenLauncher plus the user's own PSdZData, or by obtaining an exact-version CAFD definition. The name is not present in the MGU HMI PBA string index or focused climate payload.
- SOME/IP IDs, enum values and exact field serialization for rear climate and stratification structures remain unresolved.
- ClimateMenu `Value` provider remains unresolved.
- The global HMI FID/TextDB registry and complete native activity graph remain unresolved.
