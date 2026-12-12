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

Use the upstream App Kit revision pinned by this backup branch, then extract the SDK:

```sh
git clone https://github.com/cauliflowermossgrape/idrive7-apps.git
cd idrive7-apps
git checkout 60ffd3c80c311d6ac410754f258725816cb76b67
node kit/tools/extract_sdk.js ../x_call/javascript/app.js
```

This creates `oap-sdk/`. Keep that directory private and out of Git.

## Build the ID7 .mgu package

From the root of this application repository, with the extracted SDK copied to `oap-sdk/`:

```sh
sh scripts/build-id7.sh
```

Alternatively set `OAP_SDK_DIR=/absolute/path/to/oap-sdk`. The script stages only the ID7 backup app, runs the existing model/geometry tests, invokes the upstream full-kit builder (not preview-only), and copies both the `.mgu` and complete install kit into `dist/`: `mgu-custom-apps.tar.gz` plus the unpacked `mgu-custom-apps/` directory.

The resulting package is installable-format output; successful build does not by itself prove compatibility with the vehicle's exact firmware or climate SOME/IP catalog. Validate the package and target firmware before installation. Do not copy BMW's SDK into public Git history.

## Backup identity

- App ID: `zone_climate`
- Target HMI: `ID7`
- Version: `0.1.10`
- UI palette: graphite / neutral grey with amber `#E58A24`
- The earlier exact checkpoint remains at `checkpoint/id7-palette-before-neutral-orange` (commit `f03128a`).


## Install on the MGU

The full kit is built from the upstream deploy tooling, not from a hand-written installer. The build also copies the upstream SSH deploy helper to `dist/push-to-car.sh`. First run the non-mutating compatibility check:

```sh
KIT="$PWD/dist/mgu-custom-apps" HU=root@<MGU-IP> PORT=22 KEY=/path/to/id_mgu sh dist/push-to-car.sh check
```

Only if the check reports that the target is supported, install:

```sh
KIT="$PWD/dist/mgu-custom-apps" HU=root@<MGU-IP> PORT=22 KEY=/path/to/id_mgu sh dist/push-to-car.sh install
```

The upstream installer backs up the files it will touch before changing anything. It can restore the stock state with `KIT="$PWD/dist/mgu-custom-apps" HU=root@<MGU-IP> PORT=22 KEY=/path/to/id_mgu sh dist/push-to-car.sh restore`. Keep the first backup and do not proceed if `check` reports an unknown MainApp/firmware version. Installation requires an already-authorized root SSH connection; this project does not provide or bypass root access. The installer may restart the app platform and, depending on the renderer/controller-gate setup, reboot the head unit. Keep the vehicle parked and on stable 12 V power.

The generated kit contains the app plus the upstream deployment scripts, renderer assets and checksums. The standalone `.mgu` is the app bundle; the `.tar.gz` is the complete deployment kit intended for `push-to-car.sh`.
