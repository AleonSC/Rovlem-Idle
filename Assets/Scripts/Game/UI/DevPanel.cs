using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// F1 dev tool: spawn any item into your bank. Pick an amount, then click items (shift-free: the
    /// amount stays selected). "Remove" mode takes items away instead. Spawns don't count towards the
    /// completion log or statistics (see Game.DevGive). Also shows the sidebar carousel's live numbers.
    /// </summary>
    public sealed class DevPanel : Panel
    {
        static readonly long[] Amounts = { 1, 10, 100, 1000, 10000, 100000, 1000000 };

        Game game;
        readonly Toasts toasts;
        readonly Func<string> debugLine;
        readonly TextField search;
        readonly VisualElement amountRow;
        readonly VisualElement grid;
        readonly Label debugText;
        readonly Button removeToggle;
        long amount = 100;
        bool removing;
        string lastSearch = "", lastTyped;
        int bankVersion, builtVersion = -1;

        public bool Visible { get; private set; }

        public DevPanel(Toasts toasts, Func<string> debugLine) : base("dev-layer")
        {
            this.toasts = toasts;
            this.debugLine = debugLine;
            var win = Ui.Div("card", "dev-window");

            var head = Ui.Div("row", "dev-head");
            head.Add(Ui.Text("DEV TOOLS", "dev-title"));
            head.Add(Ui.Text("F1 to close", "dim", "small"));
            head.Add(Ui.Btn("✕", () => SetVisible(false), "btn-ghost", "btn-small", "dev-close"));
            win.Add(head);

            win.Add(Ui.Text("Spawn items", "modal-section"));
            var tools = Ui.Div("row", "dev-tools");
            search = new TextField { value = "" };
            search.AddToClassList("search-field");
            tools.Add(search);
            amountRow = Ui.Div("row", "dev-amounts");
            foreach (var a in Amounts)
            {
                long n = a;
                var b = Ui.Btn("+" + Format.Compact(n), () => { amount = n; MarkAmounts(); }, "btn-secondary", "btn-small", "dev-amount");
                b.userData = n;
                amountRow.Add(b);
            }
            tools.Add(amountRow);
            removeToggle = Ui.Btn("Remove mode", () => { removing = !removing; MarkAmounts(); }, "btn-ghost", "btn-small");
            tools.Add(removeToggle);
            win.Add(tools);

            var scroll = new Carousel("dev-scroll");
            grid = Ui.Div("item-grid", "dev-grid");
            scroll.Add(grid);
            win.Add(scroll);

            var quick = Ui.Div("row", "dev-quick");
            quick.Add(Ui.Btn("+1M coins", () => Give(ItemIds.Coins, 1000000), "btn-primary", "btn-small"));
            quick.Add(Ui.Btn("+100 of everything", GiveEverything, "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Open all areas", () => game.DevOpenAllAreas(), "btn-secondary", "btn-small"));
            win.Add(quick);

            win.Add(Ui.Text("Sidebar carousel", "modal-section"));
            debugText = Ui.Text("", "dim", "small", "dev-debug");
            win.Add(debugText);

            Root.Add(win);
            MarkAmounts();
            Ui.Show(Root, false);
        }

        public void Bind(Game g)
        {
            if (game != null) game.State.Bank.Changed -= OnBank;
            game = g;
            builtVersion = -1;
            if (game != null) game.State.Bank.Changed += OnBank;
            if (game == null) SetVisible(false);
        }

        void OnBank(string id, long delta) { bankVersion++; }

        public void Toggle() { SetVisible(!Visible); }

        public void SetVisible(bool on)
        {
            Visible = on && game != null;
            Ui.Show(Root, Visible);
            builtVersion = -1;
        }

        void MarkAmounts()
        {
            foreach (var c in amountRow.Children())
            {
                var b = c as Button;
                if (b == null) continue;
                long n = (long)b.userData;
                b.EnableInClassList("selected", n == amount);
                Ui.SetText(b, (removing ? "−" : "+") + Format.Compact(n));
            }
            removeToggle.EnableInClassList("selected", removing);
            builtVersion = -1;
        }

        public override void Refresh()
        {
            if (!Visible || game == null) return;
            string typed = search.value ?? "";
            if (typed != lastTyped) { lastTyped = typed; lastSearch = typed.Trim().ToLowerInvariant(); builtVersion = -1; }
            if (builtVersion != bankVersion) Build(lastSearch);
            if (Time.frameCount % 10 == 0) Ui.SetText(debugText, debugLine());
        }

        void Build(string q)
        {
            builtVersion = bankVersion;
            grid.Clear();
            foreach (var it in game.Content.ItemList)
            {
                if (q.Length > 0 && !it.Name.ToLowerInvariant().Contains(q) && !it.Id.Contains(q)) continue;
                var item = it;
                var tile = Ui.Div("item-tile", "dev-tile");
                HoverCard.Hint(tile, it.Name + (removing ? ": click to remove " : ": click to add ") + Format.Whole(amount));
                tile.Add(ItemIcon.Make(it, it.Id, "icon-large"));
                tile.Add(Ui.Text(Format.Compact(game.State.Bank.Count(it.Id)), "item-count"));
                tile.Add(Ui.Text(it.Name, "dev-tile-name"));
                tile.RegisterCallback<ClickEvent>(e => Give(item.Id, removing ? -amount : amount));
                grid.Add(tile);
            }
        }

        void Give(string itemId, long n)
        {
            long done = game.DevGive(itemId, n);
            if (done == 0) return;
            toasts.Show((done > 0 ? "+" : "−") + Format.Compact(Math.Abs(done)) + " " + game.Content.ItemName(itemId), "toast-dev", null, Art.Item(itemId), 1.5f);
        }

        void GiveEverything()
        {
            foreach (var it in game.Content.ItemList) if (it.Id != ItemIds.Coins) game.DevGive(it.Id, 100);
            toasts.Show("+100 of every item", "toast-dev", null, null, 1.5f);
        }
    }
}
