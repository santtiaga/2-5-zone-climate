# ID7 installable backup

This branch is the preserved ID7-oriented 2-5 Zone Climate build. It uses the neutral graphite surfaces and amber accent (`#E58A24`, secondary `#F2B45F`). The manifest targets **ID7 only**. It is intentionally separate from the MGU22 visual/research work.

## Current package status

The source backup is ready, but a real installable `.mgu` cannot be generated without BMW's `oap-sdk` extracted from the target head unit. The SDK is copyrighted firmware content, is not included in this repository, and must not be committed.

## Extract the SDK from the target MGU

On a computer with SSH access to the rooted head unit, copy the stock `x_call` app archive:

```sh
scp root@<MGU-IP>:'/usr/lib/oap-mainapp/preinstalled_apps/x_call@*.tgz' .
mkdir -p x_call
tar xzf x_call@*.tgz -C x_call
```

Check out the upstream kit at the revision pinned in `.github/workflows/mgu-preview.yml`, then extract the SDK:

```sh
git clone https://github.com/cauliflowermossgrape/idrive7-apps.git
cd idrive7-apps
git checkout 23e128fc4c92d7803ba6daf32ef7c543de31a1d7
node kit/tools/extract_sdk.js ../x_call/javascript/app.js
```

This creates `oap-sdk/`. Keep that directory private and out of Git.

## Build the ID7 .mgu package

From the root of this application repository, with the extracted SDK copied to `oap-sdk/`:

```sh
sh scripts/build-id7.sh
```

Alternatively set `OAP_SDK_DIR=/absolute/path/to/oap-sdk`. The script stages only the ID7 backup app, runs the existing model/geometry tests, invokes the full (not `--preview-only`) MGU App Kit build, and copies the resulting `.mgu` into `dist/`.

The resulting package is installable-format output; successful build does not by itself prove compatibility with the vehicle's exact firmware or climate SOME/IP catalog. Validate the package and target firmware before installation. Do not copy BMW's SDK into public Git history.

## Backup identity

- App ID: `zone_climate`
- Target HMI: `ID7`
- Version: `0.1.10`
- UI palette: graphite / neutral grey with amber `#E58A24`
- The earlier exact checkpoint remains at `checkpoint/id7-palette-before-neutral-orange` (commit `f03128a`).
