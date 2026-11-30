# MGU22 UI design system

## Scope

This document defines the application-wide visual language and screen architecture for 2–5 Zone Climate. It deliberately excludes the detailed OEM reconstruction of the round temperature slider; that work remains isolated in the slider research log and lab.

The target is the BMW MGU22 / iDrive 8 visual language used by the climate application, not the later OS 8.5 QuickSelect redesign. This is an inspired app-level implementation, not a claim of pixel-exact reproduction of proprietary BMW assets.

## Design principles

1. **Quiet hierarchy.** One clear page title, one primary content area, then supporting information. Avoid stacked headings, excessive card nesting and decorative labels.
2. **Dark depth, not flat black.** Use a blue-black base, subtle vertical/radial luminance, graphite surfaces and restrained translucent highlights.
3. **Cool neutral typography.** Main values and labels are near-white; secondary information is desaturated blue-grey. Avoid pure-white body copy everywhere.
4. **Functional colour.** Ice-blue indicates focus, selection and primary interaction. Blue and red indicate cooling/heating only. Amber is reserved for warnings; red for faults.
5. **Geometric restraint.** Thin separators, small bevels and angled/faceted highlights may add depth, but avoid generic rounded SaaS cards, large drop shadows and gradients on every control.
6. **Vehicle-first architecture.** Normal climate operation is the primary screen. Signal monitoring, catalog capture and protocol exploration remain secondary diagnostic destinations.

## Colour tokens

| Token | Value | Use |
|---|---|---|
| background | `#05080D` | Main screen background |
| background lift | `#101923` | Lower/background gradient |
| surface | `#17212C` | Main content surface |
| surface highlight | `#202D39` | Raised / focused surface |
| border | `rgba(207,224,240,.15)` | Primary separators |
| border subtle | `rgba(207,224,240,.09)` | Secondary separators |
| text | `#F2F6FA` | Primary text |
| secondary text | `#9BA9B8` | Supporting labels |
| muted text | `#758596` | Tertiary metadata |
| ice blue | `#79C5EF` | Primary accent, focus, selection |
| ice blue light | `#B0DEF7` | Fine highlights |
| cooling blue | `#4DA9E8` | Cooling indication |
| heating red | `#E45A61` | Heating indication |
| success | `#69C6A5` | Confirmed live/available state |
| warning | `#E7B66E` | Warning only |
| critical | `#EF6C70` | Fault/error only |

The browser preview CSS and the native MGU renderer use equivalent tokens. Minor differences are allowed where the renderer's colour/alpha API requires them.

## Component rules

### Navigation
- Use a single horizontal page strip.
- Selected page: brighter text, subtle surface lift and a narrow ice-blue indicator.
- Unselected pages: quiet secondary text.
- Do not use a permanent left sidebar in the vehicle-facing UI.

### Surfaces and panels
- Main content surface uses a low-contrast graphite gradient and a thin cool border.
- A short angled highlight may identify the upper edge; it must not become a repeated decorative stripe.
- Avoid heavy shadows, large radii and nested cards.
- Diagnostic data can use simple rows with fine separators rather than one card per value.

### Typography
- Page title: medium weight, restrained size.
- Main setpoint/value: large, light weight, tabular numerals.
- Labels: compact, medium weight, moderate tracking.
- Metadata: secondary or muted colour.
- Avoid all-caps for user-facing functional labels; reserve it for short technical section labels.

### States
- Focus/selection: ice-blue.
- Cooling/heating: blue/red respectively.
- Live/available: success colour, only when the provider state supports it.
- Waiting: muted neutral.
- Error: critical colour.
- Warning: amber.
- Never communicate state by colour alone; retain text or a recognizable shape.

## Screen architecture

1. **Climate** — the primary vehicle-facing screen. Keep the rear-zone setpoint and its state visually dominant. Place SYNC and other verified controls in a stable secondary action area. Do not mix protocol diagnostics into this screen.
2. **IHKA status** — read-only signal/provider status and reported values.
3. **System** — app/runtime information and evidence caveats.
4. **Catalog** — explicit read-only capture action and result.
5. **SOME/IP** — structural catalog exploration, clearly marked as diagnostic.

The browser preview may expose additional engineering-only pages such as the round-slider lab. They must be visually subordinate and must not redefine the vehicle UI architecture.


## Shared component specification

### Page header
- One page title with a small uppercase category label above it.
- Optional right-aligned mode/evidence label (for example, READ-ONLY DEMO).
- No repeated page title inside the main content surface.

### Metric
- Four-column responsive grid in the browser preview; native MGU screens use a fixed grid appropriate to the 1600 × 520 canvas.
- Compact uppercase label, large light-weight tabular value, optional quiet unit.
- Metrics are reserved for high-value state summaries, not every raw signal.

### Status pill
- Compact, low-height outlined surface with a small state marker and short label.
- Neutral/waiting: muted grey-blue.
- Live/available: restrained green.
- Focus/selected: ice-blue.
- Warning: amber.
- Error: muted red.
- Status text always accompanies the colour.

### Data row
- Label column uses secondary text; value column uses primary text and tabular numerals where relevant.
- One-pixel separator; no individual card per row.
- Long identifiers wrap instead of forcing horizontal overflow.

### Switch
- Custom two-state track and thumb; no browser-default checkbox appearance in the preview.
- Ice-blue track only when enabled; neutral graphite when disabled.
- Label and description remain visible independent of state.
- Keyboard focus has a visible ice-blue outline.
- A switch must only be used when the underlying state is actually interactive. Read-only state uses a status pill.

### Notice
- Narrow semantic edge and quiet tinted background.
- Info uses ice-blue; warning uses amber; error uses red.
- No large alert cards and no colour-only communication.

### Action button
- Thin ice-blue border and restrained tinted surface.
- Hover/focus state increases contrast without a large glow.
- Disabled state is visibly muted.
- Never style a non-functional label as a button.

## Component implementation status (2026-11-30)

- Native MGU: shared primitives for section labels, status pills, data rows, metrics and notices are used by climate/status/system/catalog screens.
- Browser preview: shared page header, status pill, metric card, data row, notice and switch templates are defined and applied across the corresponding pages.
- Browser switch uses a custom track/thumb; state continues to be managed by the existing simulator state model.
- Native controls remain constrained by the existing MGU app-kit input model; decorative visual primitives do not create new vehicle commands.


## Climate screen composition

The primary Climate page uses a two-part composition:

- **Primary zone area (approximately 68%)** — rear-zone identity and the existing temperature scale occupy the main visual field. The current scale artwork and its geometry are intentionally unchanged in this pass.
- **Utility rail (approximately 32%)** — zone coordination / simulated SYNC state and connection state sit in a quieter secondary column.
- **Safety/evidence footer** — a low-emphasis warning makes the browser simulator and read-only limitations explicit.

The large temperature readout in the browser preview reflects only its local simulator state. It is not presented as a value received from the vehicle. The native MGU Climate screen instead shows the raw statusTemperature payload when available and labels it as undecoded; no unit, zone mapping or write operation is inferred.

The native 1600 × 520 composition uses:
- content surface: x=24, y=44, width=1552, height=468;
- primary zone region: x=64 through x=1010;
- secondary data rail begins at x=1120, separated by a subtle vertical rule;
- bottom read-only notice at y=465.

The browser preview uses a responsive CSS grid with a 1.8:0.82 primary-to-rail ratio, collapsing to a single column on narrow viewports.

## Composition implementation status (2026-11-30)

- Browser preview: climate page reorganized into primary rear-zone area and secondary utility rail; local temperature readout follows the existing simulator slider; SYNC remains explicitly simulated.
- Native MGU: primary rear-zone area and secondary data rail; raw setpoint payload shown without decoding assumptions; ClimateMaster availability surfaced separately.
- Native MGU temperature scale remains a static visual preview and is not bound to the undecoded payload; the screen labels this explicitly.
- Temperature slider visual geometry is unchanged by this composition pass.


## IHKA status screen composition

The status screen is organized as a functional overview rather than a flat diagnostic dump.

1. **Provider availability** — ClimateMaster, Climate and Climate2 are shown as separate interface states. Provider availability is not conflated with receipt of every individual field.
2. **Climate operation** — system, A/C and MAX A/C status.
3. **Zone & cabin** — temperature-setpoint payload and cabin-temperature value.
4. **Air delivery & compressor** — front A/C status/functions, blower and compressor-power values.
5. **Seat comfort** — driver/passenger and rear seat-heating fields.

Native MGU displays the values exactly as received, without interpreting enum values, units, zone order or bit fields. Empty groups explicitly show that no values have been received. Provider errors remain visible in the bottom notice.

The browser page uses the same functional grouping but is a simulator, not a live signal monitor. Its generated values are clearly marked as simulated. Seat-comfort fields are explicitly identified as not represented by the browser simulator. Simulator controls are placed in a collapsed engineering section so they do not dominate the vehicle-style status overview.

## IHKA status implementation status (2026-11-30)

- Native MGU: provider states separated from grouped values; raw field values retained; no new decoding or vehicle writes.
- Browser preview: summary metrics and functional groups; simulator controls moved into a collapsed secondary section; unsupported seat-comfort values are not fabricated.

## Implementation status (2026-11-30)

- Browser preview: horizontal navigation, shared dark graphite surfaces, restrained borders, MGU22-oriented palette.
- Native MGU canvas: app-level palette override and common faceted panel primitive; existing page/controller navigation retained.
- Round slider geometry, mesh, UVs, bitmaps and OEM animation appearance remain provisional and are explicitly outside this visual-system pass.
- Exact typography, icon glyphs, spacing and material treatment still require comparison against actual MGU22 screenshots or an on-device capture. Do not label the current result pixel-exact.
