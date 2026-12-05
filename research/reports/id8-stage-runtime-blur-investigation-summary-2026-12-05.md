# MGU22 StageBackground and blur investigation summary

**Date:** 2026-12-05  
**Canonical branch:** `research/mgu22-research-consolidation`  
**Latest detailed report:** [Prototype blur recovery and WebGL render specification](../materials/oem-id8-prototyping-blur-and-webgl-render-spec-2026-12-05.md)  
**Stage/PBA report:** [Stage runtime, PBA evidence and blur export follow-up](../materials/oem-id8-stage-runtime-and-blur-export-followup-2026-12-05.md)  
**Pipeline report:** [StageBackground, SuperStack gradient and blur pipeline](../materials/oem-id8-stage-background-and-superstack-blur-pipeline.md)

## Done

- Completed all-refs Git LFS export in workflow run [47540476518](https://github.com/santtiaga/2-5-zone-climate/actions/runs/47540476518); artifact 15942280190 is available.
- Export inspected 10 remote refs and inventoried 23,819 reachable LFS object references; it collected 1,209 PBA, 11,580 PBW, 374 registry/config candidates and 60 Stage/blur package files.
- Recovered the full 34-file `prototyping_blur` package (56,533 bytes): root scene/import, four-pass blur, three-pass motion blur, blur window, default blit, scene base and tablet shadow. Copies across three source branches have matching package-relative hashes.
- Decoded exact four-pass ping-pong order and embedded GLSL kernels; decoded the separate three-horizontal-pass motion blur kernels.
- Confirmed per-pass `u_strength` is bound to per-pass `eParam_Opacity`, whose serialized default is 0.0; parent blur widget opacity defaults to 1.0.
- Recovered the prototype-specific project.ini profile: `eva_PROTOTYPING_BLUR`, 2880×960 display resolution, and 3:1 display assets. The corresponding ConstRegistry resolves MainScene to 2880×960×540.
- Recovered the blur-window rectangle [0.1, 0.05, 0.95, 0.9] and opacity default 1.0.
- Expanded the StageBackground report with the actual runtime Stage package, source shader equations, selector input mapping, delivery PBW defaults and seven custom-curve endpoint pairs.
- Parsed the nested `u_intensity` graph input edges: node ID 8 receives `SpotBrightness` and nested node ID 19; node 19 references `MainMenu`, `Standard`, `Tablestack`, `Dimmed` and scalar constants 0.0/1.0.
- Updated the research index and added a dedicated WebGL specification report. All changes remain on the shared research branch.

## Learned

- The prototype blur family is distinct from production SuperStack blur.
- The four-pass blur is H/V/H/V, with 3.0/1.5/3.0/1.5 nominal radius comments and exact embedded Gaussian coefficients. The motion variant is three horizontal passes with 2.5/3.0/1.5 nominal radii.
- The prototype's source scene viewport is 2880×960. The root blur asset is bound to scene size and uses the scene camera for offscreen passes. This makes full-viewport allocation the expected path if RAMSES does not apply an internal scale override, but no direct per-target allocation descriptor was found.
- Pixel format, component type, filtering, wrap, multisampling, alpha handling and explicit offscreen scale are not declared in the recovered prototype PBW/PBX/RES package. Do not invent RGB8/RGBA8 or half-resolution values.
- The Stage PBW node IDs and all their named input references are now recovered, but the proprietary graph operator/type enum is not mapped. The final numeric `u_intensity` and intermediate `clamp3.outputR` therefore remain unresolved. The seven curve endpoints and all directly serialized defaults are exact.
- Stage material PBX defaults remain separate from delivery PBW defaults and runtime parent inputs.

## Next

1. Identify PBW graph-node schema/operator enum or equivalent known graphs to resolve node IDs 8 and 19 and `clamp3.outputR`; calculate Stage uniform values for Home/List/Player/Dimmed and transition progress.
2. Trace the RAMSES renderer's offscreen target allocation path for the prototype scene and prove each target's actual width, height, format, filtering and scale.
3. Resolve target alpha/color-space behavior and the texture sampling/wrap/filter contract from renderer metadata or a validated OEM capture.
4. Implement the WebGL harness from the exact four-pass/motion kernels and Stage GLSL; keep target sizing configurable until allocation is source-confirmed.
5. Compare against an OEM reference capture and document the capture provenance and pixel-difference method before claiming parity.

## Evidence boundary

The all-refs export and full prototype package recovery are complete. The Stage selector/input/default/curve records and embedded shader equations are source-confirmed. The 2880×960 prototype scene viewport is source-confirmed, but the offscreen target's own allocation remains not independently proven. Final Stage graph evaluation, framebuffer format/filter/scale and pixel parity remain unresolved. No application branches or Native Shell implementation files were changed by this research update.


## Latest PBX target and Stage graph update

- Decoded nested PBX render-target records with a new reproducible tool: [decode_oem_pbx_render_targets.py](../tools/decode_oem_pbx_render_targets.py).
- The base offscreen target is tied to the 2880×960 prototype scene; PBX field 15 is 1.0.
- Four-pass target field-15 values are 0.5, 0.5, 0.25, 0.25. Interpreted as uniform target scales, they yield 1440×480, 1440×480, 720×240 and 720×240.
- Motion blur stores explicit field-4/field-5 dimension pairs 960×720, 480×720 and 240×720; the first dimension halves through its horizontal-only passes.
- Raw PBX field-8 codes (22/23/11), field-16 codes (4/3), and sampler state fields are now recorded. Their symbolic format/filter enum names remain unresolved.
- Stage node 19 is joined to the named `clamp3.outputR` output; it takes node 6 plus 0 and 1. Node 6 takes the four mutually exclusive Stage flags; node 8 combines SpotBrightness with node 19. The likely multiply/aggregate formula is documented as a conditional hypothesis, not a proven numeric decode.
- The Library's text-only filesystem inventory identifies `libramses-logic.so.1` and `libshark.plugin.renderer.ramses.so` with BuildIDs, but does not contain their binary payloads. Those binaries (or `ivi_fs.zip`) are now the required source to map private PBX and graph-node enums.
