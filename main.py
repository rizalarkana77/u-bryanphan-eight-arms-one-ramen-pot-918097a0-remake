#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot (remake) — emit the square illustration.

The picture ships beside this program as entry.png (1024x1024). Running
the program validates that file and copies it, unchanged, to the output
path the competition harness reads: /output/entry.png. Set OUTPUT_DIR
to redirect the copy for local testing.
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTWORK = HERE / "entry.png"
LIMIT = 1_048_576  # 1 MiB gate


def png_dimensions(blob: bytes) -> tuple[int, int]:
    """Read width/height from a PNG IHDR chunk, rejecting non-PNG data."""
    if len(blob) < 24 or blob[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png: missing PNG signature")
    if blob[12:16] != b"IHDR":
        raise SystemExit("entry.png: first chunk is not IHDR")
    if b"IEND" not in blob[-16:]:
        raise SystemExit("entry.png: truncated, no IEND chunk at the end")
    return struct.unpack(">II", blob[16:24])


def load_artwork() -> bytes:
    blob = ARTWORK.read_bytes()
    if len(blob) > LIMIT:
        raise SystemExit(f"entry.png: {len(blob)} bytes exceeds {LIMIT}")
    size = png_dimensions(blob)
    if size != (1024, 1024):
        raise SystemExit(f"entry.png: expected 1024x1024, found {size}")
    return blob


def destination() -> Path:
    override = os.environ.get("OUTPUT_DIR")
    base = Path(override) if override else Path("/output")
    return base / "entry.png"


def main() -> int:
    blob = load_artwork()
    target = destination()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
    except OSError:
        if os.environ.get("OUTPUT_DIR"):
            raise
        # No writable /output on this machine: keep the copy beside us.
        target = Path.cwd() / "output" / "entry.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
    print(f"entry.png -> {target} ({len(blob)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
