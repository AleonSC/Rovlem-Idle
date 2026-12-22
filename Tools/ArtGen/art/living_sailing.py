"""Sailing's backdrop in living light (mockups/sailing-backdrop): the harbour ("moored") and each voyage's own sea
(sail_places.py), lit per pixel by the sun or moon and every lamp over water that mirrors them (sail_light.py), as N-frame
loops at each look (night, dawn, day, dusk). backdrops.py writes "sailing_living_<scene>_<look>". Wide, the clear sky is left
see-through, so SailingBackdrop's own sky, drifting clouds and moving sun and moon show behind the land (the dome over the
Firmament is painted, so that one is solid); it draws the vessel and her reflection and wake, the pier, the lamps' flicker,
the beam, the gulls and the glitter path over them. Portrait ("sailing_<scene>_living_<look>_portrait") is the same places cropped round the
vessel, with everything drawn in. With the setting off, frame STILL of each is the scene (voyage.py saves them)."""

import math
import random

from . import sail_places as places
from . import sail_vessels as vessels
from .sail_light import LOOKS, TAU, W, H, HZ, Stage
from .sail_places import P

N, FPS = 32, 8  # SailingBackdrop.LiveLoopSeconds: 4 s
STILL = 10  # past the storm's lightning
SCENES = list(P)
TW, TH, THZ = 144, 256, 140
MARGIN = 14  # portrait is painted this much wider than it shows, for what the water's edge mirrors


def _lights(S, layers, boat=None):
    S.lights = [q for l in layers for q in l.lights]
    if boat:
        l, ox, oy = boat
        S.lights += [(x + ox, y + oy, r, c, k) for x, y, r, c, k in l.lights]


def _rain(S, t):
    r = random.Random(5)
    for _ in range(230):
        y = (r.uniform(0, S.h) + t * S.h * 4) % S.h
        x = (r.uniform(0, W) - y * .35) % W
        S.dots([(x - k * .4, y + k) for k in range(6)], (176, 188, 212), .38)


def foam(half, t, night):
    """Under way: her wake (points round the waterline's middle) and the spray at her bow."""
    r = random.Random(3)
    wake = []
    for _ in range(210):
        u = (r.random() + t) % 1
        x, y = half - 6 - u * (half * 2 + 66), 1 + r.uniform(-.6, 1) * (1 + u * 7)
        if r.random() > u * .75:
            wake += [(x, y), (x + 1, y)]
    spray = []
    for _ in range(46):
        v = (r.random() + t * 2) % 1
        spray.append((half - 3 + 10 * v * r.uniform(-.2, 1), -8 * math.sin(math.pi * v) * r.random()))
    return wake, spray, (.34, .4) if night else (.62, .75)


def frames(sid, tall=False):
    """A scene's loop at each look: {look: N frames}. (The looks share the drawing, only the light differs.)"""
    p = P[sid]
    h, hz = (TH, THZ) if tall else (H, HZ)
    storm, dome, moored = p.get("storm"), p.get("dome"), sid == "moored"
    x0, x1 = (max(0, p["crop"] - MARGIN), min(W, p["crop"] + TW + MARGIN)) if tall else (0, W)
    stages = {}
    for look, (_, _, _, (ox, up), _) in LOOKS.items():
        S = Stage(look, h, hz, p.get("dim", 1), p.get("sky"), not (storm or dome), x0, x1,
                  (p["crop"] + ox * TW / W, up * 1.4) if tall else None)
        if storm or dome:  # no sun reaches here: the lamps always tell
            S.lamps = max(S.lamps, .75)
        stages[look] = S
    out = {look: [] for look in LOOKS}
    kind = p.get("pboat", p["boat"])
    any_ = stages["day"]
    for i in range(N):
        t = i / N
        back = getattr(places, "back_" + sid)(any_, t)
        front = [places.pier(h, hz)] if moored else getattr(places, "front_" + sid, lambda S, t: [])(any_, t)
        boat = None
        if tall:
            if moored:
                places.cat(front[0], math.sin(TAU * t) > 0, places.CAT[0], places.CAT[1] + hz - HZ)
            wl = hz + (36 if moored else 42 + round(1.4 * math.sin(TAU * t)))
            b = vessels.boat(kind, t, 0 if moored else 1.0)
            boat = b, p["crop"] + TW // 2 - vessels.CX, wl - vessels.WL
        for look, S in stages.items():
            _lights(S, back + front, boat)
            amb = S.amb
            if storm and (t < .13 or .22 < t < .27):  # as back_edge's lightning
                S.amb = tuple(v + .5 for v in amb)
            S.begin()
            if tall and not (storm or dome):
                S.heaped(t, 6, len(sid) * 3 + 1)
            for l in back:
                S.put(l, t)
            if p.get("mist"):
                S.mist(hz - 5, 11, p["mist"], t)
            S.water(p["top"], p["deep"], t, p["chop"], p["mirror"], glitter=tall and not (storm or dome))
            if p.get("mist"):
                S.mist(hz + 2, 5, p["mist"] * .7, t, 12)
            if tall:
                S.mirror(*boat, wl, t)
            if not moored:
                for l in front:
                    S.put(l, t)
            if tall:
                if not moored:
                    at = boat[1] + vessels.CX
                    wake, spray, (wk, sk) = foam(vessels.KINDS[kind][1], t, look == "night")
                    S.dots([(x + at, y + wl) for x, y in wake], (238, 248, 252), wk)
                    S.dots([(x + at, y + wl) for x, y in spray], (250, 254, 255), sk)
                S.put(boat[0], t, boat[1], boat[2])
                if moored:
                    S.put(front[0], t)
                if not (storm or dome):
                    places.gulls(S, t, 13 if sid == "fishing" else 5, 10, hz - 26)
            elif sid == "fishing":
                places.gulls(S, t, 9, 10, hz - 26)  # after the catch, besides those SailingBackdrop flies over
            if storm:
                _rain(S, t)
            S.amb = amb
            out[look].append(S.finish(p["crop"], p["crop"] + TW) if tall else S.finish(clear=not dome))
    return out
