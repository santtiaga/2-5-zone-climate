#!/usr/bin/env python3
"""Build the ID7 climate app on the MGU using its own BMW SDK donor.

The MGU Store supplies oap-sdk from a stock app through build.sdk. This script
fetches only the pinned, open-source App Kit build/runtime files; no BMW SDK is
downloaded or committed.
"""
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path, PurePosixPath

UPSTREAM_COMMIT = "60ffd3c80c311d6ac410754f258725816cb76b67"
ARCHIVE_URL = (
    "https://codeload.github.com/cauliflowermossgrape/idrive7-apps/"
    "tar.gz/" + UPSTREAM_COMMIT
)
ROOT = Path(__file__).resolve().parents[1]
APP_ID = sys.argv[1] if len(sys.argv) > 1 else "zone_climate"

# These are the same shared build inputs declared by idrive7-apps/mgu-repo.json.
PREFIXES = ("kit/runtime/", "kit/platform/", "kit/localization/", "kit/tools/oapgen/")
FILES = {
    "kit/tools/build.py",
    "kit/tools/pack_data.py",
    "kit/tools/localize.py",
    "kit/tools/locale-revisions.json",
    "kit/tools/make_icon.js",
}

def fetch_kit():
    required = ROOT / "kit/tools/build.py"
    if required.is_file():
        return

    print("Fetching pinned iDrive 7 App Kit sources…", flush=True)
    with tempfile.TemporaryDirectory(prefix="zone-climate-kit-") as tmp:
        archive_path = Path(tmp) / "idrive7-apps.tar.gz"
        request = urllib.request.Request(
            ARCHIVE_URL,
            headers={"User-Agent": "2-5-zone-climate-mgu-store-builder"},
        )
        with urllib.request.urlopen(request, timeout=180) as response:
            with archive_path.open("wb") as out:
                shutil.copyfileobj(response, out)

        with tarfile.open(str(archive_path), "r:gz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                parts = PurePosixPath(member.name).parts
                if len(parts) < 2:
                    continue
                relative = PurePosixPath(*parts[1:]).as_posix()
                if relative not in FILES and not relative.startswith(PREFIXES):
                    continue
                destination = (ROOT / relative).resolve()
                if ROOT.resolve() not in destination.parents:
                    raise RuntimeError("Unsafe path in App Kit archive: " + relative)
                destination.parent.mkdir(parents=True, exist_ok=True)
                source = archive.extractfile(member)
                if source is None:
                    continue
                with source, destination.open("wb") as out:
                    shutil.copyfileobj(source, out)
                os.chmod(str(destination), member.mode & 0o755 or 0o644)

    if not required.is_file():
        raise RuntimeError("Pinned App Kit archive did not contain kit/tools/build.py")

def main():
    sdk = ROOT / "oap-sdk"
    if not (sdk / "index.js").is_file() and not (sdk / "package.json").is_file():
        raise RuntimeError(
            "The MGU Store did not provide oap-sdk. Check build.sdk in mgu-repo.json."
        )

    app = ROOT / "apps" / APP_ID
    if not (app / "app.json").is_file() or not (app / "main.js").is_file():
        raise RuntimeError("Missing app.json or main.js for " + APP_ID)

    fetch_kit()
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.glob(APP_ID + "@*.tgz"):
        old.unlink()

    print("Building " + APP_ID + " against the SDK donor from this MGU…", flush=True)
    subprocess.run(
        [sys.executable, str(ROOT / "kit/tools/build.py"), APP_ID],
        cwd=str(ROOT),
        check=True,
    )

    version = __import__("json").loads((app / "app.json").read_text(encoding="utf-8"))["version"]
    package = dist / (APP_ID + "@" + version + ".tgz")
    if not package.is_file() or package.stat().st_size == 0:
        raise RuntimeError("App Kit did not produce " + str(package))
    print("MGU Store package ready: " + str(package), flush=True)

if __name__ == "__main__":
    main()
