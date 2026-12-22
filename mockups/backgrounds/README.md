# Backgrounds redo (approved and built: `Tools/ArtGen/art/background_scenes.py`, `BackgroundScene.cs`)

The 12 backgrounds in the shop, redrawn as full lit scenes instead of small repeating tiles. Same names and ids.

- `1-all-twelve.png`: each new one, with today's tile as the thin strip beside it.
- `2-in-game.png`: six of them behind the Mining page.
- `3-motion.gif`: the eight that move.

`before/` holds copies of today's tiles, `src/` the new scenes (640x420).
Render: `python3 make.py gif && node shots.js` (page shots go to `pages/`, not committed).
