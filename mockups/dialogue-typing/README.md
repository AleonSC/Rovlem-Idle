# Dialogue typing mockup

Approved: style B (built: `Game/UI/Kit/Typewriter.cs`, see DECISIONS.md).

Dialogue lines write themselves out letter by letter (about 38 letters a second, short pauses after `, . ? !`), with a
soft "tok" every second letter (lower for the NPC, higher for you, a small random pitch step so it sounds like talking)
and a small wobble. The bubble is laid out at full size from the start, so it never grows while typing. A gold ◆ pulses
in the corner when a line is done; clicking while it types would finish the line at once.

Three wobble styles to pick from:
- `typing-hop.gif`: each letter hops in (pops up, settles with a little overshoot and tilt). The bubble stays still.
- `typing-shake.gif`: letters just appear; the bubble jiggles a touch on each blip and settles when the line ends.
- `typing-both.gif`: both.

GIFs have no sound: the `*-sound.mp4` files are the same clips with the blips. `talk_blip.wav` is one blip.
Render: `node shot.js FRAMES_DIR && python3 blips.py && ./make.sh FRAMES_DIR`.
