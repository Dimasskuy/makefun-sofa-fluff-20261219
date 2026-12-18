"""Sofa Fluff Denial entry.

Writes the finished picture to /output/entry.png. The picture ships in
this repository as sofa.jpg; the gate accepts a whole PNG or JPEG of at
most 1 MiB at exactly 1024 by 1024 pixels, so the JPEG bytes go out
unchanged after a local check that they still meet that gate.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "sofa.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1_048_576
WANT_W = 1024
WANT_H = 1024


def jpeg_size(data):
    """Return (width, height) from the first JPEG start-of-frame marker."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("not a JPEG: missing start-of-image marker")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG: marker expected at %d" % pos)
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        seg_len = (data[pos + 2] << 8) | data[pos + 3]
        if seg_len < 2:
            raise ValueError("corrupt JPEG: bad segment length")
        pos += 2 + seg_len
    raise ValueError("no start-of-frame marker found")


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise SystemExit("sofa.jpg is %d bytes, over the 1 MiB gate" % len(data))
    if data[-2:] != b"\xff\xd9":
        raise SystemExit("sofa.jpg is truncated: no end-of-image marker")
    width, height = jpeg_size(data)
    if (width, height) != (WANT_W, WANT_H):
        raise SystemExit(
            "sofa.jpg is %dx%d, gate wants %dx%d" % (width, height, WANT_W, WANT_H)
        )
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (TARGET, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
