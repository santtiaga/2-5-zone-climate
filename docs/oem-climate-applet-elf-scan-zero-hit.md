# Climate applet ELF scan: zero-hit result and coverage limits

## Input result

The user ran `tools/find_climate_applet_plugin.py` against:

`/Users/santtiaga/Downloads/bmw mgu22 filesystem`

The generated `manifest.json` reports:
- `matches: []`
- eight searched byte-string tokens: `ClimateAppletServices`, `ClimateApplet`, `CClimateAppletVariantClient`, `CarClimatePublish`, `CAppletDeveloperSidPublish205`, `ClimatePluginBundle`, `car::climate::`, and `car_climate`.

This is a **zero token-hit result**, not evidence that the Climate Applet implementation is absent.

## Important coverage limitations in scanner version used

Inspection of `tools/find_climate_applet_plugin.py` shows:
1. Loose filesystem files are inspected only when their filename looks like a shared library or ELF/bin file (`.so*`, `.elf`, `.bin`). An ELF executable or plugin with an extensionless or unconventional name is skipped.
2. ZIP members are also filtered by filename before their contents are checked. ELF payloads under unconventional member names are skipped.
3. ZIP archives are inspected, but nested archives and non-ZIP package formats (for example tar-based packages, IPK/DEB containers) are not recursively unpacked.
4. Only exact byte-string hits are reported. Stripped or generated implementations may not contain the XML registration names as literal strings.
5. The manifest does not report counts of files, archives, ELF objects or skipped entries. Therefore it cannot establish scan coverage.

The scan therefore narrows the search only weakly. Do not conclude that the applet is absent, statically linked, or named differently based on this result alone.

## Existing evidence that remains valid

The uploaded `car_climate.xml` identifies applet bundle path `car_climate`, AppletId `0x205`, and registrations:
- `ClimateAppletServices` / `hmiplugin::IHmiPluginBundle`
- `ClimateApplet` / `IApplet`
- `CClimateAppletVariantClient` / `IHmiAppVariantClient`
- `CarClimatePublish` / `IAppletPublish`
- `CAppletDeveloperSidPublish205` / `IAppletPublish`

The uploaded collection included this XML descriptor and the Climate / ClimateMaster CommonAPI-SOME/IP proxy libraries, but no confirmed implementation library for the HMI applet. The two proxy libraries are not themselves proof of the applet implementation.

## Next investigation

1. Re-run discovery over the *unpacked* filesystem tree, not only the directory of archive files, and enumerate all ELF files by ELF magic rather than filename suffix.
2. Inventory package and archive formats present in the search root. Inspect relevant package payloads (including nested tar payloads) before declaring the search complete.
3. Search candidate HMI/plugin directories and package manifests for the bundle path `car_climate`, AppletId `0x205`, plugin registration records, and dependencies. Treat path/metadata matches as candidates, not proof.
4. If no separate implementation ELF exists, investigate whether the applet is delivered in a shared HMI host/plugin binary or another packaged resource. This remains a hypothesis until the package contents and runtime loading path are traced.

## Status

- Exact-token ELF scan: completed, zero hits.
- Scan completeness: unverified due to filename filters, archive-format limits and absent inventory counts.
- Applet implementation location: unresolved.
- Do not repeat the same scan unchanged; improve its coverage or inspect an unpacked filesystem/package inventory first.
