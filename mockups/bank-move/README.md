# Bank: item move animation

Float approved 2026-12-22, without the gold squares that burst out as it landed; built in `BankPanel.Motion.cs`.
`index.html` is playable: drag items between slots, onto a tab or onto "+".

- Carry: the item lifts and leans, trails ◆ in its own colours, and the other items slide aside to open its slot.
- Landing: **Float** (chosen). Not picked: **Slam** (matches the ability slots), **Shatter** (bursts into its pixels and rebuilds).
- Tab: the item tumbles in and the tab bounces. Miss: it springs back.

Edit `template.html`, then `python3 build.py`.
