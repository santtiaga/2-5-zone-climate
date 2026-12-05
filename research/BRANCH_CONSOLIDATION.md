# MGU22 research branch consolidation

Date: 2026-12-05

## Canonical branch

research/mgu22-research-consolidation is the only active branch for MGU22 / ID8 source research. New reports, decoders, extracted assets, filesystem findings and investigation workflows must be committed here. Do not create additional topic-specific research branches.

## Source branch analysis

| Source branch | Head commit | Disposition |
|---|---|---|
| research/mgu22-research-consolidation | ffbab0bb224c6da9e5d6190c200a765a2cd91c15 | Kept as the canonical base: latest application tree, categorized research reports, decoders and the newer prototype blur export workflow |
| research/mgu22-resource-id-joins | d6e6faad60ca0f8373bcb174c62888fad02b2a2e | Merged as a parent; its full MGU22_filesystem/ tree, LFS attributes, extracted assets, tools and unique extraction workflows were retained |
| research/prototyping-blur-runtime-export | eeef99804a5d2f46e2bd99fac5389b81ec8dc28e | Merged as a parent; its history is retained. The newer blur workflow from the canonical base was kept |
| research/id8-round-widget-curves | a534fa416554637c03037a8e473a4cc227f9d141 | Already an ancestor of the later main/consolidation history; no unique ahead commits required a separate copy |

## What was consolidated

- Preserved the latest root application tree from the canonical consolidation branch; did not roll application files back to the older resource branch snapshot.
- Grafted the complete MGU22_filesystem Git subtree from the resource branch, including its extracted/ directory and original source-root separation.
- Restored .gitattributes with the MGU22_filesystem/extracted/** filter=lfs diff=lfs merge=lfs -text rule and the repository .gitignore.
- Merged all unique resource-branch research material into research/, including panel material bitmaps/raw payloads, geometry, meshes, shaders, button-bar slider resources, inventories and notes.
- Retained legacy research documents and their data under research/archive/legacy-docs/; current maintained reports and documents were not overwritten.
- Retained the two nested branch notes under research/archive/branch-notes/.
- Merged the two missing compressed round-widget curve payloads into assets/oem_id8/.
- Added ten unique LFS/export/extraction workflows while retaining the newer canonical versions of shared workflows; retargeted all ten to trigger on and check out the canonical research branch.
- The first RAMSES renderer workflow run hydrated all three requested LFS objects successfully but failed in the inspection step. The workflow now records non-ELF/malformed payloads without aborting the whole analysis.
- Preserved root tools/ and scripts/ utilities and the consolidated research/tools/ decoders.
- Created a merge commit with the canonical, resource and blur heads as parents, preserving their histories.

## Verification

- Canonical branch head after merge: c8c1c362ef1dd20f385693cc8274c0cb643be0eb.
- The merge commit has three parents: the former canonical head, resource branch head and blur export branch head.
- The root Git tree contains MGU22_filesystem/, .gitattributes, .gitignore, the current app files, merged research, assets and workflows.
- The MGU22_filesystem/ tree retains its original subtree object and contains README.md, extracted/ and its source research folder. The extracted tree is large enough that GitHub marks a recursive root listing as truncated; this does not mean the subtree was omitted.
- The filesystem README records approximately 4.8 GB and 42,621 extracted files. LFS pointer presence in Git is not a claim that every large object has been independently downloaded and re-hashed after this merge.

## Branch policy going forward

1. Use only research/mgu22-research-consolidation for MGU22 / ID8 source research.
2. Keep main and work/mgu22-native-climate-shell separate; this consolidation did not update either branch.
3. Keep the preserved functional app and the Native Shell implementation isolated from raw research commits.
4. Commit new source evidence together with its report/index update and reproducible decoder where applicable.
5. Keep serialized defaults, joined facts, strong interpretations and unresolved hypotheses clearly distinguished.

## Superseded branch references

The three old topic-branch refs remain visible in GitHub for now; they are no longer the target for new work, and their source commits are reachable through the canonical merge history. The connected GitHub toolset used for this consolidation does not expose branch-ref deletion, so I have not claimed or attempted to delete those refs. The old ID8 round-curves branch is an ancestor of the later history and contains no unique commits ahead of main.

## Next

- Verify LFS payload hydration for the merged MGU22_filesystem/extracted/ tree and sample-check object hashes.
- Complete the pending RAMSES renderer ELF workflow on the canonical branch and inspect the hydrated renderer plugin and shared library.
- Continue mapping PBX render-target format/filter enum values only from binary/schema evidence; do not infer them from raw integers.