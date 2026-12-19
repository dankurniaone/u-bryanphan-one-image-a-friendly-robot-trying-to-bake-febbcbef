#!/usr/bin/env python3
"""Copy the robot baker picture to where the judge reads it.

The picture ships beside this file as entry.png (JPEG bytes, which
the gate accepts). Standard library only: read the bytes, check the
size cap, write them out unchanged, flour dust and all.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.png"
MAX_BYTES = 1024 * 1024


def targets():
    paths = []
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        paths.append(Path(env) / "entry.png")
    paths.append(Path("/output/entry.png"))
    paths.append(Path.cwd() / "output" / "entry.png")
    seen, out = set(), []
    for p in paths:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def main():
    data = PICTURE.read_bytes()
    if not data or len(data) > MAX_BYTES:
        raise SystemExit("entry.png missing or over the 1 MiB cap")
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise SystemExit("entry.png is not a complete JPEG")
    written = []
    for dest in targets():
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            written.append(str(dest))
        except OSError:
            pass
    if not written:
        raise SystemExit("entry.png could not be written anywhere")
    print("wrote", len(data), "bytes to", ", ".join(written))


if __name__ == "__main__":
    main()
