# MGU22 climate applet — native plugin registration and SOME/IP proxy lead

## Source

The research report extracted the following source file from the original MGU22
filesystem archive:

mgu22_filesystem/ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml

The XML registers five plugin exports for AppletId 0x00000205 (decimal 517):

| Exported symbol | Implemented interface | Version | DebugIdentifier |
|---|---|---|---|
| ClimateAppletServices | hmiplugin::IHmiPluginBundle | 1.0.0.0 | car::climate::ClimatePluginBundle |
| ClimateApplet | IApplet | 1.0.0.0 | car::climate::ClimateApplet |
| CClimateAppletVariantClient | IHmiAppVariantClient | 1.0.0.0 | car::climate::CClimateAppletVariantClient |
| CarClimatePublish | IAppletPublish | 1.0.0.0 | car::climate::CClimatePublish |
| CAppletDeveloperSidPublish205 | IAppletPublish | 1.0.0.0 | CAppletDeveloperSidPublish |

The plugin bundle and variant client have autostartDelay="0". The other entries
do not specify an autostart delay in this XML.

## Why this matters to the slider Value investigation

The production PBA/PBW graph shows how the ClimateMenu child inputs are wired
into visual controls, but it does not identify the upstream producer of Value.
The applet XML establishes that this climate applet is also backed by native
HMI plugin services and two IAppletPublish implementations.

This creates a concrete next layer to inspect:

1. ClimateAppletServices — applet-scoped HMI plugin bundle.
2. CClimateAppletVariantClient — applet/vehicle-variant client.
3. CarClimatePublish — applet publish endpoint.
4. CAppletDeveloperSidPublish205 — additional publish endpoint.

The names suggest likely areas of responsibility, but the XML alone does not
specify their methods, fields, topics, signal subscriptions or data contract.
Do not infer that CarClimatePublish publishes Value or that these components
are the direct source of the slider's input.

## Climate SOME/IP proxy libraries in the source inventory

The full source ZIP inventory lists two native climate-related proxy libraries
under ROOT_rootfs/usr/lib:

| Library | Uncompressed size | CRC32 |
|---|---:|---|
| libde.bmw.infotainment.climate.climatemaster.proxy.someip.so.3.2.3-54.1.1 | 2,615,352 | 1ad10e75 |
| libde.bmw.infotainment.climate.proxy.someip.so.3.2.3-54.1.1 | 1,726,504 | 65235943 |

The corresponding zero-size SONAME/symlink entries are also present in the
inventory. Package metadata is recorded under
ROOT_rootfs/var/lib/opkg/info/ for package versions 3.2.3-54.1.

These are package inventory records, not recovered library bytes. The current
workspace does not contain the original full filesystem ZIP, so neither the
ELF dynamic symbol tables nor embedded strings have been inspected yet.

## Important distinction

There are now three separate layers in the evidence graph:

| Layer | What is confirmed | What remains unknown |
|---|---|---|
| PBA/PBW | Child parameter mappings, UI focus IDs, Value-to-asset input | Upstream live data binding |
| Native climate applet XML | Plugin export names and interface types | Plugin methods and published fields |
| SOME/IP proxy package inventory | Two climate proxy shared-library packages and versions | Service/interface IDs, events, structures and field semantics |

The existence of a climate SOME/IP proxy does not by itself prove which
service or field supplies this particular UI slider.

## Reproduction / next binary inspection

Once the original source ZIP or extracted ROOT_rootfs tree is available:

- inspect the climate proxy DSOs with readelf -d, readelf -Ws and strings;
- inspect the HMI plugin shared objects implementing the XML export names;
- correlate discovered proxy service/event types with the native publish layer;
- only then test whether the ClimateMenu Value input is fed by one of those
  services.

No ECU, service ID, event ID, field unit or vehicle-control command is inferred
from the current XML/inventory evidence.

## External-source check

Exact public searches for ClimateAppletServices, CarClimatePublish,
CClimateAppletVariantClient and the climate proxy library names returned no
relevant source or interface definitions. The current analysis therefore treats
these as reverse-engineering leads, not publicly documented APIs.
