#!/usr/bin/env python3
"""Write the entry picture to the output directory.

The picture is a composite of freely licensed photographs (see the
credits in README.md). It is stored next to this script as robot.jpg,
a 1024x1024 JPEG. The scorer expects the image at /output/entry.png,
or under $MAKEFUN_OUTPUT_DIR when that variable is set.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "robot.jpg"


def output_path():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(out_dir) / "entry.png"


def check_source():
    data = SOURCE.read_bytes()
    if not data.startswith(b"\xff\xd8"):
        raise SystemExit(f"{SOURCE} is not a JPEG")
    if len(data) > 1_048_576:
        raise SystemExit(f"{SOURCE} is over the 1 MiB limit")
    return len(data)


def main():
    check_source()
    dest = output_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    size = dest.stat().st_size
    print(f"wrote {dest} ({size} bytes)")


if __name__ == "__main__":
    main()
