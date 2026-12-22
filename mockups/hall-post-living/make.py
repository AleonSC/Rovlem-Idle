"""Mockup: living light backdrops for the Reaper's Hall and the Trading Post. Writes the loops (4 s, 12 fps, 1x) and stills.

Run: python3 mockups/hall-post-living/make.py [still]   (Pillow + numpy; "still" writes only the stills)
Then: node mockups/hall-post-living/shot.js   (the page sketches)
"""

import os
import sys
from multiprocessing import Pool

from PIL import Image

import hall
import post
from kit import N, gif

OUT = os.path.dirname(os.path.abspath(__file__))
JOBS = [("hall", "", 0), ("hall", "", 1)] + [("post", k, tall) for tall in (0, 1) for k in post.ORDER]


def scene(kind, look, tall):
    if kind == "hall":
        return hall.Hall(hall.TALL if tall else hall.WIDE)
    return post.Post(post.TALL if tall else post.WIDE, look)


def run(job):
    kind, look, tall = job
    s = scene(*job)
    if "still" in sys.argv[1:]:
        return s.frame(6 / N)
    fr = [s.frame(i / N) for i in range(N)]
    extra = ((34, 60, 60, 80), (355, 120, 420, 200), (185, 180, 210, 215)) if kind == "hall" and not tall else ((20, 70, 60, 90), (30, 150, 160, 175), (330, 70, 460, 130), (30, 200, 180, 250)) if not tall else ((10, 130, 60, 150), (10, 170, 150, 200))
    gif(fr, os.path.join(OUT, "-".join(k for k in (kind, look, "tall" if tall else "") if k) + ".gif"), extra)
    return fr[6]


def main():
    with Pool() as p:
        st = p.map(run, JOBS)
    up = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)  # noqa: E731
    up(st[0], 3).save(os.path.join(OUT, "0-hall.png"))
    sheet = Image.new("RGB", (480 * 4 + 8, 270 * 4 + 8), (13, 11, 9))
    for i, im in enumerate(st[2:6]):
        sheet.paste(up(im, 2), (968 * (i % 2), 548 * (i // 2)))
    sheet.save(os.path.join(OUT, "1-post-day-dusk-night-dawn.png"))
    tall = Image.new("RGB", (328 * 5 - 8, 568), (13, 11, 9))
    for i, im in enumerate([st[1]] + st[6:]):
        tall.paste(up(im, 2), (328 * i, 0))
    tall.save(os.path.join(OUT, "2-tall.png"))


if __name__ == "__main__":
    main()
