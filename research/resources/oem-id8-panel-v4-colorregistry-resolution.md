# ID8 Panel V4 color-token resolution — provider and payload evidence

**Status:** exact shader-uniform / PBW token-name dependencies are confirmed for PanelBasic, SelectionBar and Functionbar. The actual V4 RGBA registry payload is **not present** in the recovered binary artifacts currently available; no color values are inferred.

**Source build:** RAMSES 27.0.140, GitHash 30966.
**Primary source:** `Archive_id8_panel_.zip` and the extracted `mgu22-oem-panel-payloads-extracted.zip`.
**Cross-check source:** nested `mgu22-global-id8.zip` in `mgu22-id8-all-applet-pbas.zip`.
**Color registry LFS pointer evidence:** `export/pbw/colorregistry.pbc` SHA-256 object `c3bef988c9b68971727a282b78b3632f7fee55a08695065385875a1542f23214`, declared size 43,118 bytes; `export/pbw/VEHICLE_BMWAG_colorregistry.pbc` object `ff598d3c2e768a8b7803935e1b01e16ce676a84738857bfb5cb45043c6437603`, declared size 2,889 bytes. The archive contains Git LFS pointer text for these two files, not their binary payloads.

## 1. Confirmed token dependencies

These are literal strings extracted from the corresponding source `widget.pbw` files. They are not RGB values.

### PanelBasic — `id8_panel_basic/widget.pbw`

| Shader uniform / role | V4 token |
|---|---|
| Panel mask base / neutral channel | `CONTENT_CID_SECONDARY_GREY_V4` |
| Panel mask mid channel | `CONTENT_CID_PRIMARY_GREY_V4` |
| Panel mask high channel | `Content_Panel_P2_V4` |
| Top and bottom triangle first color | `Content_Triangle_T1_V4` |
| Top and bottom triangle second color | `Content_Triangle_T2_V4` |
| Edge first color | `Content_Panel_Edge_E1_V4` |
| Edge second color | `Content_Panel_Edge_E3_V4` |
| Shadow materials | `Black_V4` |

The PBW also contains legacy token names (without `_V4`) for several of the same materials. Their coexistence establishes that both token families are serialized in this widget; it does not prove which provider/version wins at runtime. The graph contains explicit V4 token strings at the shader-input locations listed above.

### Functionbar — `id8_panel_functionbar/widget.pbw`

| Shader uniform / role | V4 token |
|---|---|
| Main panel color A | `Content_Panel_P1_V4` |
| Main panel color B | `Content_Panel_P3_V4` |
| Main panel color C | `Content_Panel_P2_V4` |
| Triangle first color | `Content_Panel_Triangle_T1_V4` |
| Triangle second color | `Content_Panel_Triangle_T2_V4` |
| Edge first color | `Content_Panel_Edge_E1_V4` |
| Edge second color | `Content_Panel_Edge_E3_V4` |
| Shadow layers | `Content_Global_Shadow_V4` |

The panel shader's A/B/C channel roles and the PBW token-to-uniform connections are recorded in the material reconstruction report. The first- and second-level shadow branches are separate graph inputs; both reference the global shadow token but receive distinct opacity controls.

### SelectionBar — `id8_panel_selectionbar/widget.pbw`

| Material / role | V4 token |
|---|---|
| Main panel | `Content_Panel_P1_V4`, `Content_Panel_P2_V4`, `Content_Panel_P3_V4` |
| Widget surface | `Content_Panel_Widget_W3_V4` |
| Triangle colors | `Content_Panel_Triangle_T1_V4`, `Content_Panel_Triangle_T2_V4` |
| Edge colors | `Content_Panel_Edge_E1_V4`, `Content_Panel_Edge_E2_V4`, `Content_Panel_Edge_E3_V4` |
| Selection bar states | `Content_Panel_SelectionBar_S1_V4`, `Content_Panel_SelectionBar_S2_V4`, `Content_Panel_SelectionBar_S3_V4` |
| Shadow | `Content_Global_Shadow_V4` |

The PBW also contains the legacy names without `_V4`. Its graph routes player/list color faders and V4 color tokens into separate shader uniforms. Preserve those dynamic inputs; replacing them with fixed CSS colors would remove state-dependent material behavior.

## 2. What the registry files actually establish

The extracted panel package includes these files under `export/pbw/` as Git LFS pointers:

- `colorregistry.pbc`: object SHA-256 `c3bef988c9b68971727a282b78b3632f7fee55a08695065385875a1542f23214`, 43,118 bytes.
- `VEHICLE_BMWAG_colorregistry.pbc`: object SHA-256 `ff598d3c2e768a8b7803935e1b01e16ce676a84738857bfb5cb45043c6437603`, 2,889 bytes.
- Additional theme-specific `colorregistry_*.pbc` files are also LFS pointers in that export.

The separate nested global archive contains actual binary files:
- `ivi/common/id8/widget/system_colorregistry.pbc` (253 bytes), whose visible entries are generic system colors such as `COLOR_BLACK`, `COLOR_BLACK_TRANSLUCENT`, `COLOR_BLUE` and `COLOR_GREEN`. It does not contain the panel V4 token names.
- `ivi/common/id8/widget/VEHICLE_CARPAINT_colorregistry.pbc` (76,737 bytes), a car-paint registry with `CARPAINT_*` entries; it is not the panel content registry.
- `applet/all/colorconfigurationapplet/hmicolorconfiguration.pba` and `applet-xml/colorconfigurationapplet.xml`. The XML identifies ColorConfigurationApplet as AppletId `0x42`; it establishes that a color-configuration applet exists, not that it owns the panel V4 registry values.

A scan of the available nested archive for the exact strings `Content_Panel_Edge_E1_V4` and `Content_Global_Shadow_V4` found them in panel widget PBWs, but not in the two actual PBC binaries above. The two required registry payloads are absent from the hydrated source set; the LFS pointer files are not valid substitutes for decoded registry data.

## 3. Conclusions and non-conclusions

**Confirmed:**
- The three panel PBWs explicitly reference V4 token names at shader inputs.
- The Functionbar and SelectionBar use distinct panel, edge, triangle and shadow token families; PanelBasic additionally uses the CID primary/secondary grey tokens and `Black_V4`.
- Legacy and V4 token names coexist in the serialized PBWs.
- The export references a base color registry and a BMW vehicle registry by exact LFS object IDs and sizes.
- The hydrated generic system and car-paint registries do not define the panel V4 keys.

**Not confirmed:**
- The actual RGBA/linear color values for any of the panel V4 keys.
- Whether the base `colorregistry.pbc`, `VEHICLE_BMWAG_colorregistry.pbc`, or a runtime-selected theme registry owns each key.
- Runtime precedence/fallback behavior between V4 and legacy token names.
- The exact active theme/vehicle variant registry selected on a given MGU22 build.

Do not sample colors from a screenshot and label them as exact registry values. Do not treat similarly named non-V4 keys as valid substitutes.

## 4. Next evidence required

1. Obtain the actual LFS objects for the two registry pointers above (or a filesystem export in which those PBCs are hydrated).
2. Decode the PBC wire format and enumerate token → color entries with channel encoding and color-space metadata.
3. Join the provider/variant selection from the HMI configuration to the exact base and vehicle registries.
4. Resolve the legacy/V4 precedence from runtime lookup behavior or explicit source configuration.
5. Only then bind the exact token values into the three panel material renderers.


## Additional archive recovery sweep — 2026-12-05

A deeper scan was performed across the available Library archives, including nested ZIPs, rather than only checking the original panel export.

- mgu22-oem-panel-payloads-extracted.zip contains the four expected panel registry paths, but each entry is a 130-byte Git LFS pointer text file, not a hydrated PBC payload.
- The pointer set retains the same target object sizes/OIDs documented above: colorregistry.pbc (43,118 bytes), VEHICLE_BMWAG_colorregistry.pbc (2,889 bytes), colorregistry_Sport.pbc (30,648 bytes) and colorregistry_Adaptive.pbc (32,478 bytes).
- mgu22-id8-all-applet-pbas.zip, mgu22-id8-seat-assets.zip and dist.zip were scanned recursively through nested ZIPs. Their only hydrated color-registry PBCs are system_colorregistry.pbc and VEHICLE_CARPAINT_colorregistry.pbc; neither supplies the target panel V4 aliases.
- mgu22-applet-descriptor-recovery.zip and mgu22-hmi8-elf-analysis.zip contain no additional colorregistry PBC payloads.
- The export checksum manifest identifies the extraction source as ref work/mgu22-native-climate-shell and root MGU22_filesystem/extracted/swfk_0000a6b1_007_023_004/rootfs/id8. The corresponding guessed rootfs path is not present as a fetchable file in that GitHub branch, so it does not resolve the LFS objects.

This sweep confirms that the actual V4 RGB provider values are still unavailable in the currently indexed archives. The PBW token aliases and PBX fallback colors remain exact, but they must not be substituted for the missing registry values.
