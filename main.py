#!/usr/bin/env python3
"""news-26-b117-numbers: copy the pre-rendered entry image to the grader output dir.

Stdlib only (os, shutil, sys) -- the make.fun image grader runs with the
standard library only, so no PIL / numpy / third-party import may appear here.
The image itself is rendered at build time by gen.py (Pillow) and committed
to this repo as entry.png; this script only copies it into MAKEFUN_OUTPUT_DIR.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    # The entry image lives in the repo root, next to this script; the grader
    # copies the repo read-only, so we must never write beside main.py.
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        sys.stderr.write("entry.png missing next to main.py\n")
        return 1
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    # Sanity guard: the bounty caps the entry at 1 MiB; fail loudly if the
    # committed image ever grows past it instead of shipping a bad entry.
    if size > 1024 * 1024:
        sys.stderr.write("entry.png too large: %d bytes (cap 1 MiB)\n" % size)
        return 1
    sys.stdout.write("copied entry.png -> %s (%d bytes)\n" % (dst, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
