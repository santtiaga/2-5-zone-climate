# Git LFS artifact retrieval validation (2026-12-02)

## Result

A GitHub Actions runner can retrieve real Git LFS payloads from the existing research branch and return them as a downloadable workflow artifact. No re-upload of the local 4.8 GB filesystem is required for this path.

## Verified run

- Repository: `santtiaga/2-5-zone-climate`
- Branch: `research/mgu22-resource-id-joins`
- Workflow: `.github/workflows/temporary-mgu22-icon-resource-audit.yml`
- Successful run: [run 12](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46933002875)
- Run ID: `46933002875`
- Artifact: `mgu22-icon-resource-audit`
- Artifact ID: `15635345657`
- Artifact size: 43,729,289 bytes
- Artifact SHA-256: `0427740191ffb609796cdacfa631841f00b3ffc403452496459b3cf54ea92f06`
- Expiry at time of retrieval: 2026-12-09
- Job result: success; checkout, selective LFS pull, packaging, and artifact upload all succeeded.

The downloaded archive was unpacked and inspected in the analysis environment. It contains actual RES/IDS/PBW/PBA/SQLite payloads, decoded bitmap data, manifests, hashes, and a rendered contact sheet. It is not a directory of 128-byte Git LFS pointer stubs.

## Concrete recovered content

- Compact icon packages: `icon_Fan`, `icon_Fan_filled`, `icon_Fan_Small`, `icon_Climate_AC`, `icon_Climate_Airdistribution`.
- Menu-large icon packages: Fan, Navigation, Settings, DriveSettings, LeftSeat, RearSeatView, RadioPresets, ShortMessages, MyModes.
- Common HMI widget definitions: `Icon.pbw`, `LT_IconClasses.pbw`, and `icon.pbw`.
- Climate and shared-navigation applet PBAs, including `hmicorefunctionbar.pba`, `hmicoremenu.pba`, and the climate player/settings screens.
- SQLite databases `sqltext.db` and `sqlspeech.db`, with a generated schema inventory.
- Decoded bitmap previews and a contact sheet.

The compact fan glyphs are confirmed as distinct OEM assets: standard `icon_Fan` is an outline glyph; `icon_Fan_filled` is a filled glyph; `icon_Fan_Small` is a separate small variant. Their widget PBWs expose different component/image contracts, so the filled asset should be treated as its own widget package rather than a CSS recolor of the outline package.

## Failure analysis

The next icon audit run (run 13, ID `46933667543`) failed after the LFS pull and Python dependency installation. The log identifies a shell error: `DB: unbound variable` under `set -u`. This is a workflow packaging-script defect, not an LFS retrieval failure. Run 12 already proves the retrieval path and produced the usable artifact.

## Follow-on extraction

Added `.github/workflows/temporary-mgu22-minimal-application-ui-extract.yml` to pull a bounded set of shared ID8 application widgets, control assets, backgrounds, and representative applet PBAs. It avoids full-filesystem checkout and does not touch `main` or the deployed application. Its run/artifact outcome must be recorded separately after GitHub Actions completes.
