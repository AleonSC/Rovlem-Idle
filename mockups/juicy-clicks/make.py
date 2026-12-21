"""Mockup: juicier clicks (1 every tap reacts, 2 tap sound rising in pitch, 3 chip burst, 6 bar kick, 7 finishing hit).
Run: python3 mockups/juicy-clicks/make.py  (needs Pillow, numpy, ffmpeg). Writes juicy-clicks.gif (today vs juicier),
juicy-clicks.mp4 (juicier, with sound) and stages.png."""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.dirname(os.path.abspath(__file__))
ANIM = os.path.join(ROOT, 'Assets/Resources/Art/Anim')
W, H, Z = 128, 48, 4            # scene px, shown x4
FPS = 20; DT = 1.0 / FPS
ACTION = 6.0                    # seconds per chop in the mockup
PUSH = min(ACTION * 0.15, 1.0)  # the new rule: 15%, at most 1s
TREE_X, PLAYER_X = 70, 22
random.seed(7)

def strip(name, n=None):
    im = Image.open(os.path.join(ANIM, name + '.png')).convert('RGBA')
    k = n or im.width // im.height
    return [im.crop((i * im.height, 0, (i + 1) * im.height, im.height)) for i in range(k)]
BG = Image.open(os.path.join(ANIM, 'bg_tree_normal.png')).convert('RGBA')
TREE_IDLE, TREE_HIT, CHOP = strip('tree_normal_idle'), strip('tree_normal_hit'), strip('player_chop')
LOG = Image.open(os.path.join(ROOT, 'Assets/Resources/Art/Items/log_normal.png')).convert('RGBA').resize((16, 16), Image.NEAREST)
HIT_FPS = 12.0
try: FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
except Exception: FONT = SMALL = ImageFont.load_default()

# Taps (seconds): two lone taps, a fast burst that finishes the chop, a pause, then another burst to the end.
TAPS = [1.0, 1.7] + [2.5 + 0.13 * i for i in range(7)] + [5.2, 5.9] + [6.6 + 0.12 * i for i in range(6)]
TOTAL = 8.6
NF = int(TOTAL * FPS)

# ---- the game: progress, completions (same for both rows) ----
events = []  # (t, kind, combo) kind: tap | done | tapdone
prog, t, ti, combo, last = 0.0, 0.0, 0, 0, -9
states = []
for f in range(NF):
    t = f * DT
    while ti < len(TAPS) and TAPS[ti] <= t + 1e-9:
        tt = TAPS[ti]; combo = combo + 1 if tt - last < 0.6 else 0; last = tt
        before = prog; prog += PUSH
        fin = prog >= ACTION
        if fin: prog -= ACTION
        events.append(dict(t=tt, kind='tap', combo=combo, fin=fin, before=before, after=prog if not fin else ACTION))
        ti += 1
    states.append(prog)
    prog += DT
    if prog >= ACTION:
        prog -= ACTION; events.append(dict(t=t + DT, kind='done', combo=0, fin=False))

def taps_before(t): return [e for e in events if e['kind'] == 'tap' and e['t'] <= t + 1e-9]
def dones_before(t): return [e for e in events if (e['kind'] == 'done' or e.get('fin')) and e['t'] <= t + 1e-9]

# ---- particles: wood chips per tap, a big burst + leaves per finishing tap ----
CHIPS = [(120, 78, 40), (168, 118, 62), (214, 170, 104), (236, 206, 150)]
LEAF = [(86, 140, 54), (120, 176, 70)]
def tap_point(i): return TREE_X + 24 + random.uniform(-6, 6), 26 + random.uniform(-6, 6)
parts = []
for i, e in enumerate(events):
    if e['kind'] != 'tap': continue
    e['x'], e['y'] = tap_point(i)
    n = 18 if e['fin'] else 6
    for k in range(n):
        a = random.uniform(-math.pi, 0) if not e['fin'] else random.uniform(-math.pi * 1.1, 0.1)
        sp = random.uniform(35, 75) * (1.6 if e['fin'] else 1)
        parts.append(dict(t0=e['t'], x=e['x'], y=e['y'], vx=math.cos(a) * sp, vy=math.sin(a) * sp - 15,
                          c=random.choice(CHIPS), s=random.choice((1, 2, 2)), life=random.uniform(.35, .55) * (1.4 if e['fin'] else 1)))
    if e['fin']:
        for k in range(5):
            parts.append(dict(t0=e['t'], x=e['x'] + random.uniform(-8, 8), y=e['y'] - 12, vx=random.uniform(-20, 20), vy=random.uniform(-25, -5),
                              c=random.choice(LEAF), s=2, life=1.0, leaf=True))

def tint_white(im, a):
    w = Image.new('RGBA', im.size, (255, 255, 255, 0)); m = im.split()[3].point(lambda v: int(v * a))
    w.putalpha(m); out = im.copy(); out.alpha_composite(w); return out

FREEZE = 3  # frames of hit-stop on a finishing tap

def scene(t, juicy):
    """One row at time t: scene (x4) + action bar. Returns an RGBA image 512 x 236."""
    im = BG.copy()
    taps = taps_before(t)
    # Hit-stop: show the finishing moment for FREEZE frames.
    vt = t
    if juicy:
        for e in taps:
            if e['fin'] and 0 <= t - e['t'] < FREEZE * DT: vt = e['t']
    since_tap = vt - taps[-1]['t'] if taps else 99
    # Tree: today the hit only plays if the tree is idle when you click; juicy restarts it on every tap.
    hit_len = len(TREE_HIT) / HIT_FPS
    if juicy:
        hit_age = since_tap
    else:
        start = None
        for e in taps:
            if start is None or e['t'] - start >= hit_len: start = e['t']
        hit_age = vt - start if start is not None else 99
    # completions also swing (the natural chop)
    for d in dones_before(vt):
        if not d.get('fin') and 0 <= vt - d['t'] < hit_len and (hit_age >= hit_len): hit_age = vt - d['t']
    tree = TREE_HIT[min(len(TREE_HIT) - 1, int(hit_age * HIT_FPS))] if hit_age < hit_len else TREE_IDLE[int(vt * 6) % len(TREE_IDLE)]
    ox, sw, sh = 0, 1.0, 1.0
    if juicy and since_tap < 0.2:
        k = int(since_tap / DT)
        sw, sh = [(1.12, 0.9), (0.95, 1.05), (1.02, 0.99), (1, 1)][min(k, 3)]
        ox = [1, -1, 0, 0][min(k, 3)]
    fin_age = min([vt - e['t'] for e in taps if e['fin']] or [99])
    if juicy and fin_age < 0.1: tree = tint_white(tree, 0.3)
    tw, th = int(round(48 * sw)), int(round(48 * sh))
    tr = tree.resize((tw, th), Image.NEAREST)
    im.alpha_composite(tr, (TREE_X + ox + (48 - tw) // 2, 48 - th))
    im.alpha_composite(CHOP[int(vt * 10) % len(CHOP)], (PLAYER_X, 0))
    if juicy:
        for p in parts:
            a = vt - p['t0']
            if a < 0 or a > p['life']: continue
            g = 60 if p.get('leaf') else 260
            x = p['x'] + p['vx'] * a + (math.sin(a * 9) * 3 if p.get('leaf') else 0); y = p['y'] + p['vy'] * a + 0.5 * g * a * a
            if y > 46: y = 46
            al = 255 if a < p['life'] * .6 else int(255 * (1 - (a - p['life'] * .6) / (p['life'] * .4)))
            ImageDraw.Draw(im).rectangle((int(x), int(y), int(x) + p['s'] - 1, int(y) + p['s'] - 1), fill=p['c'] + (al,))
    big = im.resize((W * Z, H * Z), Image.NEAREST)
    d = ImageDraw.Draw(big, 'RGBA')
    # Finishing hit: a shock ring.
    if juicy and fin_age < 0.3:
        e = [e for e in taps if e['fin']][-1]; r = 10 + fin_age * 260
        d.ellipse((e['x'] * Z - r, e['y'] * Z - r, e['x'] * Z + r, e['y'] * Z + r), outline=(255, 240, 200, int(230 * (1 - fin_age / .3))), width=3)
    # Loot: a log rising on every completion (both rows); the finishing one bigger.
    for dn in dones_before(vt):
        a = vt - dn['t']
        if a < 1.0:
            s = 2 if (juicy and dn.get('fin')) else 1.5
            lg = LOG.resize((int(16 * s * 2), int(16 * s * 2)), Image.NEAREST)
            lg.putalpha(lg.split()[3].point(lambda v: int(v * min(1, 2 * (1 - a)))))
            big.alpha_composite(lg, (int((TREE_X + 24) * Z - lg.width / 2), int(60 - a * 60)))
    # The finger (mockup only).
    if taps and t - taps[-1]['t'] < 0.15:
        e = taps[-1]; r = 10 + (t - e['t']) * 80
        d.ellipse((e['x'] * Z - r, e['y'] * Z - r, e['x'] * Z + r, e['y'] * Z + r), outline=(255, 255, 255, 200), width=2)
    # Action bar.
    row = Image.new('RGBA', (W * Z, H * Z + 44), (20, 18, 16, 255))
    row.alpha_composite(big, (0, 0))
    d = ImageDraw.Draw(row, 'RGBA')
    f = int(round(t / DT)); f = min(f, NF - 1)
    frac = states[f] / ACTION
    bx0, by0, bx1, by1 = 16, H * Z + 12, W * Z - 16, H * Z + 32
    pulse = 0
    if taps and t - taps[-1]['t'] < 0.1: pulse = 2 if juicy else 1
    d.rectangle((bx0 - 2, by0 - 2 - pulse, bx1 + 2, by1 + 2 + pulse), fill=(60, 46, 24), outline=(201, 162, 74))
    fx = bx0 + (bx1 - bx0) * frac
    d.rectangle((bx0, by0 - pulse, fx, by1 + pulse), fill=(214, 170, 60))
    if juicy:
        # Bar kick: the stretch a tap added flashes white and fades; the leading edge glows.
        for e in taps:
            a = t - e['t']
            if 0 <= a < 0.3 and not e['fin']:
                x0 = bx0 + (bx1 - bx0) * e['before'] / ACTION; x1 = bx0 + (bx1 - bx0) * e['after'] / ACTION
                d.rectangle((x0, by0 - pulse, x1, by1 + pulse), fill=(255, 255, 240, int(255 * (1 - a / .3))))
        if taps and t - taps[-1]['t'] < 0.15:
            d.rectangle((fx - 2, by0 - 4, fx + 2, by1 + 4), fill=(255, 250, 220, 220))
        if fin_age < 0.25:
            d.rectangle((bx0, by0, bx1, by1), fill=(255, 245, 200, int(200 * (1 - fin_age / .25))))
    # Shake the whole row on a finishing tap.
    if juicy and t - (([e['t'] for e in taps if e['fin']] or [-9])[-1]) < 0.35:
        a = t - [e['t'] for e in taps if e['fin']][-1]; amp = 6 * (1 - a / .35)
        sx, sy = int(amp * math.sin(a * 90)), int(amp * math.cos(a * 70))
        sh_ = Image.new('RGBA', row.size, (20, 18, 16, 255)); sh_.alpha_composite(row, (sx, sy)); row = sh_
    return row

def labelled(t, rows):
    out = Image.new('RGBA', (W * Z, 0))
    parts_ = []
    for name, juicy in rows:
        r = scene(t, juicy)
        head = Image.new('RGBA', (W * Z, 26), (36, 28, 18, 255))
        ImageDraw.Draw(head).text((10, 5), name, font=FONT, fill=(232, 200, 120))
        parts_ += [head, r]
    out = Image.new('RGBA', (W * Z, sum(p.height for p in parts_)), (0, 0, 0, 255)); y = 0
    for p in parts_: out.alpha_composite(p, (0, y)); y += p.height
    return out

ROWS = [('TODAY', False), ('JUICIER', True)]
frames = [labelled(f * DT, ROWS).convert('RGB') for f in range(NF)]
pal = [fr.quantize(colors=255, method=Image.MEDIANCUT) for fr in frames]
pal[0].save(os.path.join(OUT, 'juicy-clicks.gif'), save_all=True, append_images=pal[1:], duration=int(DT * 1000), loop=0)

# stages.png: one plain tap and one finishing tap, frame by frame (juicier row).
tap = [e for e in events if e['kind'] == 'tap' and not e['fin']][0]; fin = [e for e in events if e['kind'] == 'tap' and e['fin']][0]
cells = [scene(tap['t'] + k * DT, True) for k in (0, 1, 2, 5)] + [scene(fin['t'] + k * DT, True) for k in (0, 2, 4, 8)]
cw, ch = cells[0].width // 2, cells[0].height // 2
st = Image.new('RGB', (cw * 4, ch * 2 + 40), (20, 18, 16)); d = ImageDraw.Draw(st)
for i, c in enumerate(cells):
    st.paste(c.convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % 4) * cw, (i // 4) * (ch + 20) + 20))
d.text((6, 3), 'a tap: 0 / 50 / 100 / 250 ms', font=SMALL, fill=(232, 200, 120)); d.text((6, ch + 23), 'finishing tap: 0 / 100 / 200 / 400 ms', font=SMALL, fill=(232, 200, 120))
st.save(os.path.join(OUT, 'stages.png'))

# ---- sound (2): each tap a short chop; quick taps climb in pitch, a pause resets it. Finishing tap: lower and louder. ----
SR = 44100
def load(name):
    path = os.path.join(ROOT, 'Assets/Resources/Audio/Sfx', name)
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
CHOPS, HITS = load('chop.mp3'), load('hit.wav')
def at_pitch(s, p): idx = np.arange(0, len(s) - 1, p); return np.interp(idx, np.arange(len(s)), s)
mix = np.zeros(int(SR * (TOTAL + 1)), np.float32)
def put(s, t, v):
    i = int(t * SR); n = min(len(s), len(mix) - i); mix[i:i + n] += s[:n] * v
for e in events:
    if e['kind'] == 'done': put(CHOPS, e['t'], 0.8)
    elif e['fin']: put(at_pitch(CHOPS, 0.85), e['t'], 1.0); put(at_pitch(HITS, 0.7), e['t'], 0.7)
    else: put(at_pitch(HITS[:int(SR * .12)], 1 + 0.07 * min(e['combo'], 8)), e['t'], 0.55)
mix = np.clip(mix / max(1, np.abs(mix).max() / 0.9), -1, 1)
wav = os.path.join(OUT, '_sound.wav')
with wave.open(wav, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
tmp = os.path.join(OUT, '_frames'); os.makedirs(tmp, exist_ok=True)
for f in range(NF): labelled(f * DT, ROWS[1:]).convert('RGB').save(os.path.join(tmp, '%04d.png' % f))
subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'), '-i', wav, '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', os.path.join(OUT, 'juicy-clicks.mp4')], check=True)
for n in os.listdir(tmp): os.remove(os.path.join(tmp, n))
os.rmdir(tmp); os.remove(wav)
print('ok', NF, 'frames')
