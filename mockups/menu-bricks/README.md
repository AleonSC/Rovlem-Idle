# Title screen: a better wall and better light (mockup)

Asked 2026-12-23, with a screenshot of an adventurer with no activity: "can you mockup a better visual for the background brick
texture and the rays of light". Waiting for the owner's pick.

- `1-today-vs-new.png`, `2-hours.png`, `3-phone.png`. `index.html` is the moving version (open it in a browser): wall, hour, desktop or phone.

**Today.** One 32x16 tile over and over, tinted nearly black, with four flat see-through bars on top: the light never touches the bricks.

**A: Bricks.** Only what was asked. Every brick is drawn: worn corners, cracks, chips, moss, some set deeper than others. The rays light the
bricks themselves (their upper right edges shine), soften on the way down, and one passes in front of the adventurer.

**B: Keep hall.** Goes further: castle stone, two leaded windows the light really comes from, and a flagstone floor where the windows' shape lands.
It replaces the gold pill under the adventurer's feet.

Both follow the hour like the living places do (today's wall doesn't), each ray brightens and fades on its own clock, dust shows only inside the light,
and the slots of adventurers with no activity show a piece of the same wall.

To settle if built:
- No loop sheets needed: the dark wall, then per ray the same wall lit with the ray's shape as its alpha; `MenuFx` fades each one. The game blends in
  linear light (this page doesn't), so the alphas need tuning there.
- One wall pixel is 5 px at 1080p, half a living place's. The adventurer becomes exactly four of them (533 px, today 576).
- The wall is tinted by the theme (`--hero-wall-tint`) today; the new art has its own colours, so the theme's tint has to be dropped or made faint.
- The keep doors after Continue use the same old tile (`tile_keep_wall`): they should get the new wall too.

Names and levels are made up. Render: `python3 mockups/menu-bricks/make.py` from the repo's root (Pillow, numpy), then `node shot.js` here.
