# Tap the water: bubbles (mockup, approved and built)

Approved 2026-12-21 (see DECISIONS.md); built in `Scenes/TapBubbles.cs` (art: `Art/Bubbles`, Tools/ArtGen underwater.py).

Owner asked 2026-12-21: tapping the Fishing backdrop behind the node cards makes bubbles that float up.

- A tap on open water (not on a card) lets out 4-6 pixel bubbles (radius 2-4 scene px: rim, faint fill, a highlight),
  the big one at once and the rest a few frames later. They grow out of the tap, rise with a sideways wobble, speed up a
  little, and pop at the surface (under `UnderwaterFish.TopY`) in two frames of specks. No sound, no game effect.
- Taps can stack (the double tap at the right). The white ring is the mockup's finger only, not drawn in the game.

Files: `tap-bubbles.gif` (coast, living loop, four taps), `stages.png` (one tap's bubbles at 0.4 / 0.9 / 1.6 / 2.4 s).
Run: `python3 mockups/tap-bubbles/make.py`.
