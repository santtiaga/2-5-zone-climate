#!/usr/bin/env python3
"""Build the current root-level climate app on the MGU using its SDK donor.

MGU Store creates ./oap-sdk from a stock BMW app when build.sdk is declared.
The public App Kit is fetched at a pinned revision; no BMW SDK is stored here.
"""
import json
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
KIT_PREFIXES = (
    "kit/runtime/", "kit/platform/", "kit/localization/", "kit/tools/oapgen/"
)
KIT_FILES = {
    "kit/tools/build.py",
    "kit/tools/pack_data.py",
    "kit/tools/localize.py",
    "kit/tools/locale-revisions.json",
    "kit/tools/make_icon.js",
}

def fetch_kit():
    if (ROOT / "kit/tools/build.py").is_file():
        return
    print("Fetching pinned iDrive App Kit…", flush=True)
    with tempfile.TemporaryDirectory(prefix="zone-climate-kit-") as tmp:
        archive_path = Path(tmp) / "app-kit.tar.gz"
        request = urllib.request.Request(
            ARCHIVE_URL,
            headers={"User-Agent": "2-5-zone-climate-mgu-store-builder"},
        )
        with urllib.request.urlopen(request, timeout=180) as response:
            with archive_path.open("wb") as target:
                shutil.copyfileobj(response, target)
        with tarfile.open(str(archive_path), "r:gz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                parts = PurePosixPath(member.name).parts
                if len(parts) < 2:
                    continue
                relative = PurePosixPath(*parts[1:]).as_posix()
                if relative not in KIT_FILES and not relative.startswith(KIT_PREFIXES):
                    continue
                destination = (ROOT / relative).resolve()
                if ROOT.resolve() not in destination.parents:
                    raise RuntimeError("Unsafe path in App Kit archive: " + relative)
                destination.parent.mkdir(parents=True, exist_ok=True)
                source = archive.extractfile(member)
                if source is None:
                    continue
                with source, destination.open("wb") as target:
                    shutil.copyfileobj(source, target)
                os.chmod(str(destination), member.mode & 0o755 or 0o644)
    if not (ROOT / "kit/tools/build.py").is_file():
        raise RuntimeError("Pinned App Kit archive lacks kit/tools/build.py")

def stage_current_app(stage):
    manifest = ROOT / "app.json"
    if not manifest.is_file():
        raise RuntimeError("Root app.json is missing")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("id") != APP_ID:
        raise RuntimeError("Root app.json id does not match Store build id: " + APP_ID)
    shutil.copy2(str(manifest), str(stage / "app.json"))
    # The current main branch keeps the application entry point and its local
    # modules at the repository root. Stage every root-level JS module so that
    # newly added require('./…') dependencies are not silently omitted.
    for source in ROOT.glob("*.js"):
        shutil.copy2(str(source), str(stage / source.name))
    assets = ROOT / "assets"
    if assets.is_dir():
        shutil.copytree(str(assets), str(stage / "assets"), dirs_exist_ok=True)
    icon = ROOT / "icon.png"
    if icon.is_file():
        shutil.copy2(str(icon), str(stage / "icon.png"))

def main():
    sdk = ROOT / "oap-sdk"
    if not (sdk / "index.js").is_file() or not (sdk / "package.json").is_file():
        raise RuntimeError(
            "MGU Store did not provide oap-sdk. Check build.sdk and mgu-deploy >= 0.3.2."
        )
    fetch_kit()
    apps = ROOT / "apps"
    apps.mkdir(exist_ok=True)
    stage = apps / APP_ID
    if stage.exists():
        raise RuntimeError("Temporary app staging path already exists: " + str(stage))
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    try:
        stage.mkdir()
        stage_current_app(stage)
        for old in dist.glob(APP_ID + "@*.tgz"):
            old.unlink()
        print("Building current main-branch app " + APP_ID + " against this MGU's SDK donor…", flush=True)
        subprocess.run(
            [sys.executable, str(ROOT / "kit/tools/build.py"), APP_ID],
            cwd=str(ROOT),
            check=True,
        )
        version = json.loads((stage / "app.json").read_text(encoding="utf-8"))["version"]
        package = dist / (APP_ID + "@" + version + ".tgz")
        if not package.is_file() or package.stat().st_size == 0:
            raise RuntimeError("App Kit did not produce " + str(package))
        print("MGU Store package ready: " + str(package), flush=True)
    finally:
        shutil.rmtree(str(stage), ignore_errors=True)

if __name__ == "__main__":
    main()
