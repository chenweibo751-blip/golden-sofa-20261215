#!/usr/bin/env python3
"""Deny Everything: the golden retriever and the sofa.

One editorial-cartoon picture: a golden retriever sits proudly in the
middle of an exploded sofa cushion, white fluff everywhere, one paw
raised in calm denial and a tuft of stuffing stuck to its nose.

The program copies the committed entry.png to the output directory
(/output in the grader, ./output locally, or $MAKEFUN_OUTPUT_DIR)
and prints the path it wrote. Deterministic: same bytes every run.
"""

import os
import shutil
import stat
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB


def output_dir() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    grader = Path("/output")
    if grader.is_dir() and os.access(grader, os.W_OK):
        return grader
    return Path(__file__).resolve().parent / "output"


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    data = source.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG")
    if not 0 < len(data) <= MAX_BYTES:
        raise SystemExit(f"entry.png must be 1..{MAX_BYTES} bytes, got {len(data)}")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise SystemExit("entry.png is missing a valid IHDR chunk")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if not (16 <= width <= 8192 and 16 <= height <= 8192):
        raise SystemExit(f"entry.png dimensions out of range: {width}x{height}")
    if width * height > 64_000_000:
        raise SystemExit(f"entry.png has too many pixels: {width}x{height}")
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    if not target_dir.is_dir():
        raise SystemExit(f"output path is not a directory: {target_dir}")
    if target_dir.stat().st_uid == os.geteuid():
        os.chmod(
            target_dir,
            stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH,
        )
    target = target_dir / "entry.png"
    shutil.copyfile(source, target)
    os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(target)


if __name__ == "__main__":
    main()
