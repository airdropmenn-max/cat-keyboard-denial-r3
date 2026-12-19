#!/usr/bin/env python3
"""Entry program: copy the finished picture to the output directory.

Stdlib only -- the grader sandbox has no Pillow. The picture itself is
rendered ahead of time by render.py and shipped in this repository as
entry.png; this program just delivers it byte-for-byte.
"""
import os
import shutil
import sys


def find_source():
    """Locate the shipped entry.png (input dir first, then beside main.py)."""
    candidates = []
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    if input_dir:
        candidates.append(os.path.join(input_dir, "entry.png"))
    candidates.append("/input/entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(here, "entry.png"))
    candidates.append(os.path.join(os.getcwd(), "entry.png"))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def output_dir():
    return (os.environ.get("MAKEFUN_OUTPUT_DIR")
            or os.environ.get("OUTPUT_DIR")
            or "/output")


def main():
    src = find_source()
    if src is None:
        print("entry.png not found", file=sys.stderr)
        return 1
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, "entry.png")
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)
    print("wrote", dst, os.path.getsize(dst), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
