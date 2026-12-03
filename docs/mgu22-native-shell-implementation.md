# MGU22 native climate shell — implementation checkpoint

## Branch and safety boundary

- Work branch: \`work/mgu22-native-climate-shell\`
- Base: \`research/mgu22-resource-id-joins\`
- The existing \`main\` branch and \`backup/old-app-2026-12-01\` are not modified.
- This change is a visual/application-shell scaffold. It does not add vehicle write paths or reinterpret unvalidated signals.

## Recovered production topology applied

The main climate PBA is \`st_car_climate_2023_main_player_haxn.pba\`. Its production composition uses:
- Automatic and Manual climate tables;
- seven manual buttons: upper/lower left/right ventilation, left/right seat and windscreen demister;
- three numeric manual sliders (left, center, right);
- two side \`LT_Slider_ClimateMenu_8_2\` sliders and one center touch variant;
- lower climate-menu/action controls.

The circular \`LT_Slider_ClimateRound\` belongs to a separate reusable/demo asset set and is not substituted for the production main screen.

## Visual implementation

- Canvas: existing native 1600 × 520 MGU app surface.
- Surface: charcoal/graphite layered gradient, fine separators, short accent edge and restrained lower faceting.
- Focus/selection: vermilion orange \`#FB5326\`; cooling blue and heating red remain semantic colours.
- Main visualization: abstract seat/cabin scene with restrained airflow ribbons, following the recovered Seats/Grid/Airstreams scene grouping.
- ClimateMenu: five progress regions and four gaps follow the recovered production `id8_button_bar_slider` package. Segment proportions come from the OEM 88-vertex glow mesh; Value-to-progress keys are copied from the source model curve. Value zero suppresses progress and glow. The separate `climatesliderbuttoncursor` asset is not used as the ClimateMenu slider cursor.
- Manual controls: all seven named control families are present as visual placeholders.
- Manual numeric controls preserve the source-authored \`0 / 5\` display but are not labelled as fan speed or another unverified signal.
- Browser preview is an interaction-only simulator; all values are local and never sent to the vehicle.

## Evidence limits

- ClimateMenu \`Value\` is a visual five-position input; its vehicle meaning is unresolved.
- PBA button FIDs are focus/navigation IDs, not vehicle commands.
- The PBA establishes child-widget composition and parameter names, not the live signal source or physical semantics.
- Rear ClimateFond proxy structures are separate from the generic ClimateMenu widget and have not been joined to its HMI binding.
- No exact production icon FID-to-bitmap mapping is claimed in this scaffold.
- The ClimateMenu progress-bar shader sources, SizeX/Value model curves and resource manifest are now copied to `assets/oem_id8/buttonbarslider/`. The MGU canvas renderer uses source-derived segment proportions and progress keys, but does not execute the original GLSL, reproduce the shader-generated background, or render the original glow bitmap/mesh yet. The user-supplied source archive passed CRC and all 14/14 source SHA-256 checks; this branch includes the decoded manifest, curves and shader source, not the original binary resource bundle. Theme-token values are also unresolved.
- The 21.0° display in the browser/native visual shell is explicitly demo content, not a readback from the vehicle.
- The browser preview is not a pixel-exact screenshot reconstruction; native rendering still requires an on-device comparison.

## Source documents and assets

- \`docs/oem-main-climate-page-topology.md\`
- \`docs/oem-main-climate-pba-parameter-flow.md\`
- \`docs/oem-climateplayer-manual.md\`
- \`docs/oem-climateplayer-automatic.md\`
- \`docs/oem-climatemenu-slider-contract.md\`
- \`docs/mgu22-ui-design-system.md\`
- \`docs/mgu22-global-hmi-rendering-research.md\`
- `assets/oem_id8/buttonbarslider/asset_manifest.json`\n- `assets/oem_id8/buttonbarslider/model_curves.json`\n- `assets/oem_id8/buttonbarslider/fx_buttonBarSlider.frag`\n- `assets/oem_id8/buttonbarslider/fx_glow.frag`\n- `assets/oem_id8/cursor_geometry.json` (separate round-slider family; not applied to ClimateMenu)
- \`assets/oem_id8/climate_bar_base.frag\`
- \`assets/oem_id8/climate_bar_animation_curves.json\`

## OEM filesystem resource resolution audit (2026-12-03)

A direct path audit against the committed filesystem tree confirms that the relevant extracted UI resources are under:

- `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/didui/common/font/`
- `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/share/didui/bmw/id8/widget/`

Do not use the similarly named `ROOT_rootfs/usr/share/didui/` path for these resources; that path does not exist in this branch.

The following files are present in Git and were fetched as Git LFS pointers, not as usable font/registry payloads:

| Resource | Git blob SHA | LFS SHA-256 | Size |
|---|---|---|---:|
| `common/font/BMWTNA_RG.otf` | `3dcfee62992b081de165f454f123097308312db3` | `f15af36e1244658b06688dcfe799e0c118613215f1b231c3b774af1437bd00d5` | 336,464 |
| `bmw/id8/widget/colorregistry.ptc` | `42250a903294be67c1560b74625bf76c649ad783` | `6f6988c65373cf1520a80231f2c15c088d6f315815478a6a6a2b71df5a5bca90` | 131,659 |
| `bmw/id8/widget/colorregistry_Adaptive.ptc` | `3d969c8c2eaf9adfc163e6a357388ba83fc7f52d` | `cad439036d044bd6ce3b1bf34a33c1781145aaa103db105fb1959b84eb97f964` | 107,118 |
| `bmw/id8/widget/colorregistry_Sport.ptc` | `11ebd6b3dd23f1654659b4c45554c65b3fb8d9e8` | `2abd7273e24ff3a59089aba69e01e8a7bddba2d8326293b9609c94c9310d73e5` | 105,264 |

This independently confirms the catalog's previously recorded LFS object IDs and sizes, but **does not** resolve actual font metrics or color values. A 131-byte Git LFS pointer is not the binary font/registry. No proprietary font or color data has been fabricated or substituted in the browser preview.

The current repository tree also exposes the BMW ID8 widget registry variants (default, Adaptive, Sport, Efficiency, Joy, MPA, Relax, Silent and Artmode_01) as LFS-tracked files. The next extraction task is to materialize their LFS payloads through a GitHub-hosted workflow or an available archive, then inspect the decoded formats and record exact token/font mappings with hashes.

## Next implementation pass

1. Resolve the five production PBA HMI resource IDs against the global HMI registry; do not infer icon identity from generic widget names.
2. Materialize the exact manual/automatic table bitmaps, meshes and GLSL from the recovered source archive into a compact app-usable asset pack.
3. Port the ClimateMenu background/progress/glow shaders and verify SizeX curve interpolation before claiming pixel fidelity.
4. Replace geometric placeholders only after exact resource and state joins are confirmed.
5. Bind only verified live climate signals; keep requested and reported values separate.
6. Validate rotary/touch focus and cursor states on the target MGU22 device.


## Browser publishing checkpoint (2026-12-01)

- The browser preview is published from the `web-preview/` directory by `.github/workflows/browser-preview.yml` using GitHub Pages Actions deployment.
- The workflow trigger now includes `work/mgu22-native-climate-shell` as well as `main`; it does not merge or modify `main`.
- The native-shell page path is `/mgu22-native-shell.html` on the Pages site; the existing full preview remains at the site root.
- First deployment from the work branch failed before any job steps were reported. The repository Pages configuration must be checked in Settings → Pages and set to **GitHub Actions** if it is not already enabled; then rerun the Browser preview workflow.
- Expected site URL: `https://santtiaga.github.io/2-5-zone-climate/`. Native shell: `https://santtiaga.github.io/2-5-zone-climate/mgu22-native-shell.html`. These URLs are expected, not yet verified live.


## Shared ID8 controls applied (2026-12-02)

The browser Native Shell now includes an **OEM Controls** study screen and a reusable project-side primitive module:

- `web-preview/mgu22-ui-oem-primitives.js` / `.css` — DirectTouchButton, Checkbox, Radiobutton, OnOffSwitch, ColorCard, AmbientPreview, three-slot `LT_Tile_3DTB`, and Textflat-style content.
- Text class references are carried as semantic contracts (`TextClass_Widget_Header`, `TextClass_Widget_Subhead`, `TextClass_List_Primary_Activated`, standard-small font/line/baseline parameters); unresolved numeric values are deliberately not invented.
- System color registry semantic names are recorded separately from visual CSS values.
- Ambient ColorCard remains a three-channel model; AmbientPreview remains a four-channel model. Sample swatches in the preview are explicitly placeholders, not BMW palette RGB values.
- Three-slot tile child actions retain independent selected state. Checkbox, radio and switch are real local browser controls.
- `tests/mgu22_ui_oem_primitives.test.js` covers the new contracts and render templates.

The new UI is a research-driven browser preview, not a claim that the MGU native canvas renderer has been ported to use these DOM components. The existing `main.js`, `app.json`, `mgu22_climate_ui.js`, IHKA command path and original application screen were not changed by this pass. No vehicle commands are issued by the preview.

### OEM fidelity boundaries

Confirmed from PBW/PBA evidence: component families, child structure, parameter names, palette binding keys, channel counts, and semantic color token names. Not yet confirmed: resolved font metrics, RGB palette values, numerical layout tokens, missing ColorCard/AmbientPreview delivery binaries, and exact animation timing/easing. The ColorBackground shader/material delivery was found in the global ID8 archive, but has not been silently substituted for the separate missing ColorCard/AmbientPreview deliveries.


## Clean application-shell refactor (2026-12-03)

The browser Native Shell no longer uses the first dashboard mock's embedded CSS as its visual foundation.

- Removed the embedded legacy stylesheet (including the old framed workspace, card/pane backgrounds, ornamental brand mark, and duplicate refinement overrides).
- Moved the application navigation into a distinct SelectionBar region below the Titlebar, matching the recovered shared-app topology.
- Kept the applet content, list/table, media, equalizer, efficiency and shared-control examples functional; the existing navigation and local interaction modules remain in place.
- Replaced the old full-width framed Workspace with a content grid whose primary and secondary regions are separated without pretending the entire applet is one PanelBasic rectangle.
- Kept original StageBackground alpha-mask integration and verified resource links; did not invent unresolved shader uniforms, V4 palette values, geometry thresholds or OEM font metrics.
- Added a dedicated `mgu22-ui-native-shell.css` as the sole shell-level composition stylesheet. Existing primitive CSS files continue to describe project-side component renderings.
- The CSS class names retained for applet widgets are compatibility hooks, not evidence that the underlying HTML components are native BMW runtime components.

This is an architectural cleanup and a more faithful application-shell scaffold, not a pixel-exact OEM renderer. PanelBasic, SelectionBar, StatusBar and Functionbar still require their source shader/material and mesh ports before the browser preview can claim native material fidelity. The Functionbar region is kept deliberately minimal until its actual applet instance content and geometry are resolved.
