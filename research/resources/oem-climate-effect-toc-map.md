# Effect TOC identity map — ID8 climate round

The effect TOC is indexed by the RAMSES resource table. The scene's PBX separately stores named effect references. Exact one-to-one name-to-TOC mapping is only asserted where the shader signature is unique.

| Scene effect | Candidate TOC | Evidence | Status |
|---|---:|---|---|
| `fx_background` | 5 | Only shader with `u_Color3`; matches the scene material's three colour inputs | Strong/unique |
| `fx_progress_background` | 1 | Only shader with `u_heating` and `u_offscale` | Strong/unique |
| `fx_glow` | 7 | Only shader with both `u_Glow` and `u_Reflection` | Strong/unique |
| `fx_divisions_Lieber_einzel_elemente_bauen` | 8 | `u_segments`, `subdivs()`, periodic `fract(uvB.x)`, alpha subtraction `u_Opacity - div` | Confirmed |
| `fx_reflection_frame` / `fx_reflection_mid` | 2 / 13 | Both expose `u_vis`; TOC 2 applies an additional 0.7 alpha multiplier, TOC 13 does not | Pair identified; per-name assignment not proven |
| `fx_progress_innerglow` / `fx_progress_outerglow` | 3 / 11 | Both expose `u_progress`, `u_Scale`, `u_Glow`; shader 11 additionally samples green into RGB | Pair identified; per-name assignment not proven |
| `fx_progress` / `fx_progress_outline` | 10 / 12 | Same uniform interface; the two shaders swap red/green texture-channel use | Pair identified; per-name assignment not proven |
| `fx_reflection` / `fx_outline_mid` | 0 / 6 | Same uniform interface; shaders differ in RGB texture-channel use and alpha channel | Pair identified; per-name assignment not proven |
| `fx_outline_left` / `fx_outline_round` | 4 / 9 | Shader sources are byte-for-byte equivalent after extraction | Functionally interchangeable; TOC identity unresolved |

## TOC hash reference

| TOC | Resource hash |
|---:|---|
| 0 | `7828f41b6a5ddc421ab734711cd35460` |
| 1 | `fe9a93552bccc19523ca15a0b7bfa161` |
| 2 | `a81996728a73c17e2fca42e5024cab61` |
| 3 | `9855dc4cd39764bf964320d406a3d261` |
| 4 | `01b39a392fa7e6b9494226829fda6d62` |
| 5 | `36aecf1e37709b843566289db59b6c63` |
| 6 | `de0c881be214e49a66110ade521aee66` |
| 7 | `8bce01bf22b3ad9dd5c855d457932b67` |
| 8 | `dce0467a182a98d002d5f60c0cccc468` |
| 9 | `6ca9726cf27da51563cb92517738a06a` |
| 10 | `9cf5c8173ef3931aaa726b95e7570c6b` |
| 11 | `fefda2b2bc47544f46f0af99ee07996d` |
| 12 | `5f725e5913f8d3d917c2e51e959baf6d` |
| 13 | `5354756fcdedc2c5094c39cc6f73b26e` |

The `.ids` sidecar hashes are 128-bit semantic IDs, not the TOC payload hashes. The PBX's nested two-varint ID fields can be reconstructed into those sidecar IDs by packing the two uint64 values little-endian and reversing the 16-byte sequence. That resolves name-to-ID identity, but the ID-to-TOC cross-reference is not directly present in the decoded scene records. The table therefore records shader-interface matches and unresolved equivalent variants rather than assuming sorted sidecar order equals TOC order.
