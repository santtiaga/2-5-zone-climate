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


## Second extraction: shared application UI corpus

The bounded extraction workflow was added and executed successfully:

- Workflow: `.github/workflows/temporary-mgu22-minimal-application-ui-extract.yml`
- Successful run: [run 46961387710](https://github.com/santtiaga/2-5-zone-climate/actions/runs/46961387710)
- Artifact: `mgu22-minimal-application-ui`
- Artifact ID: `15650060069`
- Artifact size: 789,330 bytes
- Artifact SHA-256: `d64c38ef0dd34e0fcb96cc6f34b984c4d6fa650859af43bad77073e917b3cc1b`
- Extracted payload size: approximately 1.8 MB; 108 source files across common widgets, applet PBAs and widgetasset deliveries (111 files including manifest, checksums and size record).

Recovered resources include:
- Common application widgets: BasicFullscreen, BasicOverlay, BasicPopup, PanelBackground, StageBackground, TitlebarSharedProxy, StatusbarAreaSharedProxy, BasicButtonRound, OnOffSwitch, TouchFeedback, GraphicFrame and ShadowGraphic.
- Shared control deliveries: DirectTouchButton, CheckIcon, Radiobutton, OnOffSwitch and TouchFeedback.
- Application panels: Selectionbar, Basic, Popup and Banner.
- Background deliveries: Stage and SuperStackGradientBackground.
- Representative non-climate applets: audio Equalizer, seat settings, My Modes, Live Car and media SuperStack.
- Shared color/constant/variant registries.

The artifact was downloaded and unpacked locally. Its RES/IDS/PBX/PBW/PBA payloads are present as real files; the package manifest and SHA-256 inventory are included. This confirms the end-to-end route: GitHub branch LFS objects → selective runner checkout → artifact upload → artifact download into the analysis workspace.

This bounded extraction is now a repeatable, low-volume route for inspecting native ID8 application UI resources without transferring the full filesystem or touching `main`.
