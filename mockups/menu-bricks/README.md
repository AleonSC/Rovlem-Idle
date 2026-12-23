# Title screen: a better wall and better light (mockup)

Asked 2026-12-23, with a screenshot of an adventurer with no activity: "can you mockup a better visual for the background brick
texture and the rays of light". The owner picked **B: Keep hall**
("build the keep hall"); built the same day: `Tools/ArtGen/art/menu_hall.py`, `Scenes/KeepHall.cs`.

- `1-today-vs-new.png`, `2-hours.png`, `3-phone.png`. `index.html` is the moving version (open it in a browser): wall, hour, desktop or phone.

**Today.** One 32x16 tile over and over, tinted nearly black, with four flat see-through bars on top: the light never touches the bricks.

**A: Bricks.** Only what was asked. Every brick is drawn: worn corners, cracks, chips, moss, some set deeper than others. The rays light the
bricks themselves (their upper right edges shine), soften on the way down, and one passes in front of the adventurer.

**B: Keep hall.** Goes further: castle stone, two leaded windows the light really comes from, and a flagstone floor where the windows' shape lands.
It replaces the gold pill under the adventurer's feet.

Both follow the hour like the living places do (today's wall doesn't), each ray brightens and fades on its own clock, dust shows only inside the light,
and the slots of adventurers with no activity show a piece of the same wall.

Built differently from this page:
- The light's alphas are picked for the game's linear blending, so it's a little crisper here and there than on this page.
- The wall is drawn wide enough for a 32:9 screen, so its stones are laid out differently.
- The adventurer stands a few pixels lower, soles on the flagstones. Dust drifts along the light instead of up through it.
- The hall ignores the background colour theme; the keep doors got the same stone and still follow it.

Names and levels are made up. Render: `python3 mockups/menu-bricks/make.py` from the repo's root (Pillow, numpy), then `node shot.js` here.
