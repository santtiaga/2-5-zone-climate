# Hmi8 Climate Applet: XML resource list and provider entry points

## Scope and evidence

This note is based on the user's Hmi8 ELF reports and AArch64 disassembly uploaded on 2026-12-01: Hmi8_elf_metadata.txt, Hmi8_dynamic_symbols.txt, Hmi8_climate_string_offsets.txt, ClimateApplet_init.asm, ClimateApplet_xml.asm, and ClimateApplet_activities.asm. The original Hmi8 binary is not present in this repository; addresses refer to the inspected build only.

## Confirmed entry points

- car::climate::ClimateApplet::onInitialize() at 0x7c62690, size 0x50
- car::climate::ClimateApplet::createActivities() at 0x7c627a0, size 0xae4
- car::climate::ClimateApplet::getAppletXmlFiles[abi:cxx11]() const at 0x7c63284, size 0xbe8
- car::climate::ClimateProvider::ClimateProvider() at 0x7c660e4, size 0xddc

### onInitialize

The disassembly allocates 208 bytes, calls ClimateProvider::ClimateProvider(), stores the returned object pointer at ClimateApplet + 56, destroys a previous object if present, and returns true. This confirms that the provider is managed by the applet object lifecycle.

### createActivities

The function contains repeated isCoded() checks and calls to CHmiAppletBase::addActivity(). The activity set includes the 2023 main player, bar, settings, driver/passenger preference screens, and climate popups/overlays. Coding checks mean this list is not proof that every activity is active on every vehicle.

### getAppletXmlFiles

The function constructs strings from constants in Hmi8 read-only data and appends them to a returned collection. The string-offset report contains 28 distinct resource identifiers under applet/car_climate/:

1. applet/car_climate/climate_haxn
2. applet/car_climate/st_car_climate_2023_bar_haxn
3. applet/car_climate/st_car_climate_2023_sb_haxn
4. applet/car_climate/st_car_climate_2023_main_player_haxn
5. applet/car_climate/st_car_climate_air_recirculation_popup_haxn
6. applet/car_climate/st_car_climate_air_recirculation_info_popup_haxn
7. applet/car_climate/st_car_climate_air_recirculation_small_popup_haxn
8. applet/car_climate/st_car_climate_settings_haxn
9. applet/car_climate/st_car_climate_settings_air_quality_haxn
10. applet/car_climate/st_car_climate_settings_driver_haxn
11. applet/car_climate/st_car_climate_settings_passenger_haxn
12. applet/car_climate/st_car_climate_settings_auxiliary_haxn
13. applet/car_climate/st_car_climate_settings_auxiliary_res_haxn
14. applet/car_climate/st_car_climate_settings_2nd_row_haxn
15. applet/car_climate/st_car_climate_settings_3rd_row_haxn
16. applet/car_climate/st_car_climate_settings_auxiliary_res_disclaimer_haxn
17. applet/car_climate/st_car_climate_settings_air_quality_scent_haxn
18. applet/car_climate/st_car_climate_settings_air_quality_scent_compartment_haxn
19. applet/car_climate/st_car_climate_climatemainplayer_fan_speed_overlay_haxn
20. applet/car_climate/st_car_climate_max_ac_disabled_button_overlay_haxn
21. applet/car_climate/st_car_climate_notifications_startprecondition_overlay_haxn
22. applet/car_climate/st_car_climate_2023_personal_preferences_haxn
23. applet/car_climate/st_car_climate_2023_settings_haxn
24. applet/car_climate/st_car_climate_2023_personal_preferences_driver_haxn
25. applet/car_climate/st_car_climate_2023_personal_preferences_passenger_haxn
26. applet/car_climate/st_car_climate_2023_bar_driver_popup_haxn
27. applet/car_climate/st_car_climate_2023_bar_passenger_popup_haxn
28. applet/car_climate/st_car_climate_2023_max_range_disabled_click_overlay_haxn

These are HAXN resource/bundle identifiers, not filenames ending in .pba or .xml. The method name getAppletXmlFiles is not sufficient to conclude that the returned strings are XML filenames. Their resolution to physical files and any nested PBA/XML manifests remains to be traced.

## Climate service path

The string report contains runtime assertions/messages: bindService(ACTIONURI_CAR_CLIMATE, soil::ServiceStatus::Active) == soil::Result::Success; m_pDevClimateMaster = hmiplugin::get<IDevCarClimateMaster>() must be valid; and No DevClimateMaster. This supports the high-level sequence that the applet/provider binds the car-climate service and obtains the IDevCarClimateMaster plugin interface. Exact binding timing and error paths still require constructor disassembly.

The dynamic symbol table exposes a large DevClimateMaster implementation surface, including getters/status callbacks and setters for air-blow level/style, temperature, distribution, recirculation, AC, seat climate, steering-wheel heating, rear climate, air quality and scent. Symbol names prove code presence, not exact runtime values, units, or UI-to-service mapping.

## Dependency correction

The supplied ELF dynamic metadata lists libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1 as a NEEDED dependency of this Hmi8 build. The displayed NEEDED list does not contain the separate libde.bmw.infotainment.climate.proxy.someip library. Do not treat both previously uploaded proxy packages as direct Hmi8 dependencies.

## Next analysis (no additional upload required to plan)

1. Disassemble ClimateProvider::ClimateProvider() at 0x7c660e4..0x7c66ec0; identify service bind, plugin acquisition, proxy registration, subscriptions and polling setup.
2. Follow DevClimateMaster::set*() and onStatus*() pairs. Start with setAirBlowLevel, onStatusAirBlowLevel, setAirRecirculation, setAirCondSync, onStatusAuto.
3. Inspect CClimateAppletVariantClient::isVariantSetInternal() at 0x7c443c0 to understand variant gating; compare its checks with isCoded() gates in createActivities().
4. Trace HAXN identifiers to bundle manifests/resource directories. Search the filesystem inventory for exact basenames and manifest references; do not assume they are standalone ELF plugins.
5. Only after these joins, connect UI resources to CommonAPI requests/statuses. Keep HMI focus IDs distinct from vehicle command identifiers.

## Resume bookmark

CONTINUE LATER from the Hmi8 ClimateProvider constructor and DevClimateMaster status/request path. The user cannot upload more files at present. Prefer analysis from already uploaded reports, public repository artifacts, and commands whose results can be interpreted locally without requiring another file upload. Do not repeat the broad ELF string scan or re-request the three Hmi8 reports already supplied.
