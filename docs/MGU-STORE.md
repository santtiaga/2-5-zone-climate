# MGU Store installation (main branch)

The default `main` branch is the Store source. It builds the current root-level app
(`app.json`, `main.js` and its JavaScript modules) on the head unit. It does not
use the older ID7-only snapshot or duplicate the app under `apps/zone_climate`.

## One-time setup

Add this public GitHub repository to MGU Store and choose the default branch
(`branch`, not a named feature branch). Select **2.5 Zone Climate** and install.

## What happens during installation

1. MGU Store reads `mgu-repo.json` from `main`.
2. The Store prepares `oap-sdk` from a stock BMW app already installed on that
   head unit, using its SDK-donor mechanism.
3. `tools/build_unit.py` downloads the pinned public App Kit revision
   `60ffd3c80c311d6ac410754f258725816cb76b67`.
4. The builder stages the current root-level JavaScript modules and assets into a
   temporary `apps/zone_climate` directory, then invokes the upstream App Kit.
   The temporary copy is removed after the build; the repository remains the
   single source of truth.
5. The resulting `zone_climate@<version>.tgz` is returned to MGU Store.

No manual SDK extraction, desktop build, file copying, SSH command or package
installation is part of this flow.

## Requirements and limitations

- MGU Store / mgu-updater must support repo-tree builds and the `build.sdk`
  donor integration. The donor extraction path requires `mgu-deploy` 0.3.2 or
  newer.
- The head unit needs internet access to download the pinned App Kit archive.
  `build.network: true` enables the Store-provided HTTP proxy for this build.
- The Store must be able to resolve the app's declared dependencies
  `idrive7-renderd` and `mgu-inputgate`. These are separate native tools, not
  built by this app's Python script.
- The app manifest advertises both ID7 and ID8. The Store filters installation
  against the HMI type reported by the head unit.
- A successful GitHub preview workflow does not prove donor extraction or
  installation on a physical MGU. Those two steps still require an actual
  Store build on compatible hardware.

## Rollback

Use MGU Store's normal Remove action to remove the installed app. This does not
modify BMW firmware or the repository's historical backup branches.
