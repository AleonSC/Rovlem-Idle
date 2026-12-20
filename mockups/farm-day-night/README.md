# Farming: an animated farm backdrop with day and night

Mockup only (nothing in the game changes yet). Remake the images with `python3 mockups/farm-day-night/make.py`.

The scene behind Farming's node list becomes a living farm on the same day/night cycle as the other skills (`DayLight.cs`
colours, tint and stars).

1. `1-day-night.gif`: a whole day in about 16 seconds.
2. `2-morning.gif`, `3-day.gif`, `4-night.gif`: the motion at real speed at three hours (midday is longer, for the
   cow's whole visit).
3. `5-phases.png`: dawn, day, dusk and night, the current backdrop on top.
4. `6-with-cards.png`: at dusk under some node cards.

What moves:
- Sky: sun rises on the right and sets on the left, then the moon; clouds (each its own shape, lit tops and shaded
  bases, far ones slower) drift; stars twinkle, with a shooting star now
  and then.
- The windmill on the hill turns; the barn's weathervane swings in the gusts.
- The wheat sways in waves of wind rolling across the field. The scarecrow (plaid tailcoat, top hat with a sunflower,
  burlap face) flutters its straw; by day a crow now and then lands on its shoulder, sits a while, then flies off.
  A dirt path winds down from the windmill to the wheat.
- Smoke curls from the farmhouse chimney.
- By day: a flock of birds crosses, hens potter about by the barn and peck, and a cow ambles in along the fence, grazes a while,
  then ambles off.
- The back hills have many kinds of trees: oaks, pines, poplars, birches, bushes, autumn and fruit trees; more line
  the crest of the windmill hill.
- At dawn: mist drifts low over the fields.
- At night: barn, farmhouse and windmill windows light up, the gate lantern flickers, fireflies blink over the wheat,
  and a blinking owl sits on the scarecrow's arm.

In the game it would be layers (sky, hills, buildings, wheat, fence) moved in C# like `BackdropFx`, with the colours
from `DayLight`, rather than baked frames.
