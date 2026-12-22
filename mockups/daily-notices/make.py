"""Mockup: the Daily tasks page's scene, one still per look, with the portrait board's painted notices left off (the real
tasks hang there). Run: python3 make.py   then: node shot.js"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import living_daily as ld  # noqa: E402

tall = dict(ld.TALL, notes=[])
for name, scene in (("wide", ld.Hall(ld.WIDE)), ("tall", ld.Tall(tall))):
    for look in ("day", "night"):
        scene.frame(look, 0.3).save(os.path.join(HERE, "bg_%s_%s.png" % (name, look)))
