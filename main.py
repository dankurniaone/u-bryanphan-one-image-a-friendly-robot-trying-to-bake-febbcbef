#!/usr/bin/env python3
"""Write the robot picture to the make.fun output path.

The picture ships in this repo as robot.jpg, a 1024x1024 JPEG.
Running this file copies it to /output/entry.png, or to a path
given as the first argument for a local check.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "robot.jpg")
MAX_BYTES = 1_048_576


def jpeg_size(data):
    """Return (width, height) read from the JPEG start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("robot.jpg does not start with JPEG magic bytes")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker at offset %d" % pos)
        marker = data[pos + 1]
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            pos += 2  # standalone markers carry no length field
            continue
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9 or marker == 0xDA:
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no start-of-frame marker found in robot.jpg")


def main(argv):
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError("robot.jpg is %d bytes, over the 1 MiB cap" % len(data))
    width, height = jpeg_size(data)
    if (width, height) != (1024, 1024):
        raise ValueError("robot.jpg is %dx%d, want 1024x1024" % (width, height))
    if len(argv) > 1:
        target = argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        target = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    else:
        target = "/output/entry.png"
    folder = os.path.dirname(os.path.abspath(target))
    os.makedirs(folder, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (target, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
