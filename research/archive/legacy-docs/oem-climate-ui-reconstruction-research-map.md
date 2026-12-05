# MGU22 climate UI reconstruction — parallel research map

## Purpose

This note separates additional UI-reconstruction workstreams from the active Hmi8 ClimateProvider reverse engineering. It is intended to guide progress when no new filesystem files or vehicle captures can be supplied.

## Strong source-derived foundations already available

The main production PBA is `st_car_climate_2023_main_player_haxn.pba`, not the dummy climate applet. Its confirmed visual topology includes:

- automatic and manual climate tables;
- three manual numeric slider positions;
- left/right ClimateMenu sliders and a center touch variant;
- manual airflow/seat buttons and bottom-bar controls.

The main PBA does not instantiate `LT_Slider_ClimateRound`. The round slider remains a separate reusable OEM asset investigation, not the production main-screen control.

The PBA parameter maps establish child-widget contracts and some authored defaults. They do not establish live provider bindings, units, ECU source or whether a value is requested versus reported state. ClimateMenu `LeftButtonFID`/`RightButtonFID` resolve to HMI subwidget focus IDs on decrease/increase controls, not vehicle command identifiers.

The native applet XML and Hmi8 reports establish a separate native layer: `ClimateApplet`, `ClimateAppletServices`, `CClimateAppletVariantClient`, `CarClimatePublish`, and a `ClimateProvider` constructed during applet initialization. The 28 strings returned by `getAppletXmlFiles()` are HAXN resource identifiers under `applet/car_climate/`; they must not be relabelled as literal `.xml` or `.pba` filenames without a resolver trace.

## Parallel workstreams

### A. Reconstruct the page/state/navigation graph

Goal: turn the current list of activities and 28 HAXN identifiers into a graph of screens, overlays, popup states and transitions.

Approach:
1. Treat each HAXN identifier as a resource node and each activity created by `ClimateApplet::createActivities()` as a candidate state node.
2. Join state names to PBA roots and widget instance names, preserving exact names and case.
3. Classify resource nodes into full pages, shared bars, overlays, popups and supporting bundles only when PBA structure supports the classification.
4. Record transitions only from explicit PBA event/action wiring or Hmi8 calls; do not infer transitions merely from similar names.
5. Produce a Mermaid state graph with evidence labels and confidence levels.

Why it matters: the recreation needs more than a static main climate page. It needs correct entry, back navigation, popups, overlays and state-specific controls.

### B. Resolve global text/icon/resource IDs

Highest-value unresolved PBA IDs include text candidate `0x20033340` and icon candidates `0x5000090E`, `0x50000A00`, `0x50000A01`, and `0x50000137`.

Approach:
1. Search the already indexed HMI resource database and text/image registry structures for exact 32-bit IDs, both endian representations where appropriate.
2. Keep HMI FIDs, RAMSES resource IDs, bitmap `.ids` hashes, and SOME/IP deployment IDs as separate identifier namespaces.
3. For each match, record the registry path, resolved localized text or bitmap identity, and all PBA contexts using it.
4. If a global registry is not in the currently recovered payload, record the missing registry class rather than guessing from widget names.

Why it matters: exact icons and labels have a disproportionate effect on pixel fidelity and avoid incorrect semantic assumptions.

### C. Recover the typography and text-layout contract

Approach:
1. Identify text widget classes used by the main PBA and their PBW definitions.
2. Extract font family/resource IDs, point or scene units, alignment, baseline, line height, tracking, truncation and localization inputs where present.
3. Join the text IDs to TextDB/localization resources and compare variants used in main climate, settings and popups.
4. Distinguish authored strings, resource-backed localized strings, and runtime-generated values.

Why it matters: text sizing and baseline placement are among the most visible differences between a close recreation and an OEM-faithful one.

### D. Reconstruct component geometry and state rendering

Approach:
1. Continue with the production components first: automatic table, manual table, ClimateMenu slider, manual slider, button and popup templates.
2. For every component, map PBW input → logic node → model curve/uniform → mesh/texture/shader output.
3. Record coordinate system, pivot, SizeX/SizeZ domains, clipping, opacity and theme-token dependencies.
4. Keep each visual layer independent (base, fill, glow, icon, text, touch feedback, disabled/selected state) so the browser implementation can reproduce state transitions rather than flattening screenshots.

Why it matters: the current work already recovered much of the manual/automatic ClimatePlayer art and the button-bar slider model. A common component contract will let those assets be reproduced consistently.

### E. Separate UI model values from vehicle service values

Approach:
1. Treat PBA input names as presentation-model fields, not ECU signal names.
2. Build an intermediate UI model table: field name, widget consumer, formatting, valid display states, update behavior, source evidence.
3. Join Hmi8 `DevClimateMaster` getter/status/setter pairs to the model only after following actual code paths.
4. Distinguish command requested, command accepted, reported status, availability and transient animation state.

Why it matters: faithful behavior depends on displaying the same state transitions as OEM, not merely wiring a slider to a plausible climate property.

## External research: what can and cannot be reused

### Public RAMSES SDK

BMW Car IT publicly documents RAMSES as an embedded rendering engine with remote 3D composition, OpenGL/glTF/EGL/Wayland/FreeType alignment and custom-shader support. This is useful background for understanding renderer-level concepts such as meshes, materials, textures, shaders, scene composition and font rendering.

However, the public RAMSES SDK is not a public specification for BMW's private MGU22 PBW/PBA/HAXN packaging, resource-ID registry, Climate Applet, or proprietary widget templates. It must not be treated as a decoder for those private formats without demonstrated compatibility.

References:
- https://ramses-sdk.readthedocs.io/en/main/overview.html
- https://github.com/bmwcarit/ramses-sdk

### Public MGU custom-app projects

The public IterioDev/car-apps and cauliflowermossgrape/idrive7-apps projects document the MGU OAP custom-app route: app manifests, RHMI UI descriptions, runtime value updates, SOME/IP catalogs and custom rendering paths. These are useful for understanding the separate OAP app platform and for preview/runtime engineering.

Important boundary: OAP/RHMI custom apps are not the same implementation layer as the native Hmi8 Climate Applet and its HAXN/PBA/PBW resources. Their widget templates and runtime contracts should not be copied as if they were the OEM Climate Applet format.

References:
- https://github.com/IterioDev/car-apps
- https://github.com/cauliflowermossgrape/idrive7-apps

### BMW public 3D model repository

BMW Car IT's `digital-car-3d` repository contains a G05 vehicle model intended for Ramses experimentation. It may help test generic Ramses rendering concepts, but it is a 2018 X5 asset set, not a G31 climate-player cabin illustration. It is not a reliable replacement for the recovered OEM climate-player meshes or bitmaps.

Reference: https://github.com/bmwcarit/digital-car-3d

## Recommended priority order

1. **Global resource-ID resolution** — unlocks exact text and icon identities used by the production PBA.
2. **Navigation/state graph** — turns the 28 HAXN resources and registered activities into a functional page model.
3. **Typography/localization** — improves fidelity across every page and popup.
4. **Production component visual contracts** — closes geometry/shader gaps in the actual page, not the demo round slider.
5. **UI-model to ClimateProvider joins** — makes live behavior and state changes accurate.

## Evidence discipline

Every finding should be labelled as one of:
- **Source-confirmed:** directly present in PBA/PBW/PBX, XML, ELF symbol/disassembly or resource registry.
- **Public-framework context:** documented by public RAMSES/OAP projects but not proof of the private MGU22 applet contract.
- **Inference:** a plausible interpretation requiring a further join.
- **Unknown:** not resolved by the current sources.

Do not infer vehicle semantics from a UI label, widget name, icon shape, HMI focus ID or a CommonAPI symbol name alone.
