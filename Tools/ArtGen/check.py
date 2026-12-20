#!/usr/bin/env python3
"""Fails when the committed sprites don't match what artgen.py draws (someone hand-edited a PNG, or changed a
draw function without rebuilding). Rebuilds the art, then compares pixels with the committed files, so a
different Pillow or zlib version (different bytes, same picture) doesn't count. Needs Pillow, numpy and git."""
import io
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ART = "Assets/Resources/Art"


def git(*args):
    return subprocess.run(("git",) + args, cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout


def pixels(data):
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    return img.size, img.tobytes()


def main():
    subprocess.run([sys.executable, os.path.join(ROOT, "Tools", "ArtGen", "artgen.py"), "build"],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    bad = []
    for line in git("status", "--porcelain", "--", ART).decode().splitlines():
        state, path = line[:2], line[3:].strip('"')
        if not path.endswith(".png"):
            continue
        if "?" in state:
            bad.append(path + ": drawn by artgen.py but not committed")
        elif "D" in state:
            bad.append(path + ": committed but no longer drawn by artgen.py")
        else:
            with open(os.path.join(ROOT, path), "rb") as f:
                if pixels(f.read()) != pixels(git("show", "HEAD:" + path)):
                    bad.append(path + ": differs from what artgen.py draws")
    for b in bad:
        print(b)
    print("ART %s (%d out of date)" % ("FAIL" if bad else "OK", len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
