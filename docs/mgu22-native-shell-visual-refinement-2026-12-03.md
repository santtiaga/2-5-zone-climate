# MGU22 Native Shell visual refinement — 2026-12-03

## Scope

Applied the accumulated cross-application ID8 research to the browser Native Shell at `web-preview/mgu22-native-shell.html`. This is a visual/application-shell pass, not a claim of pixel-exact BMW reproduction.

## Research applied

- Replaced the generic dark SaaS/dashboard presentation with the documented restrained MGU22 application language: charcoal background depth, graphite surfaces, cool-neutral text, thin separators and vermilion focus/selection.
- Removed the decorative diamond brand mark and panel-card treatment; the content now reads as one application surface with a compact title/navigation strip.
- Kept a single horizontal in-app navigation strip. No Start Menu, launcher tiles or permanent left sidebar were introduced.
- Reduced nested cards, shadows, rounded geometry and decorative gradients in accordance with `docs/mgu22-ui-design-system.md`.
- Applied consistent row, focus, selected, disabled, tab, detail-rail and OEM primitive states. The list is now presented as a native-style selection surface rather than a stack of dashboard cards.
- Preserved the recovered application component families and existing local interactions: list/table, seat settings, media, equalizer, efficiency, My Modes and OEM control contracts.
- Updated cache-busting identifiers for the shell's CSS/JS resources.

## Evidence boundaries retained

- BMW Type Next font files are present in the filesystem inventory as Git LFS objects, but their payloads are not included in the web-preview bundle. The page therefore retains a system fallback and does not claim the actual OEM font is loaded.
- UITheme, Hmicolor and ColorRegistryUpdateService are distinct service families in the inventory; their exact contracts and resolved token values remain unknown. The CSS palette remains explicitly project-provisional, following the documented visual system rather than claiming decoded OEM values.
- Current pictograms remain project-authored placeholders. No semantic icon label is promoted to OEM artwork without an exact resource ID, source package and evidence join.
- The generic application PBW/PBA findings guide component composition and states, but do not establish exact pixel metrics, typography baselines, animation timings or universal window chrome.
- Start Menu and launcher/Tiles remain out of scope, as requested. The three-slot `LT_Tile_3DTB` primitive is retained only as an OEM component study, not used as application navigation.
- No vehicle signal bindings, diagnostic requests or vehicle write paths were added. Local controls remain preview-only.

## Validation

- Browser preview workflow and regression test workflow must pass against the resulting commit before considering this revision published.
- The MGU preview workflow remains a separate renderer check and is not evidence that the DOM preview has been pixel-compared on physical hardware.

## Next evidence-led work

1. Resolve exact shared application icon resource IDs and state variants; replace placeholders only after the bitmap/RES/IDS join is proven.
2. Materialize and inspect BMW Type Next font LFS payloads before enabling the real font in Pages.
3. Decode titlebar, list/table, dropdown, focus and selection animation resources from unrelated applet families to avoid climate-only assumptions.
4. Decode UITheme/Hmicolor/ColorRegistryUpdateService contracts and theme registry payloads before replacing provisional token values.
5. Compare the rendered browser page with a real MGU22 screenshot/on-device capture and tune geometry only from measured evidence.
