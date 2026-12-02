# MGU22 color-registry joins and native-shell surface application

Date: 2026-12-03  
Target implementation: `work/mgu22-native-climate-shell`  
Research source: `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/didui/bmw/id8/widget/colorregistry.ptc`  
Source SHA-256: `6f6988c65373cf1520a80231f2c15c088d6f315815478a6a6a2b71df5a5bca90`

## Confirmed data

The extracted registry contains 948 entries. The token export records 8-bit RGBA values as RRGGBBAA; this channel order is inferred from the Black and White sentinel values and the raw hex values are retained in the JSON export.

The following semantic groups are directly represented in the registry export:

- Climate hot/cold content colors: `Content_Climate_Hot1/Hot2`, `Content_Climate_Cold1/Cold2`.
- Climate slider background families: neutral N1/N2, cold C1, hot H1.
- Climate slider active backgrounds: neutral N1/N2, cold C1/C2, hot H1/H2.
- Climate slider inactive neutral backgrounds, contour, automatic/manual/manual-selected colors.
- Climate separator strengths S1/S2/S3.
- Generic `Content_Button_Background` and `Content_Primary_Grey`.

Exact CSS values are stored in `mgu22_colorregistry_default_climate_tokens.json`; this report intentionally avoids duplicating the full registry.

## Implementation

Added `web-preview/mgu22-ui-oem-colors.css` and linked it from `web-preview/mgu22-native-shell.html` with a cache-busting query string.

The stylesheet:
- exposes registry-derived values as named CSS custom properties;
- defines semantic selectors for climate slider neutral/cold/hot and active/inactive states;
- maps the explicit button-background token to the PBW-derived DirectTouchButton;
- keeps the button selection geometry separate from the palette;
- leaves ambient swatches data-driven because the current preview values are sample values, not verified OEM channel values.

## Important limits

This is a color-token join, not a complete background/surface reconstruction. The current evidence does **not** establish that the generic application window, pane gradients, card fills, shadows, radii, or global focus color correspond to any one registry entry. The current preview's generic window/pane treatment therefore remains provisional.

The climate slider CSS selectors are semantic hooks for the browser implementation. They only affect matching `.oem-climate-track`, `.oem-climate-thumb`, and `.oem-climate-separator` elements; they do not claim that existing unrelated widgets already use those selectors.

## Next research

1. Join `ColorBackground` PBW parameters to delivery resources, shader uniforms, mesh/quad geometry, and mask/bitmap assets.
2. Recover actual panel/background bitmaps and identify whether they are shared across app pages or widget-specific.
3. Separate confirmed surface layers (base fill, gradient/mask, contour, shadow, focus/selection overlay) from project-authored approximation.
4. Only then replace the provisional global window/pane backgrounds and document each token/resource mapping with evidence.
