# Hands and floating hands (mockup)

Asked 2026-12-22: "what if the characters didnt have arms and just had floating hands?", then "make the hands look more
like hands" with "short wrists so gloves and stuff work still". Not in the game.

Rows in `portraits.png` and `poses.png`:
- **arms now**: the game today.
- **arms, new hands**: the same arms with drawn hands: a fist with fingers round a tool, an open hand when empty.
- **floating, wrists**: no arms; a short wrist carries the outfit's sleeve and cuff (gold cuffs, bracers, gauntlets, glow).

Render: `python3 mockups/floating-hands/proposed.py` (swaps `Tools/ArtGen/art/arms.py` functions at run time).
