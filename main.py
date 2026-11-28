#!/usr/bin/env python3
"""Entry program for the make.fun "Melody in Frame" competition.

The program/v1 harness runs this file twice in a sandbox with no network.
Each run must produce the same bytes at $MAKEFUN_OUTPUT_DIR/entry.png, so
the program simply validates the pre-rendered entry.png that ships in this
repository and copies it to the output directory unchanged.

Gate checks applied before copying (any failure exits non-zero):
  * the file exists and is at most 1 MiB,
  * it starts with the PNG signature,
  * its IHDR declares exactly 1024x1024 pixels,
  * the copy is byte-identical to the source (SHA-256 compared).

Standard library only. render.py rebuilds entry.png deterministically.

Usage: MAKEFUN_OUTPUT_DIR=<dir> python3 main.py
  <dir>  output directory; entry.png is written there (default /output).
Exit code is 0 on success, 1 on any validation failure.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIDE = 1024
BYTE_CAP = 1048576  # 1 MiB, the competition cap

REPO_DIR = Path(__file__).resolve().parent
SOURCE_IMAGE = REPO_DIR / "entry.png"
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def die(message):
    print(f"melody-in-frame-2: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_image(data):
    if len(data) > BYTE_CAP:
        die(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        die("entry.png does not start with the PNG signature")
    width, height = struct.unpack(">II", data[16:24])
    if width != SIDE or height != SIDE:
        die(f"entry.png is {width}x{height}, the gate wants {SIDE}x{SIDE}")
    return width, height


def main():
    if not SOURCE_IMAGE.is_file():
        die(f"entry.png missing next to main.py ({SOURCE_IMAGE})")

    data = SOURCE_IMAGE.read_bytes()
    width, height = check_image(data)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT_DIR / "entry.png"
    destination.write_bytes(data)

    if hashlib.sha256(destination.read_bytes()).digest() != hashlib.sha256(data).digest():
        die("the copied entry.png does not match the source bytes")

    print(f"melody-in-frame-2: wrote {destination} ({len(data)} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
