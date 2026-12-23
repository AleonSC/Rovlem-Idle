#!/usr/bin/env python3
"""Fails when the committed sprites (and Parts/parts.txt) don't match what artgen.py draws (someone hand-edited a PNG, or changed a
draw function without rebuilding). Rebuilds the art, then compares pixels with the committed files, so a
different Pillow or zlib version (different bytes, same picture) doesn't count. Needs Pillow, numpy and git.

check.py --key prints a key for everything the result depends on (the committed art, the generator, INPUTS, the
Pillow and numpy versions). CI skips the check when it has already passed with the same key."""
import hashlib
import io
import os
import runpy
import subprocess
import sys

import numpy
import PIL
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ART = "Assets/Resources/Art"
GENERATOR = "Tools/ArtGen"
# Game files the generator reads. Building through this script fails if it reads one that isn't listed, as CI
# wouldn't check the art again when that file changes.
INPUTS = ["Assets/Scripts/Core/Skills/Cartography.cs", "Assets/Scripts/Game/UI/Scenes/DayLight.cs"]


def git(*args):
    return subprocess.run(("git",) + args, cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout


def key():
    parts = [git("rev-parse", "HEAD:" + path).decode().strip() for path in [ART, GENERATOR] + INPUTS]
    return hashlib.sha256(" ".join(parts + [PIL.__version__, numpy.__version__]).encode()).hexdigest()[:32]


def draw():
    """artgen.py build, refusing to open a repository file that key() doesn't cover."""
    known = [os.path.join(ROOT, p) for p in INPUTS]
    inside = tuple(os.path.join(ROOT, p) + os.sep for p in (ART, GENERATOR))

    def opened(event, args):
        if event != "open" or not isinstance(args[0], str):
            return
        path = os.path.abspath(args[0])
        if path.startswith(ROOT + os.sep) and not path.startswith(inside) and path not in known and os.path.isfile(path):
            raise RuntimeError("the art generator reads %s: add it to INPUTS in Tools/ArtGen/check.py" % os.path.relpath(path, ROOT))
    sys.addaudithook(opened)
    sys.argv = ["artgen.py", "build"]
    sys.path.insert(0, os.path.join(ROOT, GENERATOR))
    runpy.run_path(os.path.join(ROOT, GENERATOR, "artgen.py"), run_name="__main__")


def pixels(data):
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    return img.size, img.tobytes()


def main():
    subprocess.run([sys.executable, os.path.abspath(__file__), "--draw"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    bad = []
    for line in git("status", "--porcelain", "--", ART).decode().splitlines():
        state, path = line[:2], line[3:].strip('"')
        text = path.endswith(("parts.txt", "Anim/monsters.txt"))
        if not path.endswith(".png") and not text:
            continue
        if "?" in state:
            bad.append(path + ": drawn by artgen.py but not committed")
        elif "D" in state:
            bad.append(path + ": committed but no longer drawn by artgen.py")
        elif text:
            bad.append(path + ": differs from what artgen.py writes")
        else:
            with open(os.path.join(ROOT, path), "rb") as f:
                if pixels(f.read()) != pixels(git("show", "HEAD:" + path)):
                    bad.append(path + ": differs from what artgen.py draws")
    for b in bad:
        print(b)
    print("ART %s (%d out of date)" % ("FAIL" if bad else "OK", len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--key" in sys.argv:
        print(key())
    elif "--draw" in sys.argv:
        draw()
    else:
        sys.exit(main())
