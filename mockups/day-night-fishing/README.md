# Day/night on the fishing scene + the underwater backdrop (approved and built: `DayNight.cs`, `DayLight.cs`, `SkillPanel.LightWater`)

Real art (`bg_fishing`, `player_fish`, `spot_perch_idle`, `Underwater/lake`, `raw_perch`).
- Strip: the 4 sky bands get the woodcutting palettes; the moon drawn into the backdrop and its path are taken out, and
  the moving sun or moon leaves a shimmering path on the water under it. Shore, water and pier are graded per time of
  day; the water mirrors some of the low sky (pink at dawn, purple at dusk). Stars and a few fireflies at night.
- Underwater backdrop (behind the node list): tinted with the time of day (cool green day, warm dawn/dusk, dark blue
  night), with light from the surface fading down from the top. The swimming fish take the same tint.
- The game shows that backdrop at 20%, so the change there is gentle except at night: `underwater-full.png` shows it
  at full strength.

- `fishing-phases.png`: dawn, day, dusk, night (strip + node area as in game).
- `underwater-full.png`: the backdrop's lighting at 100%.
- `fishing-cycle.gif`: a full day (backdrop at 60% so the change reads).
- `index.html`: live, with a time slider, speed and a 100% toggle.

Render: `node shot.js`.
