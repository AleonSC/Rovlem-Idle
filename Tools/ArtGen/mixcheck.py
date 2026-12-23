#!/usr/bin/env python3
"""Checks the game's outfit painter (Core LookPainter) against ArtGen: every outfit worn whole, and random mixes, drawn
the slow way by the poses themselves and put together by the game's code from Art/Parts. Prints what differs.

mixcheck.py [mixes] [seed]: how many random mixes on top of the full sets. Each goes over its own share of the clips, so
together they cover every clip. Needs Pillow, numpy and Mono."""
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anim  # noqa: E402
import artgen  # noqa: E402
from art import arms, jobs, mix_parts, outfit_art, wardrobe  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
IDS = wardrobe.IDS
LEGS = [o for o in IDS if not mix_parts.robed(o)]


def mixes(n, seed):
    """Every full set (a robe over the plain trousers), then n random ones."""
    r = random.Random(seed)
    return [(o, o, IDS[0] if mix_parts.robed(o) else o, o) for o in IDS] + [(r.choice(IDS), r.choice(IDS), r.choice(LEGS), r.choice(IDS)) for _ in range(n)]


def side(folder, i, mix, draws):
    """The clips of these groups in a mix. Returns their lines for MixCheck."""
    lines = []
    with mix_parts.side_mix(*mix):
        for draw in draws:
            for name, frames in draw().items():
                path = os.path.join(folder, "%d_%s.png" % (i, name))
                anim.sheet_of(name, frames).save(path, compress_level=1)
                lines.append(" ".join(("Anim", name) + mix + (path,)))
    return lines


def front(folder, i, mix):
    """A full set's portrait with every weapon, as the outfit's own picture draws it. (A mix has no picture to compare with.)"""
    lines = []
    for name, weapon, tool in mix_parts.looks():
        glove = arms.glove
        with mix_parts.wearing(mix[1]):
            hands = glove(mix_parts.SKIN)
            plain = outfit_art.front

            def dressed(c):
                with mix_parts.wearing(mix[1]):
                    plain(c)
            outfit_art.front, arms.glove = dressed, lambda skin: hands
            try:
                img = mix_parts.look(name, weapon, tool, artgen.SUBJECTS["player"][1])[name][0]
            finally:
                outfit_art.front, arms.glove = plain, glove
        path = os.path.join(folder, "%d_look_%s.png" % (i, name))
        img.save(path)
        lines.append(" ".join(("Look", name) + mix + (path,)))
    return lines


def main():
    n, seed = (int(a) for a in (sys.argv[1:] + ["40", "1"][len(sys.argv) - 1:])[:2])
    parts = os.environ.get("MIX_PARTS", anim.PARTS)
    draws = anim.player_draws()
    exe = os.path.join(HERE, "out", "MixCheck.exe")
    os.makedirs(os.path.dirname(exe), exist_ok=True)
    core = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(ROOT, "Assets", "Scripts", "Core")) for f in fs if f.endswith(".cs")]
    subprocess.run(["mcs", "-nologo", "-out:" + exe] + core + [os.path.join(ROOT, "Tools", "CoreTests", "Png.cs"), os.path.join(HERE, "mixcheck", "MixCheck.cs")], check=True)
    todo = mixes(n, seed)
    with tempfile.TemporaryDirectory() as folder:
        calls = [(front, folder, i, m) for i, m in enumerate(todo[:len(IDS)])]
        # A clip's metals differ in the tool alone, so each mix takes every fourth group, starting one further along.
        calls += [(side, folder, i, m, draws[i % 4::4] + (draws[-2:] if i < len(IDS) else [])) for i, m in enumerate(todo)]
        lines = [x for made in jobs.run(calls) for x in made]
        lists = []
        for k in range(4):
            lists.append(os.path.join(folder, "list%d.txt" % k))
            with open(lists[-1], "w") as f:
                f.write("\n".join(lines[k::4]) + "\n")
        runs = [subprocess.Popen(["mono", exe, parts, path]) for path in lists]
        return max(r.wait() for r in runs)


if __name__ == "__main__":
    sys.exit(main())
