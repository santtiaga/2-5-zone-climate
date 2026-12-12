# ID7 installation through MGU Store

This branch publishes the preserved ID7-oriented 2-5 Zone Climate app as an MGU Store repository. The Store builds the installable OAP package on the head unit itself.

## What happens on the car

1. The Store reads `mgu-repo.json` from this GitHub branch.
2. It downloads the app source and runs `tools/build_unit.py` on the MGU.
3. The Store supplies `oap-sdk` through its `build.sdk` integration. The SDK donor is selected from stock BMW apps already on that head unit; it is not downloaded from GitHub or committed here.
4. The build script downloads the pinned open-source App Kit revision `60ffd3c80c311d6ac410754f258725816cb76b67`, stages its runtime/build tools, and runs the upstream `kit/tools/build.py`.
5. The resulting `zone_climate@0.1.10.tgz` is returned to the Store for installation.

The source repository contains no BMW SDK, donor application, VIN, provisioning data, SSH key or prebuilt SDK bundle.

## One-time Store setup

Add this public GitHub repository as a source in MGU Store:

- Repository: `santtiaga/2-5-zone-climate`
- Channel: `branch:store/id7-source-build`

Then select **2-5 Zone Climate** and install it. There is no separate SDK extraction, desktop build, file copy, SSH command or manual package installation.

## Build requirements and limits

- The MGU must be running a compatible MGU Store / mgu-updater. The `build.sdk` path requires `mgu-deploy` 0.3.2 or newer; the Store resolves the Python build tool and deploy dependency for the build.
- The MGU needs internet access while the build downloads the pinned public App Kit archive from GitHub. The repository explicitly enables the Store's per-build network proxy (`build.network: true`); no separate proxy setup is needed.
- The updater must be able to find a stock BMW donor app and generate `oap-sdk`. If it cannot, the Store build will stop with an SDK-donor error rather than installing a partial package.
- The app is marked for **ID7 only** in the repository source.
- The build uses the app's existing read-only climate status implementation. It does not write IHKA signals or actuate climate hardware.
- The app declares `idrive7-renderd` and `mgu-inputgate` as dependencies. MGU Store must be able to resolve compatible versions of both before installation.

## Versioning

The app version is taken from `apps/zone_climate/app.json`. To publish an update, increment that version and commit the change to this branch. The Store follows the branch's new commit and rebuilds on the MGU.

## Rollback

Remove the app from MGU Store using its normal **Remove** action. This removes the installed app package; it does not change BMW firmware or the original ID7 checkpoint branch.
