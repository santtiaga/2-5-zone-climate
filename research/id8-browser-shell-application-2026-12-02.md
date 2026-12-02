# Applying recovered ID8 shell research to the browser preview (2026-12-02)

## Implementation

Applied the recovered scene-graph and component findings to `web-preview/mgu22-native-shell.html` on `main`, keeping the vehicle app/runtime code untouched.

### Applied findings

- Replaced the previous fan navigation state rule with the actual separate assets: `icon_Fan_V01.png` for inactive and `icon_Fan_filled_V01.png` for selected.
- Added an application-stage lighting treatment with layered radial light pools over a graphite base, inspired by the `id8_Background_Stage` shader interface. This is a browser approximation; it does not claim to reproduce the proprietary shader equations.
- Kept the main app surface, inner climate panel, rail panels, component surfaces, edges and highlight/shadow treatments as separate CSS layers, reflecting the separate panel, tile, edge, corner and shadow branches recovered from the PBW/scene graphs.
- Applied restrained one-pixel edge/highlight treatments and reduced card-like rounding to better match the authored ID8 panel construction.
- Preserved the existing page structure, climate simulation interactions, diagnostic screens, responsive layout and keyboard navigation.

## Browser preview

The existing GitHub Pages workflow deploys `web-preview/` on pushes to `main`. The updated page is:

`https://santtiaga.github.io/2-5-zone-climate/mgu22-native-shell.html`

Commit applying the preview changes: `cf37a70ea801ac62e919f4d9d424fd84bb275766`.

## Verification boundary

The change is committed. A GitHub Pages deployment run must complete successfully before the live URL can be treated as updated. Visual inspection in a real browser is still required; CSS layer approximations are not pixel-exact reconstructions of the MGU22 runtime materials.

## Next refinement

1. Replace CSS-only panel details with extracted OEM texture/geometry assets where licensing and browser delivery permit.
2. Recover exact CTM vertex coordinates and PBW/PBA parameter joins, then tune the CSS geometry against those values.
3. Add a screenshot-based comparison at the MGU panel aspect ratio (1920×720) and responsive desktop/mobile sizes.
