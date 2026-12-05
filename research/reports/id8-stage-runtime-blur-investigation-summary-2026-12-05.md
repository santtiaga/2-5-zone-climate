# MGU22 StageBackground and blur investigation summary

**Date:** 2026-12-05  
**Canonical branch:** research/mgu22-research-consolidation  
**Detailed report:** [Stage runtime, PBA evidence and blur export follow-up](../materials/oem-id8-stage-runtime-and-blur-export-followup-2026-12-05.md)  
**Pipeline report:** [StageBackground, SuperStack gradient and blur pipeline](../materials/oem-id8-stage-background-and-superstack-blur-pipeline.md)

## Done

- Moved the active LFS export workflow into the shared research branch and documented that branch as the canonical location for all new MGU22 research.
- Added root README links and a research-index entry for the StageBackground/blur investigation.
- Inspected hydrated RAMSES 27.0.140 global ID8 and Native Surfaces artifacts.
- Recovered the global ImportStageBackground proxy bindings and the four StageType selector outputs.
- Recovered serialized Stage delivery PBW defaults, PBX uniform defaults, five V4 color-token aliases, uniform-source graph bindings and seven custom-curve endpoint pairs.
- Joined actual common HMI parent PBWs to all four StageType outputs: Startmenu → home; Player/Fullscreen/SeatSettings/Speller → player; GPS permission notification → list; Charging settings preview → dimmed.
- Joined representative real PBA applets to common StageType parent PBWs: Startmenu applets → home; charging → player and dimmed preview; navigation wait screen → list; seat and speller applets → player. Also inspected LiveCar, MyModes and HMI SuperStack PBA instances and their SuperStack child widgets.
- Confirmed the production SuperStack blur PBW has Pass2 and Pass3 enabled by serialized defaults; recorded all seven PBX render-pass ranks (30001–30007), camera name and alternating offscreen targets.
- Confirmed the current branch-only export workflow could hydrate LFS successfully but its artifact was empty: zero PBA/PBW/Stage package files and zero LFS objects on that branch.

## Learned

- The StageType mapping is supplied by the common HMI parent-widget layer, not by guessing from applet state names.
- PBX material defaults, generated delivery PBW defaults and global ImportStageBackground values are distinct parameter layers. They must be joined before calling any value a final runtime uniform.
- The production SuperStack blur's named offscreen targets and pass ordering are exact, but the inspected PBW/PBX/RES package records do not expose allocated width, height, format or scale.
- The full prototyping_blur family is not present in the inspected global-ID8 artifact. The current research branch also contains no source firmware LFS payloads, so all remote refs must be checked before declaring the source unavailable.

## Next

1. Complete the all-remote-refs LFS inventory and determine which branch, if any, contains the source filesystem or prototyping_blur LFS objects.
2. Hydrate only the required source refs/objects if the all-ref scan identifies them, then package the full prototyping_blur tree and parent HMI/PBA/PBW/config sources.
3. Extend the PBA → parent-PBW join beyond representative applets and recover runtime transition timing/visibility conditions; all four StageType outputs already have confirmed real-app examples.
4. Resolve ConstRegistry/ColorRegistry payloads and provider precedence for the B1–B6 V4 tokens.
5. Find the offscreen allocation source and establish exact target width, height, pixel format, filtering and scale for each blur pass.
6. Implement and compare the WebGL path only after the numeric graph and render-target allocation are source-verified.

## Evidence boundary

The Stage selector-to-HMI-parent mapping and serialized defaults are source-confirmed. Final live uniform values, registry colors, prototyping_blur LFS payloads, PBA transition timing and offscreen allocation metadata remain unresolved. No WebGL runtime values or framebuffer dimensions have been guessed or committed to Native Shell.
