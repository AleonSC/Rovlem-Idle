# Hands and floating hands (mockup)

Asked 2026-12-22: "what if the characters didnt have arms and just had floating hands?", then "make the hands look more
like hands" with "short wrists so gloves and stuff work still". Not in the game.

Rows in `portraits.png` and `poses.png`:
- **arms now**: the game today.
- **arms, new hands**: the same arms with drawn hands: a fist with fingers round a tool, an open hand when empty.
- **floating, wrists**: no arms; a short wrist carries the outfit's sleeve and cuff (gold cuffs, bracers, gauntlets, glow).

Render: `python3 mockups/floating-hands/proposed.py` (swaps `Tools/ArtGen/art/arms.py` functions at run time).

## Hands only

"mockup some floating hands only": no arms or wrists. `hands-only-portraits.png`, `hands-only-poses.png`,
`hands-only-walk.gif`, a row per hand style: **small** and **big** (thumb and fingers) and **round** (plain mitts).
Outfits show as gloves: leather for the ranger, grey for the bandit, plate for the knight, gold or cord rims, glowing rims
on circuit armour. Standing and walking in side view show both hands. Not done: pulling in the long reaches (brew, fletch).
Render: `python3 mockups/floating-hands/hands_only.py`.

## New weapons

"make the weapons look better and then mockup the three": the six look weapons and the shield redrawn pixel by pixel
(`weapons.py` ART). `weapons-now-new.png` compares them; `weapons-portraits.png` and `weapons-poses.png` show them held
by the small, big and round hands. Only the look weapons (portrait and Appearance preview): the gear shown in fights, the
work tools and the picker icons (`Ui/look_weapon_*`) are not redrawn here. Render: `python3 mockups/floating-hands/weapons.py`.

## New outfits

"redo the outfits too please": all eleven outfits redrawn pixel by pixel, portrait and side (`outfits.py` FRONT, SIDE).
`outfits-now-new.png` compares them; `outfits-hands.png` shows them armed in the small, big and round hands, plus work poses.
Digits are shades of the tunic, helm, trouser and skin defaults so the customizer can still recolour them (to be tested in
the build). Not done: tuning per pose, and the foreman and townsfolk. Render: `python3 mockups/floating-hands/outfits.py`.
