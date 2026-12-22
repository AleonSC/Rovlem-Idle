# Mining: the cavern (mockup)

**Built** on 2026-12-22 at 45% (option B): `Tools/ArtGen/art/living_cavern.py`, shown by `SkillPanel.Living`. The pictures here
are of the built scene; `today*.png` are from before it.

The living light backdrop behind the rock list, redrawn to the detail of Woodcutting's forest and Sailing's places. The old
one is one flat wall with three lanterns. Same sizes (432x150, upright 144x256), same 4 s loop, drawn with Woodcutting's kit
(`Tools/ArtGen/art/living_trees_kit.py`).

- The place: a shaft of light falls through the roof onto giant crystals in a lake that mirrors them; old galleries and
  rock columns fade into blue haze behind; warm lantern-lit rock, ore seams, rubies, a tunnel mouth and a hoist in front.
- Moving: ore carts cross the trestle, the hoist's wheel turns and its bucket rises, tiny miners swing picks, a canary hops
  in its cage, a mole looks out by the track, bats, drips and their rings, dust, lanterns flicker, crystals pulse.
- The shaft's light is pale enough to pass for sun or moon, so it suits any hour.

Pictures: `0-today-vs-new.png` (with Woodcutting's), `1-in-page.png` (45%), `2-dimming.png` (**A** 20% as today, **B** 45% as
Woodcutting and Foraging), `3-upright.png`, `cavern.gif`, `cavern-tall.gif`. `page.html`: the page, moving.

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in. The game's own ore cart
still rolls past on the front track, and isn't in these pictures.
Run: `python3 make.py` (15 s), `node shot.js`, `python3 make.py grid`.
