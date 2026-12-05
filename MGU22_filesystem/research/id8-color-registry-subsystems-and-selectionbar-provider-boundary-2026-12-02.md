# ID8 color-registry subsystem inventory and SelectionBar provider boundary — pass 19 (2026-12-02)

## Scope

This pass extended the recursive metadata audit of the committed `ivi_fs` tree (12,682 entries, tree SHA `0a37788f2e57c9bf43697270425c364422715661`). It searched all paths containing `colorregistry`, and cross-checked the native HMI SelectionBar/MenuBar PBW and PBA path presence.

All relevant blobs are Git LFS pointer-sized objects (roughly 127–132 bytes). This pass therefore establishes names, paths, package placement and source boundaries, not decoded payload semantics.

## 1. Two separate color-registry families are present

### HMI widget registry

Under `rootfs/usr/share/hmi/data/ro/common/id8/widget/`:
- `system_colorregistry.pbc`
- `VEHICLE_CARPAINT_colorregistry.pbc`

The previously decoded `system_colorregistry.pbc` from the separate recovered archive contains only generic system colors (BLACK, BLACK_TRANSLUCENT, BLUE, GREEN, RED, WHITE, YELLOW and GRAY25/50/75). It does not expose the missing SelectionBar primary color provider.

### DIDUI / 3D widget color registries

Under `rootfs/usr/share/didui/bmw/id8/widget/` the tree contains nine PTC registry files:
- `colorregistry.ptc`
- `colorregistry_Adaptive.ptc`
- `colorregistry_Artmode_01.ptc`
- `colorregistry_Efficiency.ptc`
- `colorregistry_Joy.ptc`
- `colorregistry_MPA.ptc`
- `colorregistry_Relax.ptc`
- `colorregistry_Silent.ptc`
- `colorregistry_Sport.ptc`

Equivalent PTC registry paths also exist for `bmwm`, `rr`, and guiding UI roots; the mode-specific collection differs by root. The path pattern strongly indicates a distinct DIDUI/widget color-registry layer with theme/mode variants. It is not yet evidence that HMI's `ImportTextClass_ColorAsExternal_Selectionbar_Primary` resolves through these PTC files: the SelectionBar PBW lives under the HMI widget root, and no cross-subsystem import binding has been decoded.

## 2. ColorRegistry web application and update-service package metadata

The filesystem tree also contains:
- `rootfs/usr/share/hmi/data/ro/common/webserver/colorRegistry/`
- `rootfs/usr/share/didui/common/webserver/colorRegistry/`
- corresponding `guidingui/common/webserver/colorRegistry/` directories;
- `rootfs/var/lib/opkg/info/libde.bmw.infotainment.colorregistryupdateservice.stub.someip3.2.3-54.1.{control,list,postinst}`.

This proves the presence of a ColorRegistry web resource tree and an installed-package metadata entry for a color-registry update-service stub. It does **not** prove the API, transport contract, data schema or relationship to HMI text-class imports; all payloads are LFS pointers in this repository view.

## 3. Native HMI navigation source placement cross-check

The committed filesystem tree independently confirms the native HMI files already decoded from the recovered nested archive:
- `rootfs/usr/share/hmi/data/ro/common/id8/widget/LT_Button_SelectionBar.pbw`
- `LT_List_SelectionBar.pbw`
- `LT_State_SelectionBar.pbw`
- `LT_Button_MenuBar.pbw`
- `LT_IconClasses.pbw`
- `ImportTextClass.pbw`
- `LT_TextClasses.pbw`
- `ImportAnimationClass_Tablet_SelectionBar.pbw`
- `ImportMenuBarPanel.pbw` and `ImportMenuBarPanelFadeTrigger.pbw`.

Additional PBA consumers exist in the committed tree beyond the climate applet, including:
- `applet/entmainapplet/entselectionbar.pba`
- `applet/imapplet/browserselectionbar.pba`
- `applet/radioapplet/radioselectionbar.pba`
- `applet/sxmapplet/sxmselectionbar.pba`
- `applet/tvapplet/tvselectionbar.pba`.

These are useful next consumer candidates for a broader native navigation comparison, but their LFS payloads are not available through the GitHub contents API in this pass.

## 4. Updated architectural interpretation

1. Do not merge HMI `.pbc` color registries and DIDUI `.ptc` color registries into one presumed namespace. They occupy different runtime roots and formats.
2. The mode-specific DIDUI PTC family is a promising separate research target for visual theme colors, but not yet a proven provider for HMI SelectionBar text/icon color.
3. The ColorRegistry web application and update-service stub are additional leads for discovering color registry data flow; their actual payloads and APIs remain unread.
4. The HMI SelectionBar primary color import remains unresolved. The generic `ImportTextClass.pbw` provides external-color inputs, but the concrete provider `ImportTextClass_ColorAsExternal_Selectionbar_Primary` is still not recovered as a decoded definition.
5. The regular SelectionBar selected-state evidence is unchanged: no per-instance alternate icon is authored across the 72 instances inspected in the separate full nested archive.

## Next targets

- Locate the implementation/configuration for the ColorRegistry web application and update service from a payload-accessible source.
- Compare PTC registries only within DIDUI and guidingui roots first; do not infer HMI behavior from their names.
- Inspect other applet SelectionBar PBAs (radio, browser, SXM, TV, Connected/Entertainment) once their payloads are accessible, and compare the parent state plus icon/text inputs.
- Continue to seek the actual SelectionBar color provider or its generated class/resource record in the HMI data delivery.

## Evidence boundary

**Confirmed:** path inventory, filenames, root separation, package metadata presence, native HMI PBW/PBA path presence and Git LFS pointer sizes.

**Not confirmed:** PTC contents, webapp/API behavior, update-service implementation, cross-link between DIDUI PTC and HMI text-class colors, or selected-state runtime styling.
