#!/usr/bin/env python3
"""Entry point for news-image-20261127 (program/v1, Python 3.13, stdlib only).

The entry image - one page summing up the world news of Friday
27 November 2026 - ships in this repository as entry.png, drawn by
build.py. This program copies it, byte for byte, to the output
directory: /output in the grader, or $MAKEFUN_OUTPUT_DIR locally.
Both grader runs therefore write identical bytes.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(OUT_DIR, "entry.png")
    shutil.copyfile(src, dst)
    # The grader runs this twice and compares bytes: fail loudly rather
    # than silently ship a short or corrupted copy.
    if os.path.getsize(src) != os.path.getsize(dst):
        raise SystemExit("copy mismatch: output size differs from entry.png")


if __name__ == "__main__":
    main()
