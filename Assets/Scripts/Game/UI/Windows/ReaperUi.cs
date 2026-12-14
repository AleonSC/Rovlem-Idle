using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Reaper (Core: <c>Reaper.cs</c>, <c>Game.Reaper.cs</c>): his popup, where you give him one piece of the gear you
    /// died in (<see cref="Open"/>), the Combat panel card (<see cref="ReaperCard"/>: he waits, his Keep with buy-back
    /// tolls, the Mark's time left) and the lines the welcome-back report and toasts use.
    /// </summary>
    public static class ReaperUi
    {
        public const string AwaitsLine = "The Reaper awaits…";
        public const string EmptyPocketsLine = "The Reaper rifles through your empty pockets… and sighs.";

        public static string MarkText()
        {
            return "Reaper's Mark: −" + Format.Percent(GameRules.ReaperMarkXpCut) + " combat xp for your next "
                + Format.Duration(GameRules.ReaperMarkSeconds) + " of fighting";
        }

        /// <summary>"He has waited 3h 46m." once he has waited a while, else null.</summary>
        public static string WaitedText(GameState s)
        {
            if (!Reaper.Awaits(s) || s.Reaper.ArrivedUtc == default(DateTime)) return null;
            double waited = (DateTime.UtcNow - s.Reaper.ArrivedUtc).TotalSeconds;
            if (waited < 600) return null;
            return "He has waited " + Format.Duration(waited) + (waited >= 3 * 3600 ? ". He is not amused." : ".");
        }

        /// <summary>His popup: give him one of the pieces you wore (or, if none is left, take his Mark).</summary>
        public static void Open(VisualElement from, Game game, Toasts toasts)
        {
            var body = Ui.Div("reaper-body");
            VisualElement layer = null;
            var head = Ui.Div("reaper-head");
            head.Add(Art.Sprite(Art.Character("reaper"), Art.Px3, "The Reaper", "reaper-art"));
            var words = Ui.Div("reaper-words");
            words.Add(Ui.Text("\"Your time is not yet up. But nothing is free.\"", "reaper-quote"));
            var waited = WaitedText(game.State);
            if (waited != null) words.Add(Ui.Text(waited, "dim", "small"));
            head.Add(words);
            body.Add(head);

            var choices = game.ReaperChoices();
            if (choices.Count == 0)
            {
                body.Add(Ui.Text("Nothing you wore is left to give. He settles for his Mark instead.", "dim"));
                body.Add(Ui.Text(MarkText(), "danger-text", "small"));
                body.Add(Ui.Btn("Accept the Mark", () =>
                {
                    var why = game.AcceptReaperMark();
                    if (why != null) toasts.Show(why, "toast-danger");
                    if (layer != null) layer.RemoveFromHierarchy();
                }, "btn-primary"));
            }
            else
            {
                body.Add(Ui.Text("Give him one piece of what you wore when you fell. He keeps it until you pay his toll.", "dim", "small"));
                var list = Ui.Div("reaper-choices");
                foreach (var id in choices)
                {
                    var itemId = id;
                    var it = game.Content.Item(id);
                    var row = Ui.Div("reaper-choice");
                    row.Add(ItemIcon.Make(it, id, "icon-small"));
                    var col = Ui.Div("reaper-choice-col");
                    col.Add(Ui.Text(it != null ? it.Name : id, "reaper-choice-name"));
                    col.Add(Ui.Text("Buy back: " + Format.Whole(Reaper.Toll(it)) + "g", "dim", "small"));
                    row.Add(col);
                    row.Add(Ui.Btn("Give", () =>
                    {
                        var why = game.GiveToReaper(itemId);
                        if (why != null) { toasts.Show(why, "toast-danger"); return; }
                        toasts.Show("The Reaper takes your " + (it != null ? it.Name : itemId) + ". Buy it back from his Keep in Combat",
                            "toast-info", null, Art.Character("reaper"), 6f);
                        if (layer != null) layer.RemoveFromHierarchy();
                    }, "btn-danger", "btn-small"));
                    list.Add(row);
                }
                body.Add(list);
            }
            layer = Popup.Open(from, "The Reaper", body, "reaper-popup");
        }
    }

    /// <summary>
    /// Combat panel card: "The Reaper awaits…" with Face the Reaper, his Keep (Buy back for the toll), and the Mark's
    /// fighting time left. Hidden when he has no claim on you. Rebuilt on <see cref="Game.ReaperChanged"/> and when
    /// your coins cross a toll; the Mark's time is set each frame (change-only).
    /// </summary>
    public sealed class ReaperCard
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly Toasts toasts;
        readonly VisualElement awaits, keep, keepList;
        readonly Label markText, waitedText;
        readonly List<KeyValuePair<long, Button>> buyButtons = new List<KeyValuePair<long, Button>>();
        bool dirty = true;
        long waitStamp, markStamp;

        public ReaperCard(Game game, Toasts toasts)
        {
            this.game = game;
            this.toasts = toasts;
            Root = Banner.Card("reaper-card"); // a banner card in his violet

            var head = Ui.Div("reaper-card-head");
            head.Add(Art.Sprite(Art.Character("reaper"), Art.Px2, "The Reaper", "reaper-card-art"));
            var col = Ui.Div("reaper-card-col");
            col.Add(Ui.Text("The Reaper", "reaper-card-title"));
            markText = Ui.Text("", "small", "reaper-mark");
            col.Add(markText);
            head.Add(col);
            Root.Add(head);

            awaits = Ui.Div("reaper-awaits");
            awaits.Add(Ui.Text(ReaperUi.AwaitsLine, "reaper-awaits-text"));
            waitedText = Ui.Text("", "dim", "small");
            awaits.Add(waitedText);
            awaits.Add(Ui.Btn("Face the Reaper", () => ReaperUi.Open(Root, game, toasts), "btn-danger", "btn-small"));
            HoverCard.Hint(awaits, "You fell in combat. Give him one piece of the gear you wore to fight again.");
            Root.Add(awaits);

            keep = Ui.Div("reaper-keep");
            keep.Add(Banner.Section("His Keep", "buy back what he took", "reaper-keep-title"));
            keepList = Ui.Div("reaper-keep-list");
            keep.Add(keepList);
            Root.Add(keep);

            game.ReaperChanged += OnChanged;
        }

        public void Unbind() { game.ReaperChanged -= OnChanged; }

        void OnChanged() { dirty = true; }

        public void Refresh()
        {
            var st = game.State;
            bool waits = Reaper.Awaits(st), marked = Reaper.Marked(st), holds = st.Reaper.Keep.Count > 0;
            Ui.Show(Root, waits || marked || holds);
            Ui.Show(awaits, waits);
            Root.EnableInClassList("reaper-waiting", waits);
            // Both lines show whole seconds at most: rebuild them only when that second ticks over.
            if (waits)
            {
                long waited = st.Reaper.ArrivedUtc == default(DateTime) ? -1 : (long)Math.Floor((DateTime.UtcNow - st.Reaper.ArrivedUtc).TotalSeconds);
                if (new Stamp().Add(waited).Changed(ref waitStamp)) Ui.SetText(waitedText, ReaperUi.WaitedText(st) ?? "");
            }
            Ui.Show(markText, marked);
            if (marked && new Stamp().Add(Math.Ceiling(st.Reaper.MarkSeconds)).Changed(ref markStamp))
                Ui.SetText(markText, "Reaper's Mark: −" + Format.Percent(GameRules.ReaperMarkXpCut) + " combat xp · "
                    + Format.Duration(Math.Ceiling(st.Reaper.MarkSeconds)) + " of fighting left");
            Ui.Show(keep, holds);
            if (dirty) Build();
            long coins = st.Coins;
            foreach (var kv in buyButtons) if (kv.Value.enabledSelf != coins >= kv.Key) kv.Value.SetEnabled(coins >= kv.Key);
        }

        void Build()
        {
            dirty = false;
            keepList.Clear();
            buyButtons.Clear();
            var ids = new List<string>(game.State.Reaper.Keep.Keys);
            ids.Sort(StringComparer.Ordinal);
            foreach (var id in ids)
            {
                var itemId = id;
                var it = game.Content.Item(id);
                long toll = Reaper.Toll(it);
                long n = game.State.Reaper.Keep[id];
                var row = Ui.Div("reaper-keep-row");
                row.Add(ItemIcon.Make(it, id, "icon-small"));
                row.Add(Ui.Text((it != null ? it.Name : id) + (n > 1 ? " ×" + n : ""), "reaper-keep-name"));
                var buy = Ui.Btn("Buy back · " + Format.Whole(toll) + "g", () =>
                {
                    var why = game.ReclaimFromReaper(itemId);
                    if (why != null) toasts.Show(why, "toast-danger");
                    else toasts.Show((it != null ? it.Name : itemId) + " is back in your bank", "toast-info", null, Art.Character("reaper"));
                }, "btn-secondary", "btn-small");
                HoverCard.Hint(buy, "Pay the Reaper's toll: " + Format.Percent(GameRules.ReaperTollShare) + " of its value (at least "
                    + GameRules.ReaperTollMin + "g). It goes back to your bank.");
                row.Add(buy);
                buyButtons.Add(new KeyValuePair<long, Button>(toll, buy));
                keepList.Add(row);
            }
        }
    }
}
