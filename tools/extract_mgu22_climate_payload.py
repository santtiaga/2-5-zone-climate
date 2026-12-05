#!/usr/bin/env python3
"""Extract BMW MGU22 climate widgets plus their generic button-bar slider assets.

This version explicitly includes the buttonbarslider delivery family even though
its directory name has no "climate" keyword. Original archive member paths are
preserved.
"""
from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

ID8_KEYWORDS = (
    "climate",
    "airdistribution",
    "airrecirculation",
    "temperatureadjustmentupperbody",
    "seatheating",
    "seatventilation",
    "buttonbarslider",
)


def relevant(path: str) -> bool:
    normalized = "/" + path.replace("\\", "/").strip("/").lower() + "/"

    if "/applet/car_climate/" in normalized:
        return True

    if "/common/id8/widget/" in normalized and "climate" in normalized:
        return True

    # buttonbarslider is deliberately explicit: its generic directory name
    # does not contain one of the climate-related tokens.
    if "/id8/" in normalized and any(token in normalized for token in ID8_KEYWORDS):
        return True

    return False


def extract(archive: Path, output: Path) -> tuple[int, int]:
    if not archive.is_file():
        raise FileNotFoundError(f"Archive not found: {archive}")
    output.parent.mkdir(parents=True, exist_ok=True)
    count = total = 0

    with zipfile.ZipFile(archive, "r") as src:
        bad = src.testzip()
        if bad:
            raise zipfile.BadZipFile(f"Source ZIP CRC failure at {bad}")

        with zipfile.ZipFile(
            output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
        ) as dst:
            for info in src.infolist():
                if info.is_dir() or not relevant(info.filename):
                    continue
                payload = src.read(info.filename)
                dst.writestr(info.filename, payload)
                count += 1
                total += len(payload)

    return count, total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Original MGU22 filesystem ZIP")
    parser.add_argument("--out", type=Path, default=Path("mgu22_climate_payload.zip"))
    args = parser.parse_args()

    count, total = extract(args.archive, args.out)
    print(f"Output: {args.out.resolve()}")
    print(f"Files extracted: {count}")
    print(f"Uncompressed bytes: {total:,}")
    print(f"Output bytes: {args.out.stat().st_size:,}")


if __name__ == "__main__":
    main()
