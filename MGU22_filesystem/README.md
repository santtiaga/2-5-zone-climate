# MGU22 Filesystem

Workspace for the broader BMW MGU22 / ID8 filesystem research.

## Planned layout

- `archives/` — original filesystem ZIP archives (kept unchanged; large binaries should use Git LFS or an external object store).
- `extracted/` — extracted filesystem trees, kept separate by source archive.
- `manifests/` — file inventories, SHA-256 manifests, package indexes, and extraction metadata.
- `research/` — derived analysis, resource maps, and investigation notes.

## Handling rules

- Preserve original archives unchanged.
- Do not merge filesystem roots from different archives; retain source provenance.
- Record file path, source archive, size, and SHA-256 in inventories.
- Keep credentials, private keys, certificates, and other secrets out of this repository.
- Check redistribution rights before committing proprietary BMW binaries.

This directory is an initial placeholder. No filesystem archives have been uploaded here yet.
