# MGU22 Filesystem

Workspace for the broader BMW MGU22 / ID8 filesystem research.

## Upload status

The extracted MGU22 filesystem is now present in this repository under `extracted/`.

- **Files:** 42,621
- **Approximate extracted size:** 4.8 GB
- **Directory structure:** 8 top-level directories
- **Git transport:** Git LFS (large extracted files are represented in Git history by LFS pointers)

The upload was completed on the `research/mgu22-resource-id-joins` branch. The preceding upload commit is `bbc692f9`.

> GitHub's `GH010` message was a warning about selective validation when more than 20,000 LFS objects are uploaded; it did not prevent the push from completing. The repository contains LFS pointers, so a normal Git checkout requires Git LFS to retrieve the corresponding file contents.

## Repository layout

- `archives/` — original filesystem ZIP archives, if/when added (keep unchanged; large binaries should use Git LFS or an external object store).
- `extracted/` — extracted filesystem trees, kept separate by source archive.
- `manifests/` — file inventories, SHA-256 manifests, package indexes, and extraction metadata.
- `research/` — derived analysis, resource maps, and investigation notes.

## Handling rules

- Preserve original archives unchanged.
- Do not merge filesystem roots from different archives; retain source provenance.
- Record file path, source archive, size, and SHA-256 in inventories.
- Keep credentials, private keys, certificates, and other secrets out of this repository.
- Check redistribution rights before committing proprietary BMW binaries.

## Verification notes

The successful push and presence of LFS pointer files in the remote branch were confirmed after upload. The figures above describe the prepared and uploaded extracted filesystem; they are not a claim that every LFS object has been independently downloaded and re-hashed from GitHub after the push.
