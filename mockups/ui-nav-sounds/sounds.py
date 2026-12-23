#!/usr/bin/env python3
"""UI navigation sounds mockup: three sets of eleven sounds, built with the game's own synth (Tools/SoundGen/soundgen.py).

    python3 sounds.py          # writes wav/<set>_<sound>.wav and assets.js (what index.html loads)

A set, once picked, moves into soundgen.py as it stands: every function below only uses its building blocks and its own
fixed seed. Loudness is matched across the sets (LEVELS: the volume AudioManager.Play would be given), so the
comparison is about character and not about which one is louder."""
import base64, json, os, sys, wave
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "SoundGen"))
from soundgen import SR, at, env, fade_out, highpass, lowpass, normalize, t, write_wav


def n_(r, sec):
    return r.uniform(-1, 1, int(SR * sec))


def modes(sec, parts, attack=0.0008):
    """Struck object: (Hz, level, decay seconds) per ringing mode."""
    x = t(sec)
    return sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x / d) for f, a, d in parts) * np.clip(x / attack, 0, 1)


def knock(r, f, size=1.0, sec=0.2, hard=1500):
    """Wood on wood: a few quick inharmonic modes and the dull scuff of the contact. Bigger = rings longer."""
    k = size
    body = modes(sec, ((f, 1, 0.034 * k), (f * 2.09, 0.55, 0.020 * k), (f * 3.43, 0.26, 0.011 * k), (f * 5.1, 0.1, 0.006 * k)))
    scuff = lowpass(n_(r, sec), hard) * env(int(SR * sec), 0.0008, 0.005)
    return body + scuff * 0.9


def iron(r, f, sec=0.12, decay=0.014):
    """A small iron part clicking home: short, dry, no ring to speak of."""
    return modes(sec, ((f, 1, decay), (f * 1.52, 0.6, decay * 0.7), (f * 2.31, 0.35, decay * 0.5)), 0.0004) \
        + highpass(n_(r, sec), 2500) * env(int(SR * sec), 0.0004, 0.002) * 0.5


def paper(r, sec, lo, hi, peak=0.4, grain=0.5, body=250):
    """Parchment moving: noise whose brightness goes from lo to hi Hz, loudest at `peak` (0..1), broken up by fibres."""
    n = int(SR * sec)
    x = highpass(n_(r, sec), body)
    k = np.linspace(0, 1, n)
    y = lowpass(lowpass(x, lo), lo * 1.6) * (1 - k) + lowpass(lowpass(x, hi), hi * 1.6) * k
    shape = np.where(k < peak, np.sin(np.pi / 2 * k / peak), np.cos(np.pi / 2 * (k - peak) / (1 - peak))) ** 1.6
    # Fibres: slow random swells (about 5 ms each), not clicks.
    m = max(3, int(sec / 0.005))
    fib = np.interp(np.arange(n), np.linspace(0, n, m), r.uniform(0, 1, m))
    return y * shape * (1 - grain + grain * 1.6 * fib)


def pat(r, f=150, sec=0.12, decay=0.022):
    """A page or a hand landing on paper: a soft low thump with a muffled edge."""
    n = int(SR * sec)
    fr = f * (1 + 0.5 * np.exp(-t(sec) / 0.008))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.003, decay) + lowpass(lowpass(n_(r, sec), 900), 900) * env(n, 0.002, 0.012) * 0.9


G4, D5, G5, A5, C6, D6 = 392.0, 587.33, 783.99, 880.0, 1046.5, 1174.66


def chime(r, f, sec=0.4, decay=0.11):
    """A small gold bell struck with felt: nearly a pure note, a glassy glint that dies at once."""
    x = modes(sec, ((f, 1, decay), (f * 2.0, 0.16, decay * 0.5), (f * 2.76, 0.12, decay * 0.22), (f * 5.4, 0.04, decay * 0.08)), 0.002)
    return x + lowpass(n_(r, sec), 2200) * env(int(SR * sec), 0.001, 0.003) * 0.25


def seq(sec, *hits):
    """(start, level, clip)..."""
    return sum(at(c * g, s, sec) for s, g, c in hits)


# ---- A Timber: the planks and iron the banners are made of ----
def a_nav(r):    return seq(0.24, (0, 1, knock(r, 247, 1.2)), (0.05, 0.16, iron(r, 1650)))
def a_tab(r):    return seq(0.12, (0, 1, knock(r, 392, 0.75, 0.11, 2200)))
def a_unfold(r): return seq(0.22, (0, 0.5, knock(r, 294, 0.6)), (0.042, 0.7, knock(r, 349, 0.6)), (0.08, 1, knock(r, 440, 0.7)))
def a_fold(r):   return seq(0.24, (0, 0.6, knock(r, 392, 0.6)), (0.038, 0.7, knock(r, 311, 0.6)), (0.074, 1, knock(r, 247, 0.85)))
def a_open(r):   return seq(0.34, (0, 0.4, iron(r, 1480)), (0.02, 1.5, paper(r, 0.13, 350, 1300, 0.7, 0.7, 120)), (0.125, 1, knock(r, 233, 1.3)))
def a_close(r):  return seq(0.30, (0, 1.2, paper(r, 0.085, 1100, 350, 0.3, 0.7, 120)), (0.07, 1, knock(r, 208, 1.35, 0.22, 1100)), (0.095, 0.2, iron(r, 1180)))
def a_page(r):   return seq(0.30, (0, 1.6, paper(r, 0.17, 900, 2600, 0.6)), (0.14, 0.55, knock(r, 262, 0.7, 0.12, 900)))
def a_on(r):     return seq(0.16, (0, 0.35, iron(r, 1500)), (0.036, 1, knock(r, 523, 0.7, 0.11, 2400)))
def a_off(r):    return seq(0.17, (0, 0.35, iron(r, 1250)), (0.036, 1, knock(r, 330, 0.8, 0.12, 1500)))
def a_locked(r): return seq(0.30, *[(s, g, knock(r, 233, 0.6, 0.12, 900) + iron(r, 760, 0.12, 0.012) * 0.45) for s, g in ((0, 1), (0.075, 0.8), (0.135, 0.5))])

def a_hover(r):  return seq(0.07, (0, 1, knock(r, 311, 0.38, 0.07, 700)))


# ---- B Parchment: the ledger, the pinned notices, the books ----
def b_nav(r):    return seq(0.26, (0, 1.7, paper(r, 0.12, 1000, 3000, 0.65)), (0.095, 0.55, pat(r, 170)))
def b_tab(r):    return seq(0.10, (0, 1, paper(r, 0.05, 3200, 1700, 0.18, 0.3)), (0.012, 0.18, pat(r, 260, 0.07, 0.012)))
def b_unfold(r): return seq(0.24, (0, 0.8, paper(r, 0.075, 900, 2000, 0.4, 0.8)), (0.07, 1.2, paper(r, 0.11, 1700, 3400, 0.35, 0.8)))
def b_fold(r):   return seq(0.24, (0, 1.2, paper(r, 0.09, 3000, 1300, 0.35, 0.8)), (0.075, 0.5, pat(r, 190)))
def b_open(r):
    x = paper(r, 0.26, 900, 3000, 0.55, 0.5)
    k = np.linspace(0, 1, len(x))
    x *= 0.65 + 0.35 * np.sin(2 * np.pi * (14 * k + 5 * k * k) * 0.26 * 2)  # the roll flapping loose
    return seq(0.34, (0, 1.6, x), (0.235, 0.35, pat(r, 210)))
def b_close(r):  return seq(0.28, (0, 1.0, paper(r, 0.09, 2400, 800, 0.4)), (0.07, 1, pat(r, 165, 0.18, 0.032)))
def b_page(r):   return seq(0.38, (0, 0.5, paper(r, 0.06, 2400, 1600, 0.3, 0.8)), (0.045, 1.5, paper(r, 0.24, 900, 3200, 0.6, 0.45)), (0.27, 0.4, pat(r, 180, 0.1)))
def b_on(r):     return seq(0.14, (0, 0.9, paper(r, 0.035, 2400, 3600, 0.5, 0.3)), (0.04, 0.8, pat(r, 330, 0.09, 0.016)))
def b_off(r):    return seq(0.14, (0, 0.7, paper(r, 0.035, 2600, 1500, 0.4, 0.3)), (0.04, 0.8, pat(r, 205, 0.09, 0.018)))
def b_locked(r): return seq(0.26, (0, 1, pat(r, 235, 0.12, 0.02)), (0.105, 0.75, pat(r, 205, 0.12, 0.02)))

def b_hover(r):  return seq(0.07, (0, 1, paper(r, 0.04, 1300, 2100, 0.45, 0.4)))


# ---- C Chime: gold and glass. Only D, G, A and C: they sit in all three music tracks (gameplay G, menu C, combat D) ----
def c_nav(r):    return seq(0.42, (0, 1, chime(r, G5)), (0.045, 0.45, chime(r, D6, 0.36, 0.09)))
def c_tab(r):    return seq(0.20, (0, 1, chime(r, A5, 0.2, 0.045)))
def c_unfold(r): return seq(0.34, (0, 0.7, chime(r, D5, 0.3, 0.06)), (0.06, 1, chime(r, G5, 0.27, 0.07)))
def c_fold(r):   return seq(0.34, (0, 0.8, chime(r, G5, 0.3, 0.05)), (0.06, 1, chime(r, D5, 0.27, 0.07)))
def c_open(r):   return seq(0.55, (0, 0.7, chime(r, D5, 0.5, 0.12)), (0.045, 0.8, chime(r, G5, 0.48, 0.12)), (0.09, 0.9, chime(r, D6, 0.45, 0.13)))
def c_close(r):  return seq(0.40, (0, 0.6, chime(r, D6, 0.36, 0.06)), (0.05, 1, chime(r, G4, 0.34, 0.09)))
def c_page(r):   return seq(0.40, (0, 0.9, paper(r, 0.15, 1000, 2800, 0.6)), (0.1, 0.8, chime(r, C6, 0.3, 0.08)))
def c_on(r):     return seq(0.30, (0, 0.6, chime(r, A5, 0.28, 0.03)), (0.05, 1, chime(r, D6, 0.24, 0.06)))
def c_off(r):    return seq(0.30, (0, 0.6, chime(r, D6, 0.28, 0.03)), (0.05, 1, chime(r, A5, 0.24, 0.05)))
def c_locked(r): return seq(0.30, (0, 1, chime(r, G4, 0.2, 0.024)), (0.095, 0.8, chime(r, G4, 0.2, 0.024)))

def c_hover(r):  return seq(0.10, (0, 1, chime(r, G5, 0.1, 0.016)))


# Sound -> how loud it should seem next to a button click (dB). Closing, folding and off sit under their opposites.
ROLES = [("nav", 1), ("tab", 0), ("unfold", 0), ("fold", -1), ("open", 2), ("close", 0), ("page", 1), ("on", 0), ("off", -1), ("locked", 0),
         ("hover", -8)]  # as far under the click as today's hover tick
SETS = "abc"
TODAY = [("click", 0.5), ("hover", 0.35), ("open", 0.5), ("close", 0.4)]  # the volumes UiRoot and Popup play them at


def loud(x):
    """Loudest 60 ms, A-weighted, in dB: close enough to how loud a short sound seems."""
    m = max(len(x), 4096)
    f = np.fft.rfftfreq(m, 1 / SR); f2 = f * f
    w = 12194 ** 2 * f2 * f2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2) + 1e-9) * 1.2589
    y = np.fft.irfft(np.fft.rfft(x, m) * w, m)
    n = int(SR * 0.06)
    return 10 * np.log10(np.convolve(y * y, np.ones(n) / n).max() + 1e-12)


def read(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32767.0


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


ART = """bank shop combat mining woodcutting fishing foraging smithing cooking construction wiki settings appearance coins
plank_wood title_wordmark book_left book_right tree_normal tree_oak tree_willow rock_copper rock_tin rock_iron spot_shrimp
spot_perch spot_trout flax_patch berry_bush cotton_bush log_normal log_oak log_willow ore_copper ore_tin ore_iron raw_shrimp
raw_perch raw_trout flax wild_berries cotton berry_tea fish_pie chevron_down chevron_right chevron_up chevron_left icon_close icon_time icon_xp
lock""".split()


def art():
    """The game's own sprites, by name, for the page."""
    base = os.path.join(ROOT, "Assets", "Resources", "Art")
    names = ART
    found = {}
    for folder in ("Skills", "Ui", "Items", "Nodes"):
        for n in names:
            p = os.path.join(base, folder, n + ".png")
            if n not in found and os.path.exists(p):
                found[n] = p
    for n in names:
        if n not in found: sys.exit("no art: " + n)
    for n in ("woodcutting", "mining", "fishing", "foraging"):
        found["scene_" + n] = os.path.join(base, "Backdrops", n + ".png")
    return found


def main():
    os.makedirs(os.path.join(D, "wav"), exist_ok=True)
    sfx = os.path.join(ROOT, "Assets", "Resources", "Audio", "Sfx")
    snd, levels = {}, {}
    ref = loud(read(os.path.join(sfx, "click.wav")) * 0.5)
    for name, vol in TODAY:
        x = read(os.path.join(sfx, name + ".wav"))
        snd["t_" + name], levels["t_" + name] = b64(os.path.join(sfx, name + ".wav")), vol
        print("%-10s %4d ms  %6.1f dB" % ("t_" + name, len(x) / SR * 1000, loud(x * vol) - ref))
    for i, s in enumerate(SETS):
        for j, (role, db) in enumerate(ROLES):
            key = s + "_" + role
            x = globals()[key](np.random.default_rng(900 + i * 20 + j))
            x = fade_out(normalize(x - x.mean(), 0.8))
            path = os.path.join(D, "wav", key + ".wav")
            write_wav(path, x)
            levels[key] = round(float(10 ** ((ref + db - loud(x)) / 20)), 3)
            snd[key] = b64(path)
            X = np.abs(np.fft.rfft(x, 8192)) ** 2; f = np.fft.rfftfreq(8192, 1 / SR)
            e = np.cumsum(x * x); dur = np.searchsorted(e, e[-1] * 0.99) / SR * 1000
            print("%-10s %4d ms (99%% by %3d)  vol %.2f  centre %4d Hz  above 4k %4.1f%%  end %.3f" % (
                key, len(x) / SR * 1000, dur, levels[key], (X * f).sum() / X.sum(), 100 * X[f > 4000].sum() / X.sum(), abs(x[-1])))
    with open(os.path.join(D, "assets.js"), "w") as fh:
        fh.write("// Written by sounds.py: the wavs, their volumes and the game's sprites.\nconst LEVELS=%s;\nconst SND=%s;\nconst ART=%s;\n" % (
            json.dumps(levels), json.dumps(snd, indent=0), json.dumps({n: b64(p) for n, p in art().items()}, indent=0)))


if __name__ == "__main__":
    main()
