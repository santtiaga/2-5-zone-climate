# Decoded OEM ID8 panel material assets

Decoded from the MGU22 filesystem panel deliveries:
- id8_panel_basic
- id8_panel_selectionbar
- id8_panel_functionbar

Each delivery contains the original decoded bitmap textures, GLSL shader sources, and vertex attribute arrays in geometry.json. Coordinates and shader uniforms remain in OEM source units; do not treat them as CSS pixels.

Exact per-mesh joins from `scene.pbx` material slots to decoded `effects.res` shader programs are recorded in [`scene-material-bindings.json`](./scene-material-bindings.json). The `geometry.json` files contain the decoded vertex attributes and index arrays; `shaders/` contains the original vertex/fragment GLSL; `bitmaps/` contains decoded source textures.
