# Juicier clicks (mockup)

Owner asked 2026-12-21 for ideas 1, 2, 3, 6 and 7 from "how can we make clicking feel juicier". Woodcutting, a 6 s chop
(a tap skips 0.9 s under the 15%-at-most-1s rule). Visual and sound only: no rule changes.

1. **Every tap reacts**: the tree's hit animation restarts on every tap (today it only plays if the tree is idle, so
   fast taps show nothing), with a 3-frame squash (wide/short, tall/thin, settle) and a 1 px shake.
2. **Tap sound**: a short thunk per tap; taps less than 0.6 s apart climb in pitch (+7% each, up to 8 steps), a pause
   resets it. Only in `juicy-clicks.mp4`.
3. **Chip burst**: 6 wood chips fly out of the tap point and fall (per skill: chips, rock dust, drops, sparks...).
6. **Bar kick**: the stretch of bar a tap added flashes white and fades over 0.3 s, the leading edge glows, the bar
   bumps 2 px taller.
7. **Finishing hit** (a tap that completes the action): 3 frames of hit-stop, a decaying screen shake (0.35 s), the
   tree flashes white, a shock ring, a bigger burst with leaves, a white flash on the bar, a bigger loot pop and a
   lower, heavier sound.

Files: `juicy-clicks.gif` (today vs juicier, same taps), `juicy-clicks.mp4` (juicier with sound),
`stages.png` (a tap and a finishing tap frame by frame). The white ring is the mockup's finger only.
Run: `python3 mockups/juicy-clicks/make.py` (Pillow, numpy, ffmpeg).
