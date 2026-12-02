# MGU22 application panel and StageBackground Content colors — 2026-12-02

## Scope

This pass resolves the numeric color values referenced by the generic ID8 application panel assets and the StageBackground asset. It is restricted to internal application UI. Start Menu, tile/launcher visuals, MenuDock and Toolbelt remain excluded as style references.

The static source is the DIDUI BMW registry family under:

`/usr/share/didui/bmw/id8/widget/colorregistry*.ptc`

The files are text protobuf-style records, not opaque binary blobs. Each mode-specific record has a `key`, `type = TEColorDefinitionType_Color`, a 32-bit `Color` integer and an explicit `colorMode` string.

The extraction was performed by GitHub Actions run [46830045300](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46830045300), artifact ID `15578898388`. Downloaded artifact SHA-256: `a4c77a76feada06937e850f72f5ab9188171bd164c139e650ab843be7eeaa2e1`.

## 1. Registry family and coverage

The DIDUI BMW registry set contains:
- `colorregistry.ptc`: 948 color definitions, no per-record `colorMode` field;
- eight mode-specific files — `Adaptive`, `Artmode_01`, `Efficiency`, `Joy`, `MPA`, `Relax`, `Silent`, `Sport` — each containing 610 color definitions, and every parsed definition carries the matching `colorMode` string.

The generic base file does **not** define `Content_Panel_P1/P2/P3` or `Content_Background_B1..B6`. Those required keys are defined by the mode-specific files. All 610 records in each mode-specific file carry a `colorMode` string matching the file's suffix. This establishes tagged palette variants, but it does not establish which colorMode a particular head unit has selected at runtime. The Color Registry Inspector client transports `colorMode` with edited records, but its source does not contain the vehicle's active-mode selection logic. Treat `Adaptive` as one fully resolved reference palette, not as a proven universal default. The base file does contain:
- `Content_Primary_Grey = 0x3E454CFF` (`#3E454C`);
- `Content_Global_Shadow = 0x000000FF` (`#000000`).

Do not replace the per-mode panel/background palette with values from `system_colorregistry.pbc`: that separate registry contains only generic system colors.

## 2. Packed color format

The 32-bit values decode as `RRGGBBAA`; in the data JSON the channels are represented as `[red, green, blue, alpha]`.

The ordering is consistent with the named semantic entry `Content_CCP_Orange_1 = 0xFF782CFF` (RGB `#FF782C`) and with the Color Registry Inspector's independent `r`, `g`, `b`, `a` fields. The low byte is alpha; entries such as `Content_Panel_Status_Dim_D2 = 0x000000BF` demonstrate non-opaque alpha.

Hex values in this report omit alpha for conventional CSS RGB display, but the JSON preserves the full eight-digit RGBA value.

## 3. Generic application panel palette

Combining the previously decoded widget-asset bindings with these registries gives the actual profile-dependent face colors.

For the `Adaptive` colorMode:
- Basic panel material: `u_ColorA ← P1 = #151C25`, `u_ColorB ← P3 = #212B39`, `u_ColorC ← P2 = #1B232E`.
- Popup panel material: `u_ColorA ← P3 = #212B39`, `u_ColorB ← P2 = #1B232E`, `u_ColorC ← P1 = #151C25`.

The order is intentionally different between the Basic and Popup panel assets. It should be preserved rather than normalized into one shared three-color order.

### Mode-dependent panel face values

| colorMode | P1 | P2 | P3 |
|---|---|---|---|
| Adaptive | `#151C25` | `#1B232E` | `#212B39` |
| Artmode_01 | `#151C25` | `#1B232E` | `#212B39` |
| Efficiency | `#161A1F` | `#1B232E` | `#212B39` |
| Joy | `#151C25` | `#1B232E` | `#212B39` |
| MPA | `#1B232E` | `#1B232E` | `#1B232E` |
| Relax | `#151C25` | `#1B232E` | `#212B39` |
| Silent | `#151C25` | `#1B232E` | `#212B39` |
| Sport | `#0A0A12` | `#1F2232` | `#272B45` |

This establishes that panel face colors are not a single hard-coded ID8 palette. P1/P2/P3 are profile-dependent. Among the eight files checked, most modes keep the same graphite face sequence; MPA collapses all three faces to one shade, Sport shifts all three darker/bluer, and Efficiency changes P1.

### Generic panel accents

The following values are identical across all eight mode-specific registry files:

| Content key | RGBA hex | RGB |
|---|---|---|
| `Content_Panel_Focus_P4` | `#41474FFF` | `#41474F` |
| `Content_Panel_Triangle_T1` | `#101317FF` | `#101317` |
| `Content_Panel_Triangle_T2` | `#161A20FF` | `#161A20` |
| `Content_Panel_Edge_E1` | `#2C3137FF` | `#2C3137` |
| `Content_Panel_Edge_E2` | `#CFE7FFFF` | `#CFE7FF` |
| `Content_Panel_Edge_E3` | `#3B4E64FF` | `#3B4E64` |
| `Content_Panel_Edge_E4` | `#324157FF` | `#324157` |
| `Content_Panel_Edge_E5` | `#35455CFF` | `#35455C` |
| `Content_Panel_Edge_E6` | `#586C82FF` | `#586C82` |
| `Content_Panel_Edge_E7` | `#7D97B4FF` | `#7D97B4` |

This matches the generic asset contracts already decoded:
- Basic panel uses P1/P3/P2 plus triangle T1/T2 and edge E1/E3.
- Popup panel uses P3/P2/P1, triangle T1/T2 and edge E1/E2/E3/E6/E7.
- Popup shadow references `Content_Global_Shadow`, which is opaque black in the base registry.

Within the 36 panel/background keys present in every mode file, the only other profile-varying panel key is `Content_Panel_ClimateArea_Panel`. That is a climate-specific surface and is not used to define the generic internal-application panel style.

## 4. StageBackground values by colorMode

The StageBackground scene shader previously decoded maps:
- `u_ColorA ← Content_Background_B1`;
- `u_ColorB ← Content_Background_B2`;
- `u_ColorGlow ← Content_Background_B3`;
- `u_Color_Spot_B ← Content_Background_B5`;
- `u_Color_Spot_A ← Content_Background_B6`.

The PBW also declares B4 and a V4 wrapper, but no material uniform in the inspected scene binds B4. B4 is recorded as a palette value without claiming it contributes to this specific scene's visible output.

| colorMode | B1 | B2 | B3 | B4 (declared, unbound) | B5 | B6 |
|---|---|---|---|---|---|---|
| Adaptive | `#020810` | `#3A577A` | `#B1CAF3` | `#D9E1F1` | `#3C6C9D` | `#AFD7FF` |
| Artmode_01 | `#000000` | `#3501B2` | `#4AA8B6` | `#D9E1F1` | `#C869FC` | `#7D44C9` |
| Efficiency | `#051015` | `#3C5567` | `#AAC2CB` | `#D9E1F1` | `#AAB7B1` | `#545046` |
| Joy | `#0A0E1B` | `#14ACC4` | `#1C2E54` | `#3C9B9D` | `#7AD3F0` | `#7AFEFD` |
| MPA | `#0A0E1B` | `#2D4861` | `#1C2E54` | `#3C9B9D` | `#76A7C8` | `#ABBFCC` |
| Relax | `#0F111D` | `#517074` | `#7A9B9C` | `#D9E1F1` | `#A7CECA` | `#FFAD5A` |
| Silent | `#020810` | `#151D32` | `#1B2339` | `#E42084` | `#414F75` | `#384369` |
| Sport | `#000000` | `#141A42` | `#221D4F` | `#3F4586` | `#141A42` | `#15154F` |

The StageBackground palette is therefore much more mode-sensitive than the generic panel edge/triangle accents. A reconstruction should use the registry for the active `colorMode`, not hard-code the Adaptive stage colors as universal.

## 5. Runtime inspectors expose a way to resolve live values

The same filesystem extraction contains the source for two HMI Web Inspectors. Their JavaScript establishes the following WebSocket interfaces:

### Color Registry Inspector

- Endpoint: `ws://<HMI-host>:8079/ColorRegistryWS`.
- On connect it sends `getColorGroups` with an empty object.
- Opening a group sends `getColors` with `{name: <group-name>}`.
- The returned records are rendered with `name`, `color` and `colorMode`.
- Editing a color sends `changeColor` with `{name, color: {r,g,b,a}, colorMode}`.

### Const Registry Inspector

- Endpoint: `ws://<HMI-host>:8079/ConstRegistryWS`.
- On connect it sends `getConstRegistryEntries` with an empty object.
- It receives `sendConstRegistry` containing the registry entries.
- Editing a value sends `changeConstEntry` with `{name, value}`.

This is a valuable runtime-retrieval path. The current research used only the static source files and did not connect to a live head unit; no write command was sent.

## 6. Panel geometry tokens remain unresolved

The shared `system_constants.pbconst` extracted with the common ID8 widget package contains 129 named entries. It defines generic shadow properties such as `GlobalShadowStrength`, `GlobalShadowOffsetX`, `GlobalShadowOffsetZ` and `GlobalShadowBlurKernelSize`. It does **not** define the page-shell tokens found in `PanelBackground.pbw`:

- `List_Panel_CornerSizeZ`;
- `Global_Panel_ShadowWidth`;
- `Global_Panel_ShadowStrength`;
- `Global_PopupOverlay_Panel_CornerSizeZ`;
- `Global_PanelNavigationTransparency`.

The generic `GlobalShadowStrength = 2.0` is a different symbol from `Global_Panel_ShadowStrength`; do not substitute it. Likewise the Basic panel asset defaults (`ShadowWidth=50`, `ShadowStrength=0.7`) are overridden by the parent wrapper's symbolic inputs, so they are not final rendered values.

The runtime Const Registry Inspector is now the evidence-backed next source for these unresolved numbers. Static .pbconst defaults alone do not close this join.

## 7. Data and source hashes

Machine-readable extract:
`docs/data/oem-id8-content-colorregistry-app-palettes-2026-12-02.json`

It records all eight profile palettes for P1/P2/P3 and B1–B6, invariant generic panel accents, base-registry shadow/primary-grey values, source hashes and color encoding notes.

DIDUI BMW registry SHA-256 values:
- `colorregistry.ptc`: `6f6988c65373cf1520a80231f2c15c088d6f315815478a6a6a2b71df5a5bca90`
- `colorregistry_Adaptive.ptc`: `cad439036d044bd6ce3b1bf34a33c1781145aaa103db105fb1959b84eb97f964`
- `colorregistry_Artmode_01.ptc`: `b700530251866a626a77c3c28093fe4e4254f002f198bccb7eccfcc621a90b7c`
- `colorregistry_Efficiency.ptc`: `e103b71ee6193bc55e62eafba687144608d25a1462e8ddc4b645342176691f06`
- `colorregistry_Joy.ptc`: `b0a9256327c5a2a440c750ed9b8ae485d43953f0409694c314151a8e6b2f0fc7`
- `colorregistry_MPA.ptc`: `0cf8ec4990246449a7442aba311c31034dceae379050b91b9fadd90af44c3510`
- `colorregistry_Relax.ptc`: `1d05c75d5673570e16ffd7819dc12155ae0bab3f5e27795f3a80eb2fa9274eb4`
- `colorregistry_Silent.ptc`: `e40cf9f662c7ba921542d9259e5d16168b2b4c7eace79ec53ba22b7492687e91`
- `colorregistry_Sport.ptc`: `2abd7273e24ff3a59089aba69e01e8a7bddba2d8326293b9609c94c9310d73e5`

No runtime screenshots were used. The result is a source-derived color/token map, not a pixel-complete page reconstruction.
