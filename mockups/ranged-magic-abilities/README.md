# Ranged and Magic abilities (mockup, approved and built)

The Melee system, as built, for the other two styles: proficiency (1-99 from landing hits) unlocks 7 abilities at
5/15/25/30/45/60/80 and rotation slots (2, then 20/50/90); switch them on and order them in the Abilities card beside
the skill tree. Icons are drafts drawn with artgen's helpers (`icons.py`); Melee's are the real ones.

- **Ranged** (precision and tempo): Power Shot (200%), Pinning Shot (stun), Volley (3 arrows at 70%), Aimed Shot
  (can't miss, 150%), Hunter's Mark (+20% damage taken for 10s), Kill Shot (300% under 25% HP), Barrage (next 4 shots
  50% faster). Each fires arrows (Volley uses 3).
- **Magic** (burns, wards, healing): Arcane Bolt (200%, 2 casts), Frost Bind (stun), Ignite (burn), Chain Lightning
  (3 bolts at 70%), Ward (absorbs the next 2 hits), Soul Siphon (150%, heals half), Meteor (400%, 4 casts). Each casts
  the picked spell and uses its glyphs.
- New effect kinds the fight code would need: Sure hit, Mark, Haste (Ranged); Shield, Drain (Magic). The rest reuse
  Melee's (Strike, Stun, Bleed, Flurry, Execute).

Screens:
- `ranged-1-page.png`: the Ranged page (tree beside Abilities; a "uses" column for arrows).
- `magic-2-page.png`: the Magic page (4 slots open at proficiency 52).
- `magic-3-fight.png`: a Magic fight: Attack style on the Magic tab (Spell in place of Stance), the rotation, a burn tag.
- `styles-4-overview.png`: all three styles side by side, by unlock level; red = a new effect kind.

Render: `python3 icons.py` (needs Pillow), then `node shot.js 2`.
