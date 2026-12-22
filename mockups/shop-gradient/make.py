"""Repaints the owner's shop screenshot with the equipment slots' gradient (Art/Ui/slot_fill x a tint).
Usage: make.py <screenshot.png>. Writes before/a/b PNGs beside this file."""
import os, sys
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
src = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(float)
ramp = np.array(Image.open(os.path.join(here, "../../Assets/Resources/Art/Ui/slot_fill.png")).convert("RGB")).astype(float)[:, 0, 0] / 255
PANEL, PANEL2, PANEL3 = map(np.array, ((28., 24, 21), (38., 32, 27), (49., 41, 33)))
# The list fades out at the bottom: how dark each row is, read off the section's own background.
fade = np.ones(len(src))
for y in range(800, 843):
    fade[y] = min(1, src[y, 1000:1040].mean() / PANEL.mean())
def paint(img, box, flat, tint):
    x0, y0, x1, y1 = box
    for y in range(y0, min(y1, 843)):
        row = src[y, x0:x1]
        hit = (abs(row - flat * fade[y]) <= 2).all(axis=1)
        k = np.interp((y - y0) / (y1 - y0) * 31, range(32), ramp)
        img[y, x0:x1][hit] = tint * k * fade[y]
XS = (211, 352, 492, 632, 773, 913, 1053)
CARDS = [(211, 347, 344, 524)] + [(x, 594, x + 133, 772) for x in XS] + [(x, 781, x + 133, 959) for x in XS[:2]]
def build(sections):
    img = src.copy()
    if sections:
        for box in ((201, 303, 1243, 541), (201, 551, 1243, 971)): paint(img, box, PANEL, PANEL2)
        for box in ((466, 252, 631, 293), (639, 252, 805, 293), (813, 252, 978, 293)):
            for flat in (PANEL2, PANEL3): paint(img, box, flat, PANEL3)
    for box in CARDS: paint(img, box, PANEL2, PANEL3)
    return img
for name, img in (("before", src), ("a-cards", build(False)), ("b-everything", build(True))):
    im = Image.fromarray(img.round().astype("uint8")).crop((186, 186, 1258, 843))
    im.resize((im.width * 2, im.height * 2), Image.LANCZOS).save(os.path.join(here, name + ".png"))
