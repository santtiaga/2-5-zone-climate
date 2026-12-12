#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
KIT_REF="60ffd3c80c311d6ac410754f258725816cb76b67"
SDK_DIR="${OAP_SDK_DIR:-$ROOT/oap-sdk}"
WORK_DIR="${BUILD_DIR:-$(mktemp -d)}"
KEEP_BUILD_DIR="${KEEP_BUILD_DIR:-0}"

cleanup() {
  if [ "$KEEP_BUILD_DIR" != "1" ]; then rm -rf "$WORK_DIR"; fi
}
trap cleanup EXIT INT TERM

if [ ! -f "$SDK_DIR/index.js" ] || [ ! -f "$SDK_DIR/package.json" ]; then
  echo "BMW oap-sdk not found at: $SDK_DIR" >&2
  echo "Extract it from your own MGU using kit/tools/extract_sdk.js; see docs/ID7-INSTALL.md." >&2
  exit 2
fi

git clone --quiet https://github.com/cauliflowermossgrape/idrive7-apps.git "$WORK_DIR/idrive7-apps"
git -C "$WORK_DIR/idrive7-apps" checkout --quiet "$KIT_REF"

UPSTREAM="$WORK_DIR/idrive7-apps"
APP="$UPSTREAM/apps/zone_climate"
mkdir -p "$APP"
cp "$ROOT/app.json" "$ROOT/main.js" "$ROOT/climate_state.js" \
   "$ROOT/climate_scale_geometry.js" "$ROOT/catalog_grabber.js" \
   "$ROOT/someip_interpreter.js" "$APP/"
cp -R "$SDK_DIR" "$UPSTREAM/oap-sdk"

node "$ROOT/tests/state.test.js"
node "$ROOT/tests/climate_scale_geometry.test.js"

(
  cd "$UPSTREAM"
  python3 kit/tools/make_kit.py zone_climate
)

set -- "$UPSTREAM"/dist/zone_climate@*.mgu
if [ ! -f "$1" ]; then
  echo "Build finished but no zone_climate .mgu package was found." >&2
  exit 3
fi

mkdir -p "$ROOT/dist"
cp "$1" "$ROOT/dist/"
cp "$UPSTREAM/dist/mgu-custom-apps.tar.gz" "$ROOT/dist/"
rm -rf "$ROOT/dist/mgu-custom-apps"
cp -R "$UPSTREAM/dist/mgu-custom-apps" "$ROOT/dist/"
cp "$UPSTREAM/deploy/push-to-car.sh" "$ROOT/dist/"
cp "$UPSTREAM/deploy/push-to-car.ps1" "$ROOT/dist/"
echo "Installable ID7 package: $ROOT/dist/$(basename "$1")"
echo "Complete MGU install kit: $ROOT/dist/mgu-custom-apps.tar.gz"
