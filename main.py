"""Hand the little robot baker picture over to the judge.

robot.jpg sits next to this script. The harness reads one image from
/output/entry.png and its gate takes PNG or JPEG bytes there, at most
1 MiB and exactly 1024 by 1024. So the job here is small: confirm the
shipped file really is that picture, then stream it to the output
paths byte for byte, flour dust and lopsided loaf included.
"""

import hashlib
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ROOT, "robot.jpg")
BYTE_CAP = 1_048_576
SIDE = 1024
CHUNK = 65_536


def frame_size(blob):
    """Pull (width, height) from the first JPEG start-of-frame segment."""
    offset = 2
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
           0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while offset + 9 <= len(blob):
        if blob[offset] != 0xFF:
            break
        tag = blob[offset + 1]
        if tag == 0xDA:  # entropy-coded scan begins, header is over
            break
        seg_len = int.from_bytes(blob[offset + 2:offset + 4], "big")
        if tag in sof:
            height = int.from_bytes(blob[offset + 5:offset + 7], "big")
            width = int.from_bytes(blob[offset + 7:offset + 9], "big")
            return width, height
        offset += 2 + seg_len
    raise ValueError("robot.jpg has no readable JPEG frame header")


def inspect(path):
    """Return the file size once the picture passes every gate check."""
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError("robot.jpg is empty")
    if size > BYTE_CAP:
        raise ValueError("robot.jpg is %d bytes, cap is %d" % (size, BYTE_CAP))
    with open(path, "rb") as handle:
        blob = handle.read()
    if blob[:2] != b"\xff\xd8" or blob[-2:] != b"\xff\xd9":
        raise ValueError("robot.jpg is not a complete JPEG")
    width, height = frame_size(blob)
    if (width, height) != (SIDE, SIDE):
        raise ValueError(
            "robot.jpg measures %dx%d, want %dx%d" % (width, height, SIDE, SIDE)
        )
    return size, hashlib.sha256(blob).hexdigest()


def destinations():
    """Grader location first, then local mirrors for a manual run."""
    paths = [
        "/output/entry.png",
        os.path.join(os.getcwd(), "output", "entry.png"),
        os.path.join(ROOT, "output", "entry.png"),
    ]
    unique = []
    for path in paths:
        if path not in unique:
            unique.append(path)
    return unique


def deliver(source):
    done = []
    for dest in destinations():
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(source, "rb") as src, open(dest, "wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK)
            if os.path.getsize(dest) != os.path.getsize(source):
                os.unlink(dest)
                raise OSError("short copy, removed the partial file")
        except OSError as err:
            print("skip %s: %s" % (dest, err), file=sys.stderr)
            continue
        done.append(dest)
    return done


def main():
    size, digest = inspect(SOURCE)
    written = deliver(SOURCE)
    if not written:
        print("no output path was writable", file=sys.stderr)
        return 1
    for dest in written:
        print("wrote %s (%d bytes, sha256 %s)" % (dest, size, digest[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
