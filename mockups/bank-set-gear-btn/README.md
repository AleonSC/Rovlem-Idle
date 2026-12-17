# Bank: open the set's gear from the Set picker

Approved 2026-12-17 (option A) and built in `BankPanel.Detail.cs`.

A button beside the bank detail's Set dropdown that opens the gear window on the chosen set
(`GearWindow.ShowSet(equipKey)`, which already exists). Loadout chips stay as they are.

- **A**: square gear icon button (`Ui.IconBtn`, ghost), hover hint names the set.
- **B**: icon + "Gear" (`Ui.IconTextBtn`, ghost).

`set-gear-btn.png` · Render: `node shot.js 2`.
