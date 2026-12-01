# Complete common ID8 widget library extraction — workflow expansion — 2026-12-02

## Why this expansion was needed

The recovered artifact contained 16 shared-library PBWs, enough to inspect core shell components but not enough to reconstruct the full ID8 shared widget system. The checked-in `widget-all-paths.txt` inventory shows many additional common widgets (tiles, start-menu, toolbelt, direct-touch controls, text, lists, scrollbars, notifications and others). These missing PBWs are needed to understand the global application shell and interaction patterns.

## Workflow change

Expanded `.github/workflows/temporary-mgu22-global-id8-extract.yml` to:
- add the LFS include glob `.../common/id8/widget/*.pbw`;
- copy every available top-level common widget PBW into the artifact rather than maintaining a short hard-coded allowlist;
- continue copying the selected system registry/constant/variant files separately.

This keeps the extraction read-only and isolated to the research branch. It does not change `main` or application runtime files.

Commit: f6e1d73a1ffc083301e3f0991224e420654ac0e6

## Validation pending

The push-triggered workflow is queued as run 46757616093:
https://github.com/santtiaga/2-5-zone-climate/actions/runs/46757616093

After completion, inspect the artifact manifest and compare recovered PBW filenames against `ivi/widget-all-paths.txt`. Only then report the full library count and analyze newly recovered widgets.

## Next analysis targets

1. BasicTile, BasicStartmenuWidget, BasicToolbelt and tile/start-menu composition.
2. DirectTouchButton, Checkbox, Radiobutton, touch separators and focus/pressed states.
3. Textflat, ValueList, Progressbar, ScrollBar and Tooltip typography/value controls.
4. NotificationElement, ErrorWidget and popup/overlay lifecycle.
5. Join shared widget descriptions to OAP app declarations and shared titlebar/statusbar proxy parameters.