# More hidden places (ideas)

Asked 2026-12-23, after the six charted-land nodes became hidden surprises: "lets mock up some ideas for other new nodes".
The owner picked 1, 3, 4, 5 and 10 ("build 1, 3, 4, 5, 10"): in the game, see DECISIONS.md. The other five aren't built.

- `ideas-1-cards.png`: ten ideas, one twist each, across nine skills. Gold glow: Claude's five picks (2, 4, 5, 6, 10). QUICK uses
  items and rules the game already has; BIGGER needs a new rule or item (1 a food, 7 an extra plot, 8 a passive voyage).
- `ideas-2-map.png`: where each would be, with the six already in the game. A spoiler: players never see it.
- All follow the hidden-node rule (README "Hidden nodes"): one tile each, 25% more surveys, named nowhere until found.

To settle when building (done for the five that are in):
- Times, XP and loot are first guesses. Another skill's materials (3 and 10: cloth and gems; 6: animals; 8: cargo) go through the
  side-rate tests (CONTENT_RULES); if one fails, ask the owner before cutting it.
- `GameContent.Validate` allows hidden nodes on land only, and no plots or animals: 7 and 8 need that widened.
- 1: a node's speed that builds up while you stay, live and offline alike.

Render: `python3 gen.py` (placeholder sprites, needs Pillow; the real ones go through `Tools/ArtGen`), then `node shot.js 2`.
