#!/usr/bin/env python3
"""Talk blips for the typing mockup: a short soft woody "tok" per two letters, lower for Hale, higher for you, with a
small random pitch step so it reads as speech. Writes talk_blip.wav (one blip) and track.wav (the whole mockup)."""
import json, sys, wave, os
import numpy as np
SR = 22050
rng = np.random.default_rng(3)
D = os.path.dirname(os.path.abspath(__file__))

def blip(f, sec=0.045):
    t = np.arange(int(SR * sec)) / SR
    fr = f * (1 + 0.25 * np.exp(-t / 0.006))          # tiny pitch drop at the start: a "tok", not a beep
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    e = np.clip(t / 0.003, 0, 1) * np.exp(-t / 0.014)
    return x * e

def write(path, x, peak=0.6):
    x = x / (np.abs(x).max() + 1e-9) * peak
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

info = json.load(open(os.path.join(D, 'blips.json')))
out = np.zeros(int(SR * (info['total'] + 0.2)))
steps = [0, 2, 4, 2, -1, 0, 3]
for b in info['blips']:
    base = 300 if b['you'] else 190
    f = base * 2 ** (steps[rng.integers(len(steps))] / 12)
    c = blip(f) * (0.8 + 0.2 * rng.random()); i = int(b['at'] * SR)
    out[i:i + len(c)] += c[:len(out) - i]
write(os.path.join(D, 'track.wav'), out)
write(os.path.join(D, 'talk_blip.wav'), blip(190))
