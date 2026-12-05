# Automatic vehicle identification

The app builds a vehicle profile on startup without asking the owner to export or copy the SOME/IP master catalog.

## Runtime path

1. The app manifest declares the optional BMW InternalTasu SOME/IP interface.
2. MainApp generates the app-local SOME/IP proxy configuration and ACL from the vehicle's own /etc/oap/someip/someip-interfaces.json catalog during installation.
3. The app uses the App Kit ReadOnlyDiag transport to send the functional UDS request 22 F1 50 and collect responding ECU addresses and SGBD indices.
4. It tries 22 F1 90 on a short, prioritised list of discovered ECUs and validates the 17-character VIN response.
5. The profile is displayed in System information. The VIN is kept in memory only; it is not written to the app data directory or transmitted elsewhere.

## Safety boundary

ReadOnlyDiag is imported from the pinned App Kit runtime. It permits only UDS ReadDataByIdentifier (0x22) and OBD read services (0x01, 0x09). Its request validator rejects diagnostic sessions, resets, DTC clearing, security access, writes, I/O control, routines, downloads and other mutating services before they reach TASU.

This profile discovery does not operate IHKA. It does not enable climate write controls and does not validate the candidate IHKA routine documented in ihka-diagnostics.md.

## Compatibility

The app declares both ID7 and ID8 HMI targets. SOME/IP and TASU support still depend on the firmware's app runtime, native bindings, manifest generator and interface catalog. A missing TASU service leaves climate status monitoring available and shows the vehicle profile as unavailable. The app must not infer a model, body, engine or IHKA variant from an unavailable VIN or from an incomplete ECU inventory.

## Development

vehicle_profile.js contains pure VIN and ECU-address helpers plus the injected discovery orchestrator. tests/vehicle_profile.test.js tests valid/invalid VIN replies, address handling, successful discovery and the no-TASU fallback without requiring a car.
