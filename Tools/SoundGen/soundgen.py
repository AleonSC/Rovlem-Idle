#!/usr/bin/env python3
"""Procedural sound effects and ambient music for Lemrov Idle (no samples, no downloads).

    python3 Tools/SoundGen/soundgen.py            # writes Assets/Resources/Audio/{Sfx,Music}/*.wav
    python3 Tools/SoundGen/soundgen.py --list     # names only

Everything is synthesised with numpy from fixed seeds, so a rebuild gives identical files. Each recipe makes its own
generator (`r = np.random.default_rng(<a new seed>)`), never a shared one: then adding, removing or skipping a sound
(one with the owner's own mp3 is skipped) can't change another.
Effects are short mono 22.05 kHz clips; music tracks are seamless loops (notes that run past the
end wrap round to the start). Never hand-edit the WAVs: change the recipe here and rebuild.
"""
import os
import sys
import wave

import numpy as np

SR = 22050
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Assets", "Resources", "Audio")


# ---------------- building blocks ----------------

def t(sec):
    return np.arange(int(SR * sec)) / SR


def env(n, attack=0.005, decay=0.2, curve=1.0):
    """Fast attack, exponential-ish decay over n samples."""
    x = np.arange(n) / SR
    a = np.clip(x / max(attack, 1e-4), 0, 1)
    d = np.exp(-np.maximum(x - attack, 0) / max(decay, 1e-4) * curve)
    return a * d


def sine(f, sec, phase=0.0):
    return np.sin(2 * np.pi * f * t(sec) + phase)


def first_rng(start):
    """The first sounds shared one generator (seed 7), each going on where the one before it stopped. They keep those
    places, `start` draws in, so they still sound the same. New sounds: a seed of their own instead."""
    r = np.random.default_rng(7)
    r.bit_generator.advance(start)
    return r


def noise(r, sec):
    return r.uniform(-1, 1, int(SR * sec))


def lowpass(x, cutoff):
    """One-pole low-pass (cheap and warm)."""
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def bell(f, sec, decay=0.4, partials=((1, 1), (2.76, 0.35), (5.4, 0.15))):
    n = int(SR * sec)
    out = np.zeros(n)
    for ratio, amp in partials:
        out += amp * sine(f * ratio, sec) * env(n, 0.002, decay / ratio ** 0.5)
    return out


def pluck(f, sec, decay=0.5, bright=0.5):
    n = int(SR * sec)
    s = sine(f, sec) + bright * 0.5 * sine(2 * f, sec) + bright * 0.25 * sine(3 * f, sec)
    return s * env(n, 0.004, decay)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def at(x, sec, total):
    """Place clip x at time sec inside a silent buffer of `total` seconds."""
    out = np.zeros(int(SR * total))
    i = int(SR * sec)
    m = min(len(x), len(out) - i)
    out[i:i + m] += x[:m]
    return out


def note(semis_from_a4):
    return 440.0 * 2 ** (semis_from_a4 / 12)


def normalize(x, peak=0.85):
    m = np.max(np.abs(x))
    return x if m == 0 else x * (peak / m)


def fade_out(x, sec=0.02):
    n = min(len(x), int(SR * sec))
    x = x.copy()
    x[-n:] *= np.linspace(1, 0, n)
    return x


# ---------------- effects ----------------

def chop():
    r = first_rng(0)
    thud = sine(110, 0.18) * env(int(SR * 0.18), 0.002, 0.05)
    crack = lowpass(noise(r, 0.18), 2500) * env(int(SR * 0.18), 0.001, 0.035)
    wood = bell(330, 0.18, 0.06, ((1, 1), (1.5, 0.5), (2.3, 0.3)))
    return mix(thud * 0.9, crack * 1.4, wood * 0.35)


def fish():
    r = first_rng(5071)
    sec = 0.6
    n = int(SR * sec)
    splash = lowpass(noise(r, sec), 1800) * env(n, 0.01, 0.12)
    bubbles = np.zeros(n)
    for k in range(5):
        f = r.uniform(500, 900)
        start = 0.08 + k * 0.07 + r.uniform(0, 0.02)
        b = np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.6, int(SR * 0.05))) / SR) * env(int(SR * 0.05), 0.003, 0.02)
        bubbles += at(b, start, sec)
    return mix(splash, bubbles * 0.4)


def smith():
    r = first_rng(18311)
    clang = bell(880, 0.9, 0.35, ((1, 1), (2.05, 0.6), (3.2, 0.4), (4.7, 0.25), (6.8, 0.12)))
    hit = highpass(noise(r, 0.04), 2000) * env(int(SR * 0.04), 0.0005, 0.008)
    return mix(clang * 0.55, hit)


def cook():
    r = first_rng(19193)
    sec = 0.7
    n = int(SR * sec)
    hiss = highpass(noise(r, sec), 3000)
    crackle = np.zeros(n)
    for _ in range(14):
        i = r.integers(0, n - 200)
        crackle[i:i + 60] += r.uniform(-1, 1, 60) * np.linspace(1, 0, 60)
    shape = np.minimum(1, np.arange(n) / (SR * 0.06)) * np.minimum(1, (n - np.arange(n)) / (SR * 0.25))
    return (hiss * 0.35 + crackle * 0.6) * shape


def pickpocket():
    r = first_rng(35474)
    sec = 0.28
    n = int(SR * sec)
    swish = lowpass(highpass(noise(r, sec), 800), 4000)
    shape = np.sin(np.pi * np.arange(n) / n) ** 2
    jingle = at(bell(2093, 0.15, 0.06), 0.16, sec) * 0.25
    return swish * shape + jingle


def caught():
    sec = 0.5
    n = int(SR * sec)
    f = np.linspace(330, 140, n)
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * env(n, 0.005, 0.25)
    thump = sine(70, sec) * env(n, 0.002, 0.08)
    return mix(lowpass(tone, 1500), thump)


def coin():
    sec = 0.35
    a = bell(note(14), 0.3, 0.1, ((1, 1), (3, 0.2)))   # B5
    b = bell(note(19), 0.3, 0.16, ((1, 1), (3, 0.2)))  # E6
    return mix(a, at(b, 0.07, sec))


def levelup():
    sec = 1.3
    out = np.zeros(int(SR * sec))
    for i, s in enumerate((3, 7, 10, 15)):  # C E G C
        out += at(bell(note(s), 0.9, 0.35), i * 0.09, sec)
    out += at(bell(note(22), 1.0, 0.5) * 0.5, 0.36, sec)  # G sparkle
    return out


def pet():
    sec = 0.6
    out = np.zeros(int(SR * sec))
    for i, (f0, f1) in enumerate(((900, 1300), (1100, 1600), (1300, 2000))):
        d = 0.09
        f = np.linspace(f0, f1, int(SR * d))
        chirp = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(f), 0.005, 0.04)
        out += at(chirp, 0.05 + i * 0.12, sec)
    return out


def click():
    r = first_rng(41648)
    return bell(1800, 0.05, 0.008, ((1, 1),)) * 0.6 + highpass(noise(r, 0.05), 3000) * env(int(SR * 0.05), 0.0005, 0.003) * 0.4


def hit():
    r = first_rng(42750)
    sec = 0.2
    n = int(SR * sec)
    f = np.linspace(160, 60, n)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.06)
    snap = lowpass(noise(r, sec), 3000) * env(n, 0.0005, 0.02)
    return mix(body, snap * 0.8)


def miss():
    r = first_rng(47160)
    sec = 0.25
    n = int(SR * sec)
    w = lowpass(highpass(noise(r, sec), 600), 2500)
    return w * np.sin(np.pi * np.arange(n) / n) ** 3 * 0.8


def eat():
    r = first_rng(52672)
    sec = 0.4
    out = np.zeros(int(SR * sec))
    for i in range(3):
        c = lowpass(noise(r, 0.06), 2200) * env(int(SR * 0.06), 0.002, 0.015)
        out += at(c, 0.02 + i * 0.11, sec)
    return out


def drink():
    """Tea: two soft gulps (a falling, bubbly low tone), then the cup set down on its saucer. Own fixed seed."""
    r = np.random.default_rng(33)
    sec = 0.62
    out = np.zeros(int(SR * sec))
    for start, f0 in ((0.0, 420), (0.17, 380)):
        n = int(SR * 0.13)
        f = np.linspace(f0, f0 * 0.45, n)
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.06)
        bubble = lowpass(r.uniform(-1, 1, n), 900) * env(n, 0.005, 0.04)
        out += at(lowpass(tone * 0.8 + bubble * 0.5, 1400), start, sec)
    clink = bell(2600, 0.2, 0.05) * 0.35 + at(bell(3900, 0.12, 0.03) * 0.12, 0, 0.2)
    out += at(clink, 0.42, sec)
    return out


def achievement():
    sec = 1.6
    out = np.zeros(int(SR * sec))
    for i, s in enumerate((-2, 2, 5)):  # G B D
        out += at(pluck(note(s), 0.5, 0.15, 0.8), i * 0.11, sec) * 0.7
    for s in (5, 9, 12, 17):  # D-major-ish chord ring
        out += at(bell(note(s), 1.2, 0.5), 0.36, sec) * 0.45
    return out


def gem():
    sec = 0.8
    out = np.zeros(int(SR * sec))
    for i, s in enumerate((19, 23, 26, 31)):
        out += at(bell(note(s), 0.5, 0.18), i * 0.05, sec) * 0.6
    return out


def carve():
    """Two quick knife strokes on wood. Own fixed seed, so adding it doesn't change the other sounds."""
    r = np.random.default_rng(21)
    sec = 0.32
    out = np.zeros(int(SR * sec))
    for start in (0.0, 0.14):
        n = int(SR * 0.12)
        scrape = lowpass(highpass(r.uniform(-1, 1, n), 1200), 5000) * env(n, 0.004, 0.05)
        knock = sine(240, 0.12) * env(n, 0.001, 0.02)
        out += at(scrape * 0.9 + knock * 0.4, start, sec)
    return out


def fletch():
    """Two quick shaving strokes along a shaft, then a soft feather brush. Own fixed seed, like carve()."""
    r = np.random.default_rng(45)
    sec = 0.40
    out = np.zeros(int(SR * sec))
    for start in (0.0, 0.11):
        n = int(SR * 0.09)
        out += at(lowpass(highpass(r.uniform(-1, 1, n), 1800), 6000) * env(n, 0.004, 0.04) * 0.8, start, sec)
    n = int(SR * 0.14)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 3000), 9000) * env(n, 0.03, 0.08) * 0.35, 0.24, sec)
    return out


def inscribe():
    """Three quick quill scratches, then a soft chime as the glyph takes. Own fixed seed, like carve()."""
    r = np.random.default_rng(33)
    sec = 0.45
    out = np.zeros(int(SR * sec))
    for start in (0.0, 0.07, 0.14):
        n = int(SR * 0.06)
        out += at(lowpass(highpass(r.uniform(-1, 1, n), 2500), 7000) * env(n, 0.003, 0.025) * 0.6, start, sec)
    out += at(bell(1320, 0.25, decay=0.15) * 0.25, 0.20, sec)
    return out


def forage():
    """A leafy rustle, then a soft snap as the stem is cut. Own fixed seed, like carve()."""
    r = np.random.default_rng(45)
    sec = 0.36
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.20)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 800), 3500) * env(n, 0.04, 0.07) * 0.7, 0.0, sec)
    n = int(SR * 0.05)
    snap = highpass(r.uniform(-1, 1, n), 2000) * env(n, 0.001, 0.012)
    out += at(snap * 0.9 + sine(520, 0.05) * env(n, 0.001, 0.015) * 0.3, 0.20, sec)
    return out


def trap():
    """Hunter: a rope pulled tight, then the jaws snap shut: a hard click, a short iron ring and a thud in the grass. Own
    fixed seed, like carve()."""
    r = np.random.default_rng(91)
    sec = 0.55
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.12)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 500), 2200) * env(n, 0.07, 0.03) * 0.35, 0.0, sec)
    n = int(SR * 0.05)
    out += at(highpass(r.uniform(-1, 1, n), 1800) * env(n, 0.001, 0.010) * 0.8, 0.12, sec)
    out += at(bell(830, 0.30, decay=0.09, partials=((1, 1), (1.51, 0.6), (2.76, 0.4), (4.1, 0.2))) * 0.32, 0.12, sec)
    n = int(SR * 0.16)
    out += at((sine(118, 0.16) * 0.7 + lowpass(r.uniform(-1, 1, n), 500) * 0.5) * env(n, 0.002, 0.05), 0.13, sec)
    return out


def pyre():
    """Devotion: a soft whoosh as the offering catches, crackles, then a low temple chime. Own fixed seed, like carve()."""
    r = np.random.default_rng(57)
    sec = 0.7
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.25)
    out += at(lowpass(r.uniform(-1, 1, n), 900) * env(n, 0.06, 0.12) * 0.7, 0.0, sec)
    for start in (0.10, 0.17, 0.26, 0.31):
        k = int(SR * 0.02)
        out += at(highpass(r.uniform(-1, 1, k), 1800) * env(k, 0.001, 0.01) * 0.5, start, sec)
    out += at(bell(660, 0.4, decay=0.25) * 0.2, 0.22, sec)
    return out


def brew():
    """Herblore: a few thick bubbles popping in the cauldron, then the clink of a glass vial. Own fixed seed, like carve()."""
    r = np.random.default_rng(71)
    sec = 0.6
    out = np.zeros(int(SR * sec))
    for start, f in ((0.00, 180), (0.08, 240), (0.15, 160), (0.22, 210)):
        n = int(SR * 0.06)
        t = np.arange(n) / SR
        pop = np.sin(2 * np.pi * (f + 900 * t) * t) * env(n, 0.002, 0.05) * 0.45
        out += at(pop + lowpass(r.uniform(-1, 1, n), 600) * env(n, 0.001, 0.03) * 0.15, start, sec)
    out += at(bell(1760, 0.3, decay=0.12) * 0.18, 0.30, sec)
    return out


def harvest():
    """A hoe biting the soil (a dull thud with a gritty scrape), then the crop pulled free with a leafy rustle.
    Own fixed seed, like carve()."""
    r = np.random.default_rng(46)
    sec = 0.42
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.08)
    out += at(lowpass(r.uniform(-1, 1, n), 600) * env(n, 0.002, 0.03) * 0.9 + sine(110, 0.08) * env(n, 0.001, 0.03) * 0.5, 0.0, sec)
    n = int(SR * 0.06)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 1500), 5000) * env(n, 0.005, 0.03) * 0.4, 0.04, sec)
    n = int(SR * 0.18)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 900), 4000) * env(n, 0.03, 0.08) * 0.6, 0.20, sec)
    return out


def tend():
    """A pitchfork tossing hay: a soft stab into straw, a dry rustling sweep, a light thump as it lands.
    Own fixed seed, like harvest()."""
    r = np.random.default_rng(47)
    sec = 0.45
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.05)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 700), 3500) * env(n, 0.002, 0.03) * 0.6, 0.0, sec)
    n = int(SR * 0.2)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 1200), 6000) * env(n, 0.04, 0.1) * 0.45, 0.06, sec)
    n = int(SR * 0.07)
    out += at(lowpass(r.uniform(-1, 1, n), 500) * env(n, 0.002, 0.04) * 0.7 + sine(95, 0.07) * env(n, 0.001, 0.03) * 0.3, 0.30, sec)
    return out


def hammer():
    """Construction: two hammer knocks on a wooden plank (a woody thump with a hard click on the strike), the second
    a touch lower as the nail sinks home. Own fixed seed, like tend()."""
    r = np.random.default_rng(48)
    sec = 0.5
    out = np.zeros(int(SR * sec))
    for start, f, gain in ((0.0, 220, 0.9), (0.20, 190, 1.0)):
        n = int(SR * 0.12)
        tt = np.arange(n) / SR
        body = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 38) * 0.6 + np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 60) * 0.25
        knock = lowpass(r.uniform(-1, 1, n), 1400) * env(n, 0.001, 0.025) * 0.5
        click = highpass(r.uniform(-1, 1, int(SR * 0.008)), 3000) * env(int(SR * 0.008), 0.0005, 0.004) * 0.35
        out += at((body + knock) * gain, start, sec)
        out += at(click * gain, start, sec)
    return out


def _grind(r, sec, start_hz, end_hz):
    """Stone sliding on stone: low rumble noise whose brightness sweeps, with a slow wobble."""
    n = int(SR * sec)
    x = r.uniform(-1, 1, n)
    lo = lowpass(x, start_hz)
    hi = lowpass(x, end_hz)
    k = np.linspace(0, 1, n)
    wobble = 0.75 + 0.25 * np.sin(2 * np.pi * 9 * t(sec))
    return (lo * (1 - k) + hi * k) * wobble


def shutter_close():
    """The keep doors sliding shut (0.5 s grind that swells) and slamming: a deep thud, a clank of the iron bands
    and a short stone rattle. Own fixed seed, like carve()."""
    r = np.random.default_rng(57)
    sec = 0.95
    out = np.zeros(int(SR * sec))
    g = _grind(r, 0.5, 300, 900) * np.linspace(0.25, 1, int(SR * 0.5)) ** 1.5
    out += at(g * 0.5, 0.0, sec)
    n = int(SR * 0.45)
    thud = (sine(55, 0.45) + 0.6 * sine(82, 0.45)) * env(n, 0.002, 0.12)
    out += at(thud * 1.1 + lowpass(r.uniform(-1, 1, n), 400) * env(n, 0.001, 0.05) * 0.8, 0.5, sec)
    out += at(bell(310, 0.35, decay=0.09, partials=((1, 1), (2.41, 0.6), (3.9, 0.4))) * 0.35, 0.5, sec)
    n = int(SR * 0.3)
    out += at(highpass(r.uniform(-1, 1, n), 1500) * env(n, 0.01, 0.06) * 0.15, 0.53, sec)
    return out


def shutter_open():
    """The keep doors opening: an iron latch clank, then the halves grinding apart and fading out."""
    r = np.random.default_rng(58)
    sec = 0.75
    out = np.zeros(int(SR * sec))
    out += at(bell(420, 0.25, decay=0.06, partials=((1, 1), (2.7, 0.5), (4.2, 0.3))) * 0.45, 0.0, sec)
    n = int(SR * 0.05)
    out += at(highpass(r.uniform(-1, 1, n), 1800) * env(n, 0.001, 0.01) * 0.5, 0.0, sec)
    g = _grind(r, 0.6, 800, 250) * np.concatenate([np.linspace(0.3, 1, int(SR * 0.1)), np.linspace(1, 0, int(SR * 0.6) - int(SR * 0.1))])
    out += at(g * 0.55, 0.08, sec)
    return out


def sail():
    """A wave slapping the hull, then the creak of a line hauled tight. Own fixed seed, like carve()."""
    r = np.random.default_rng(46)
    sec = 0.55
    n = int(SR * 0.30)
    wash = lowpass(r.uniform(-1, 1, n), 900) * env(n, 0.06, 0.16)
    out = at(wash * 0.9, 0.0, sec)
    n = int(SR * 0.16)
    tt = np.arange(n) / SR
    f = 190 + 70 * tt / tt[-1]  # rope creak: a rising rasp
    creak = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tt)) * env(n, 0.01, 0.06)
    out += at(lowpass(creak, 2200) * 0.35, 0.24, sec)
    return out


def survey():
    """A map unfolded with a papery crackle, then two quick pen scratches as the sighting is marked.
    Own fixed seed, like carve()."""
    r = np.random.default_rng(47)
    sec = 0.42
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.16)
    crackle = highpass(r.uniform(-1, 1, n), 1800) * env(n, 0.01, 0.06) * (r.uniform(0, 1, n) > 0.55)
    out += at(lowpass(crackle, 7000) * 0.7, 0.0, sec)
    for start in (0.22, 0.31):
        n = int(SR * 0.06)
        scratch = lowpass(highpass(r.uniform(-1, 1, n), 3000), 8000) * env(n, 0.004, 0.025)
        out += at(scratch * 0.5, start, sec)
    return out


# ---- event stingers (each its own fixed seed, so adding them leaves the sounds above unchanged) ----

def proficiency():
    """A node's proficiency level: two quick steel bells, rising (softer and shorter than levelup)."""
    sec = 0.6
    out = np.zeros(int(SR * sec))
    for i, s in enumerate((10, 17)):  # G D
        out += at(bell(note(s), 0.45, 0.18, ((1, 1), (3.1, 0.25))), i * 0.08, sec) * 0.7
    return out


def quest():
    """Quest complete: a plucked run up, then a held chord and a high ring."""
    sec = 1.8
    out = np.zeros(int(SR * sec))
    for i, s in enumerate((-9, -5, -2, 3)):  # C E G C
        out += at(pluck(note(s), 0.4, 0.15, 0.7), i * 0.1, sec) * 0.6
    for s in (3, 7, 10, 15):
        out += at(bell(note(s), 1.3, 0.55), 0.42, sec) * 0.4
    out += at(bell(note(27), 1.0, 0.5) * 0.3, 0.5, sec)
    return out


def claim():
    """Claiming a reward (daily task, rank): coins spill onto a soft chime."""
    sec = 0.8
    out = np.zeros(int(SR * sec))
    for i, s in enumerate((14, 19, 17, 21)):
        out += at(bell(note(s), 0.25, 0.08, ((1, 1), (3, 0.2))) * 0.6, i * 0.05, sec)
    out += at(bell(note(10), 0.6, 0.3) * 0.5, 0.18, sec)
    return out


def area():
    """A new area opens: a low horn swell and a fifth above it."""
    sec = 1.2
    n = int(SR * sec)
    swell = np.sin(np.pi * np.arange(n) / n) ** 1.5
    horn = sum(sine(note(-21) * k, sec) * a for k, a in ((1, 1), (2, 0.5), (3, 0.25), (4, 0.12))) * swell
    fifth = sum(sine(note(-14) * k, sec) * a for k, a in ((1, 1), (2, 0.4))) * swell
    return lowpass(horn * 0.6 + at(fifth[: int(SR * 0.9)] * 0.4, 0.3, sec), 1800)


def deny():
    """A refusal or a stopped action: two low, dull buzzes."""
    sec = 0.32
    out = np.zeros(int(SR * sec))
    for i in range(2):
        n = int(SR * 0.1)
        tone = np.sign(np.sin(2 * np.pi * 150 * t(0.1))) * env(n, 0.004, 0.05)
        out += at(lowpass(tone, 900) * 0.5, i * 0.14, sec)
    return out


def notify():
    """A soft tick for info notices (new daily tasks, a quest step done)."""
    sec = 0.3
    return mix(bell(note(19), 0.25, 0.08, ((1, 1),)) * 0.6, at(bell(note(24), 0.2, 0.06, ((1, 1),)) * 0.4, 0.06, sec))


def kill():
    """A monster falls: a heavy thump and a dusty puff."""
    r = np.random.default_rng(61)
    sec = 0.5
    n = int(SR * sec)
    f = np.linspace(110, 40, n)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.12)
    puff = lowpass(r.uniform(-1, 1, n), 1200) * env(n, 0.02, 0.15) * 0.5
    return mix(thump, at(puff, 0.03, sec))


def crit():
    """A critical hit: the hit's thump, harder and brighter, with a metal ring on top."""
    r = np.random.default_rng(62)
    sec = 0.35
    n = int(SR * sec)
    f = np.linspace(220, 55, n)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.08)
    snap = lowpass(r.uniform(-1, 1, n), 5000) * env(n, 0.0005, 0.03)
    ring = bell(1250, 0.3, 0.08, ((1, 1), (2.4, 0.5))) * 0.3
    return mix(body, snap, ring)


def equip():
    """Putting gear on: a short metal clink and a leather rustle."""
    r = np.random.default_rng(63)
    sec = 0.3
    n = int(SR * 0.12)
    rustle = lowpass(highpass(r.uniform(-1, 1, n), 800), 3000) * env(n, 0.01, 0.04) * 0.4
    return mix(at(rustle, 0, sec), at(bell(1700, 0.2, 0.05, ((1, 1), (2.7, 0.4))) * 0.5, 0.05, sec))


# ---- The menus: parchment, and a bell on hover (the owner's pick from mockups/ui-nav-sounds; Core/Audio/UiSounds.cs says
# when each plays and how loud). Each has its own fixed seed, like carve(). ----

def _paper(r, sec, lo, hi, peak=0.4, grain=0.5):
    """Parchment moving: noise whose brightness goes from lo to hi Hz, loudest at `peak` (0..1), broken up by fibres."""
    n = int(SR * sec)
    x = highpass(r.uniform(-1, 1, n), 250)
    k = np.linspace(0, 1, n)
    y = lowpass(lowpass(x, lo), lo * 1.6) * (1 - k) + lowpass(lowpass(x, hi), hi * 1.6) * k
    shape = np.where(k < peak, np.sin(np.pi / 2 * k / peak), np.cos(np.pi / 2 * (k - peak) / (1 - peak))) ** 1.6
    m = max(3, int(sec / 0.005))  # slow random swells (about 5 ms each), not clicks
    fibres = np.interp(np.arange(n), np.linspace(0, n, m), r.uniform(0, 1, m))
    return y * shape * (1 - grain + grain * 1.6 * fibres)


def _pat(r, f=150, sec=0.12, decay=0.022):
    """A page or a hand landing on paper: a soft low thump with a muffled edge."""
    n = int(SR * sec)
    sweep = f * (1 + 0.5 * np.exp(-t(sec) / 0.008))
    thump = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * env(n, 0.003, decay)
    return thump + lowpass(lowpass(r.uniform(-1, 1, n), 900), 900) * env(n, 0.002, 0.012) * 0.9


def _seq(sec, *hits):
    """(start, level, clip)... in one buffer, centred on zero."""
    x = sum(at(c * g, s, sec) for s, g, c in hits)
    return x - x.mean()


def nav():
    """A page opens: a sheet flicked over, landing softly."""
    r = np.random.default_rng(920)
    return _seq(0.26, (0, 1.7, _paper(r, 0.12, 1000, 3000, 0.65)), (0.095, 0.55, _pat(r, 170)))


def tab():
    """A tab, a filter, an entry in a book's list: the corner of a page, ticked."""
    r = np.random.default_rng(921)
    return _seq(0.10, (0, 1, _paper(r, 0.05, 3200, 1700, 0.18, 0.3)), (0.012, 0.18, _pat(r, 260, 0.07, 0.012)))


def unfold():
    """A section folds open: two crinkles, the second brighter."""
    r = np.random.default_rng(922)
    return _seq(0.24, (0, 0.8, _paper(r, 0.075, 900, 2000, 0.4, 0.8)), (0.07, 1.2, _paper(r, 0.11, 1700, 3400, 0.35, 0.8)))


def fold():
    """A section folds shut: a falling crinkle and a pat."""
    r = np.random.default_rng(923)
    return _seq(0.24, (0, 1.2, _paper(r, 0.09, 3000, 1300, 0.35, 0.8)), (0.075, 0.5, _pat(r, 190)))


def open_sfx():
    """A window or popup opens: a scroll unrolls, its edge flapping loose."""
    r = np.random.default_rng(924)
    x = _paper(r, 0.26, 900, 3000, 0.55, 0.5)
    k = np.linspace(0, 1, len(x))
    x *= 0.65 + 0.35 * np.sin(2 * np.pi * (14 * k + 5 * k * k) * 0.26 * 2)
    return _seq(0.34, (0, 1.6, x), (0.235, 0.35, _pat(r, 210)))


def close_sfx():
    """A window or popup closes: a book shut."""
    r = np.random.default_rng(925)
    return _seq(0.28, (0, 1.0, _paper(r, 0.09, 2400, 800, 0.4)), (0.07, 1, _pat(r, 165, 0.18, 0.032)))


def page():
    """A book's page turns: lifted, swept over, settled."""
    r = np.random.default_rng(926)
    return _seq(0.38, (0, 0.5, _paper(r, 0.06, 2400, 1600, 0.3, 0.8)), (0.045, 1.5, _paper(r, 0.24, 900, 3200, 0.6, 0.45)),
                (0.27, 0.4, _pat(r, 180, 0.1)))


def switch_on():
    """A switch in Settings: a stamp pressed onto paper."""
    r = np.random.default_rng(927)
    return _seq(0.14, (0, 0.9, _paper(r, 0.035, 2400, 3600, 0.5, 0.3)), (0.04, 0.8, _pat(r, 330, 0.09, 0.016)))


def switch_off():
    """The same stamp, lower."""
    r = np.random.default_rng(928)
    return _seq(0.14, (0, 0.7, _paper(r, 0.035, 2600, 1500, 0.4, 0.3)), (0.04, 0.8, _pat(r, 205, 0.09, 0.018)))


def locked():
    """A page that isn't open yet: two flat pats on a shut book."""
    r = np.random.default_rng(929)
    return _seq(0.26, (0, 1, _pat(r, 235, 0.12, 0.02)), (0.105, 0.75, _pat(r, 205, 0.12, 0.02)))


def hover():
    """The mouse moves onto something clickable: a tiny gold bell struck with felt (a G, which sits in all three music
    tracks), damped at once. Played quietly: it rings on every row the mouse crosses."""
    r = np.random.default_rng(950)
    sec, d, f = 0.1, 0.016, 783.99
    x = t(sec)
    bell_ = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x / (d * k)) for m, a, k in
                ((1, 1, 1), (2.0, 0.16, 0.5), (2.76, 0.12, 0.22), (5.4, 0.04, 0.08))) * np.clip(x / 0.002, 0, 1)
    felt = lowpass(r.uniform(-1, 1, len(x)), 2200) * env(len(x), 0.001, 0.003) * 0.25
    return _seq(sec, (0, 1, bell_ + felt))


def reaper():
    """The reaper arrives: a low, slow bell with a dark undertone."""
    sec = 1.6
    n = int(SR * sec)
    toll = bell(note(-26), 1.6, 0.8, ((1, 1), (2.0, 0.4), (2.76, 0.3)))
    drone = lowpass(sine(note(-33), sec) + 0.5 * sine(note(-32), sec), 300) * env(n, 0.2, 0.6) * 0.5
    return mix(toll, drone)


def double():
    """A gather came out doubled: two cartoony rising blips."""
    sec = 0.4
    out = np.zeros(int(SR * sec))
    for start, f0, f1, d in ((0, 250, 550, 0.07), (0.1, 350, 800, 0.08)):
        f = np.linspace(f0, f1, int(SR * d))
        out += at(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(f), 0.003, 0.04), start, sec)
    return out


def talk():
    """Dialogue blip: a short soft woody "tok" with a tiny pitch drop at the start, played every second letter while a
    line types. The UI pitches it per speaker (lower for NPCs, higher for you) with a random step so it sounds like talk."""
    sec = 0.045
    x = t(sec)
    fr = 190 * (1 + 0.25 * np.exp(-x / 0.006))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    tone = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    return tone * np.clip(x / 0.003, 0, 1) * np.exp(-x / 0.014)


def cast():
    """Arcana: a soft airy swish as the wand comes down, then a rising three-note shimmer as the spell takes.
    Own fixed seed, like carve()."""
    r = np.random.default_rng(83)
    sec = 0.6
    out = np.zeros(int(SR * sec))
    n = int(SR * 0.16)
    out += at(lowpass(highpass(r.uniform(-1, 1, n), 1200), 5000) * env(n, 0.05, 0.08) * 0.35, 0.0, sec)
    for k, (start, f) in enumerate(((0.14, 1047), (0.20, 1319), (0.26, 1568))):
        out += at(bell(f, 0.32, decay=0.14) * (0.16 + 0.03 * k), start, sec)
    return out


def wisp():
    """Divination: light drawn out of a wisp: a breath of air that swells and rises with a soft wavering tone, then three glass
    drops as it runs into the jar. Own fixed seed, like carve()."""
    r = np.random.default_rng(97)
    sec = 0.7
    n = int(SR * 0.34)
    x = np.arange(n) / n
    swell = np.sin(np.pi * x) ** 1.5
    air = lowpass(highpass(r.uniform(-1, 1, n), 2200), 6500) * swell * 0.16
    f = (520 + 420 * x * x) * (1 + 0.012 * np.sin(2 * np.pi * 9 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.6 * np.sin(ph * 1.006) + 0.25 * np.sin(2 * ph)) * swell * 0.13
    out = at(air + tone, 0.0, sec)
    for start, f, k in ((0.27, 1760, 0.15), (0.34, 1319, 0.13), (0.43, 2093, 0.10)):
        out += at(bell(f, 0.26, decay=0.10, partials=((1, 1), (2.76, 0.18))) * k, start, sec)
    return out


SFX = {
    "chop": chop, "fish": fish, "smith": smith, "cook": cook,
    "pickpocket": pickpocket, "caught": caught, "coin": coin, "levelup": levelup, "pet": pet,
    "click": click, "hit": hit, "miss": miss, "eat": eat, "achievement": achievement,
    "gem": gem, "carve": carve, "fletch": fletch, "inscribe": inscribe, "forage": forage, "trap": trap, "sail": sail, "harvest": harvest, "survey": survey,
    "shutter_close": shutter_close, "shutter_open": shutter_open, "drink": drink,
    "proficiency": proficiency, "quest": quest, "claim": claim, "area": area, "deny": deny, "notify": notify,
    "kill": kill, "crit": crit, "equip": equip, "open": open_sfx, "close": close_sfx, "reaper": reaper,
    "hover": hover, "pyre": pyre, "brew": brew, "double": double, "tend": tend, "build": hammer, "talk": talk,
    "cast": cast, "nav": nav, "tab": tab, "unfold": unfold, "fold": fold, "page": page, "switch_on": switch_on,
    "switch_off": switch_off, "locked": locked, "wisp": wisp,
}


# ---------------- music ----------------

def pad(freqs, sec):
    n = int(SR * sec)
    x = t(sec)
    out = np.zeros(n)
    for f in freqs:
        for det in (-0.25, 0.25):
            out += np.sin(2 * np.pi * (f + det) * x) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * x + f))
    shape = np.minimum(1, x / 1.2) * np.minimum(1, (sec - x) / 1.5)
    return lowpass(out * shape, 900)


def loop_track(chords, bpm, bars_per_chord, scale, seed, pluck_density, bass=True):
    """Chord pads + sparse pentatonic plucks + soft bass; exactly len(chords)*bars_per_chord bars."""
    r = np.random.default_rng(seed)
    beat = 60.0 / bpm
    bar = beat * 4
    total = len(chords) * bars_per_chord * bar
    n = int(SR * total)
    out = np.zeros(n + SR * 4)  # room for tails, wrapped below

    def add(x, sec):
        i = int(SR * sec)
        out[i:i + len(x)] += x

    for ci, chord in enumerate(chords):
        start = ci * bars_per_chord * bar
        dur = bars_per_chord * bar
        add(pad([note(s) / 2 for s in chord], dur + 1.0) * 0.12, start)
        if bass:
            for b in range(bars_per_chord):
                add(pluck(note(chord[0] - 24), bar * 0.9, 0.6, 0.2) * 0.35, start + b * bar)
                add(pluck(note(chord[0] - 24 + 7), beat * 0.9, 0.35, 0.2) * 0.18, start + b * bar + beat * 2)
        steps = bars_per_chord * 8
        for k in range(steps):
            if r.random() < pluck_density:
                s = scale[r.integers(0, len(scale))]
                add(pluck(note(s), 1.4, 0.45, 0.4) * r.uniform(0.12, 0.2), start + k * beat / 2)
    # wrap tails into the start so the loop is seamless
    tail = out[n:]
    out = out[:n]
    out[:len(tail)] += tail
    return normalize(out, 0.6)


def music_skills():
    # D major-ish, relaxed: D  Bm  G  A
    return loop_track([(5, 9, 12), (2, 5, 9), (-2, 2, 5), (0, 4, 7)], 84, 2, [12, 14, 16, 19, 21, 24, 26], 11, 0.32)


def music_combat():
    # A minor, a touch more urgent: Am F C G
    return loop_track([(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)], 104, 2, [12, 15, 17, 19, 22, 24], 23, 0.45)


# Keys are music slot names (MusicTracks.cs): menu, gameplay, combat, skill_<id>.
MUSIC = {"gameplay": music_skills, "combat": music_combat}


# ---------------- output ----------------

def write_wav(path, x):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data)


def build():
    for folder, table, peak, fade in (("Sfx", SFX, 0.8, True), ("Music", MUSIC, None, False)):
        d = os.path.join(OUT, folder)
        os.makedirs(d, exist_ok=True)
        for name, fn in table.items():
            if any(f.startswith(name + ".") and not f.endswith((".wav", ".meta")) for f in os.listdir(d)):
                print("%-6s %-14s kept (own track)" % (folder, name))
                continue
            x = fn()
            if peak:
                x = normalize(x, peak)
            if fade:
                x = fade_out(x)
            write_wav(os.path.join(d, name + ".wav"), x)
            print("%-6s %-14s %5.2fs" % (folder, name, len(x) / SR))


if __name__ == "__main__":
    if "--list" in sys.argv:
        print("\n".join(list(SFX) + list(MUSIC)))
    else:
        build()
