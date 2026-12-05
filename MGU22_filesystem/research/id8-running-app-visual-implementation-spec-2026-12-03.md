# ID8 running-application visual implementation specification — 2026-12-03

## Purpose

Convert the recovered MGU22/ID8 source evidence into an implementation contract for the browser-based Native Shell. This is a synthesis of existing decoded source reports, not a claim that every shader or runtime binding is now reproduced. Scope is the visual language of running applications. Start Menu, launcher tiles and their card system are explicitly out of scope.

## 1. Application frame: composition and ownership

The reusable running-app frame should be represented as independent layers with independent state:

1. **StageBackground** — global stage illumination behind the app. It is not the app panel and must not be baked into the content surface.
2. **Titlebar** — shared title area and proxy/focus behavior.
3. **Applet content** — app-specific controls, lists, graphics and data.
4. **SelectionBar** — optional navigation row with its own panel material, back-area geometry, cursor/focus state and count-dependent layout.
5. **Controlbar / Functionbar** — optional action area with its own material, level structure and button/control variants.
6. **Statusbar / popup / overlay / banner** — separate optional surfaces, not children visually painted into the main panel.

This layering is confirmed by cross-applet PBA evidence from Seat Settings and Equalizer, plus shared PBW contracts. The climate applet is a useful consumer example, not the source of a universal frame design.

## 2. Surface taxonomy: do not flatten the material system

| Layer / component | Source material family | Browser implementation rule |
|---|---|---|
| Global stage | StageBackground / id8_Background_Stage | Separate renderer behind app chrome; explicit stage type, masks, palette, dim and opacity inputs |
| Basic app surface | id8_panel_basic | Use RGB mask + material layers/noise/geometry model; not a screenshot texture |
| SelectionBar | id8_panel_selectionbar | Own surface instance and navigation state |
| Functionbar | id8_panel_functionbar | Own surface instance; never substitute Toolbelt |
| Toolbelt / Toolbelt 8.2 | distinct deliveries | Keep as separate component variants |
| Statusbar | id8_panel_statusbar | Independent strip/material |
| Popup / overlay | separate deliveries | Separate z-layer and geometry; don't fake with a generic translucent rectangle |
| Color picker | id8_colorbackground | Use only for the three-color picker/card treatment, never as the global stage |

PanelBasic's visible appearance is assembled from mask channels, material colors, noise, alpha/transparency and separate body/corner/edge/shadow geometry. Its corners respond to widget dimensions and minimum-size/visibility parameters. This means a single CSS gradient or rounded rectangle cannot represent the OEM material faithfully.

## 3. StageBackground: first renderer contract

The recovered StageBackground selector graph exposes Home, List, Player and Dimmed outputs selected from StageType (including list/default equivalence). The separate stage delivery contains Standard, MainMenu, Tablestack and Dimmed modes, six Content_Background_B1…B6 palette names with V4 variants, three floor-spot bitmap inputs, and a shader interface for base colors, glow, spot colors, size/UV, intensity, list/player mix, dim and opacity.

For the running-app baseline:

- Start with the **Standard** composition, not MainMenu or Tablestack.
- Keep stage type and stage delivery mode as separate inputs; they are not interchangeable enums.
- Preserve the three masks as independent texture inputs.
- Keep glow, Home spot and Player/List spot as separate compositing contributions.
- Keep dimming and opacity as independent controls.
- Treat CSS/radial lighting as a clearly marked fallback until the GLSL port and reference comparison are complete.

Do not invent numeric palette values or bind DIDUI PTC tokens to HMI StageBackground merely because their names look related.

## 4. Navigation and action bars

### SelectionBar

The common widget graph confirms:
- back-area mode changes left-arrow border offset and width;
- arrow visibility depends on distance-to-focus, no-stack-consumer focus and menu-dock focus;
- a statusbar back-arrow path depends on the global enable and whether left shift is possible;
- geometry is tied to global back-area width, statusbar height and climate-area height;
- panel mode distinguishes Default/List/Player contexts;
- button layout has a five-element branch driven by visible element count.

Implementation requirements:
- Keep back-area, arrow, statusbar-back-arrow, cursor and button row as separate sub-elements.
- Derive the number and spacing of buttons from visible item count; do not hardcode a four-button climate layout as universal.
- Keep active/focused/selected as distinct state concepts.
- Do not automatically swap outline icon to *_filled on selection. The regular icon button PBW does not prove a selected-image input; parent SelectionBar owns cursor/focus/active-path state. Use filled variants only when the exact consumer/state binding is confirmed, otherwise prefer the confirmed focus/cursor treatment.

### Functionbar / Controlbar

The common graph confirms distinct panel modes (including ParkPlayer, WeatherView, functionbar and functionbarNoShadowEars), width variants, second-level activation, map/video transparency modes and transition positioning. Button contracts distinguish small/large external size and Checkbox/Radio/OnOffSwitch selection types.

Implementation requirements:
- Keep first-level and second-level bars separate.
- Keep Functionbar separate from Toolbelt.
- Model button size and selection type as component inputs.
- Preserve mode-specific panel type/transparency and transitions rather than applying one generic bottom bar.

## 5. Typography, iconography and controls

- Use TextClass/Textflat-style roles rather than one global text style. Source contracts include font size/style, line height, baseline, line count, alignment, cutting, opacity and scroll fade.
- Treat BMW Type Next metadata as a family lead; proprietary font binaries are not yet loaded by the browser preview. Do not claim exact font parity until the font is available and checked.
- Keep icon classes separate: default/compact, menu-large, ID8_2-large, HUD, status and speller. A menu-large colorful 114×114 icon is not a substitute for a compact SelectionBar glyph.
- Reuse the decoded OEM control models: DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch and TouchFeedback. Their focus, pressed, enabled, checked, opacity, swipe and texture layers should be represented as state, not improvised CSS decoration.
- Maintain evidence levels for every icon mapping. PBA FIDs and package-local 128-bit bitmap IDs are separate namespaces; no direct join is established for the climate fan FID.

## 6. Color provenance

Keep the color systems separate until an actual provider path joins them:
- HMI system_colorregistry.pbc;
- DIDUI colorregistry.ptc and its theme/mode variants;
- per-delivery shader keys, including V4 panel/functionbar/stage keys;
- runtime external-color parameters supplied by proxies/controllers.

A semantic token name alone is not a resolved runtime color. Do not use climate-specific palette values as global app-shell defaults. Do not substitute similarly named PTC tokens for HMI PBC keys without proof.

## 7. Recommended Native Shell implementation order

1. **Frame geometry:** independent stage, titlebar, content, SelectionBar, Functionbar and statusbar layers; optional popup/overlay z-layers.
2. **Material fidelity:** implement PanelBasic mask/noise/body/corner/edge/shadow, then separate SelectionBar and Functionbar material instances.
3. **Stage renderer:** port the recovered StageBackground shader with explicit masks and state; compare Standard state first.
4. **Shared controls:** DirectTouchButton, Checkbox, Radio, OnOffSwitch, TouchFeedback and TextClass roles.
5. **Icon catalog:** map each icon to exact class, source package, dimensions and consumer evidence; do not infer selection behavior from filenames.
6. **Runtime joins:** resolve actual applet StageType, palette providers, panel mode, opacity, focus and selected-state bindings.
7. **Reference validation:** compare screenshots at the target MGU22 aspect ratio and scale; track deviations by layer, not by an overall subjective score.

## 8. Evidence ledger

**Confirmed:** cross-applet frame composition; distinct panel deliveries; StageBackground selector outputs and shader inputs; SelectionBar back-area and five-item layout branches; Controlbar modes/width/selection-type branches; control/icon class families.

**Partially joined:** concrete per-applet stage modes; exact runtime panel palette values; functionbar and selectionbar external-color providers; numeric text metrics/font weights; active icon resource selection.

**Hypothesis / do not hardcode:** fan outline-to-filled as selected transition; generic universal color palette; one global CSS gradient as StageBackground; one rounded rectangle as every panel family.

## 9. Research source reports

- `id8-application-visual-system-source-reconciliation-2026-12-03.md`
- `id8-stagebackground-runtime-interface-followup-2026-12-03.md`
- `id8-panelbackground-type-asset-joins-2026-12-03.md`
- `id8-shared-app-chrome-widget-contracts-2026-12-03.md`
- `id8-shared-widget-pbw-logic-joins-2026-12-03.md`
- `id8-functionbar-shader-pbw-color-joins-2026-12-03.md`
- `id8-application-pba-cross-check-2026-12-03.md`
- `id8-shared-control-primitives-and-assets-2026-12-02.md`
- `id8-text-color-classes-and-colorbackground-asset-2026-12-02.md`
- `id8-pba-concatenated-record-parser-and-full-fid-consumer-trace-2026-12-02.md`

## Scope note

This specification does not change the Native Shell branch or deployed GitHub Pages. It records a source-grounded implementation plan on the research branch only.
