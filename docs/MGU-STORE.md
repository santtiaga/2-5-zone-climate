# MGU Store installation (main branch)

The default `main` branch is the Store source. It builds the current application
from the repository's root-level JavaScript modules and assets. The Store's
manifest lives at `store/zone_climate/app.json`; it is a small metadata copy of
the root `app.json` because MGU Store requires a safe, non-root component path.
The build script stages the current root source into a temporary App Kit app
directory. There is still only one source of truth for application code.

## One-time setup

Add this public GitHub repository to MGU Store and choose the default branch
(`branch`). Select **2.5 Zone Climate** and install.

## What happens during installation

1. MGU Store reads `mgu-repo.json` from `main`.
2. The Store resolves the app's two native tools from this same repository:
   `idrive7-renderd` (GPU renderer) and `mgu-inputgate` (controller gate).
3. The Store prepares `oap-sdk` from a stock BMW app already installed on that
   head unit, using its SDK-donor mechanism.
4. `tools/build_unit.py` downloads the pinned public App Kit revision
   `23e128fc4c92d7803ba6daf32ef7c543de31a1d7`.
5. The builder stages the current root-level JavaScript modules and assets into a
   temporary `apps/zone_climate` directory, then invokes the upstream App Kit.
   The temporary copy is removed after the build.
6. The resulting `zone_climate@<version>.tgz` is returned to MGU Store.

No manual SDK extraction, desktop build, file copying, SSH command or package
installation is part of this flow.

## Requirements and limitations

- MGU Store / mgu-updater must support repo-tree builds and SDK-donor integration.
  The Python build needs `mgu-python`; the SDK extraction needs `mgu-deploy`
  0.3.2 or newer. The renderer tool's install hooks require `mgu-deploy` 0.6.1
  or newer, which satisfies both.
- The head unit needs internet access to download the pinned App Kit archive.
  `build.network: true` enables the Store-provided HTTP proxy for this build.
- The renderer and controller-gate tool packages are committed from the same
  pinned upstream App Kit revision, including their component manifests and
  required binaries. The app manifest's minimum versions are satisfied by the
  included tool versions.
- The app and both tools advertise ID7 and ID8. The Store filters installation
  against the HMI type reported by the head unit.
- A successful GitHub preview workflow does not prove SDK extraction, native
  tool activation or installation on a physical MGU. Those steps still require
  an actual Store install on compatible hardware.

## Rollback

Use MGU Store's normal Remove action to remove the app and, if no other app uses
them, the two optional native tools. This does not modify BMW firmware or
historical backup branches.
