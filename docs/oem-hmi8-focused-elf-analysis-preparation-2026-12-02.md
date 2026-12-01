# Hmi8 focused ELF recovery and analysis preparation — 2026-12-02

## Purpose

Continue the loader investigation after recovering the complete applet descriptor corpus. The decisive remaining question is whether the five climate plugin exports are dynamic exports of Hmi8, locally referenced symbols, or merely strings associated with another registration mechanism.

## Fixed source identity

The repository's LFS pointer for `ivi_fs/rootfs/usr/bin/Hmi8` was re-read directly from the research branch:

- Payload size: 276,330,896 bytes.
- LFS SHA-256: `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c`.
- Previously recorded BuildID: `2291e169427659d4b5a6abd196f0f10cc54985f1`.
- ELF identity: ELF64 AArch64 shared object.

The pointer itself is not the binary and supplies no symbol/disassembly evidence. The expected BuildID must be checked again against the recovered payload before reusing the constructor address range.

## Focused recovery workflow

Added temporary workflow `.github/workflows/temporary-mgu22-hmi8-elf-analysis.yml` in commit `7b8b1c2234ac6fa21d1dbdc1a022f26179e2b00b`.

The workflow is scoped to the research branch and one LFS path; it does not hydrate the multi-gigabyte filesystem. It is designed to:

1. Fetch only the Hmi8 LFS object and verify its byte size.
2. Record SHA-256, ELF header and BuildID notes.
3. Export dynamic section, dynamic symbol table, relocation table and defined dynamic symbols.
4. Search the recovered binary for the five XML registration names, bundle/provider identifiers, action URI and climate proxy member names.
5. Attempt a focused disassembly of `0x7c660e4..0x7c66ec0`, the previously reported `ClimateProvider::ClimateProvider()` range.
6. Upload the small analysis outputs as a short-lived Actions artifact.

## Evidence status

No new Hmi8 payload has yet been inspected in this pass. The workflow commit is confirmed, but a successful run and artifact have not been verified. Therefore:

- No dynamic export is newly confirmed.
- No relocation or constructor call edge is newly confirmed.
- The previous five-name string scan remains string-only evidence.
- The constructor address range remains provisional until the exact BuildID is matched.

## Next analysis once the artifact is available

- Verify BuildID and SHA-256 against the fixed source identity.
- Classify each of the five climate names as dynamic export, relocation/reference, local symbol, string-only, or absent.
- Inspect imports and relocation targets for plugin registry / loader APIs and CommonAPI proxy acquisition.
- Validate whether the reported constructor address range contains plausible AArch64 code and whether it is consistent with the exact Hmi8 build.
- Only after that, trace the provider's service bind, proxy retrieval, subscriptions and callback registration. Then follow one status/request path to a production PBA parameter.

Do not infer a plugin-to-DSO mapping from `plugins.txt`: the recovered manifest is only an ordered XML descriptor index.
