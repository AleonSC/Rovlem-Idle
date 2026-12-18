using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Devotion's censer (Game.Incense.cs): a small icon top right of the work scene (<see cref="Root"/>; gold edge, a
    /// burns-left bar and count while a stick is lit, grey when not) that opens the Censer window: the lit incense, its
    /// effect and burns left, Auto-light, Put out, and every incense to light. Rules are in <see cref="Incense"/>.
    /// While nothing burns but the bank holds incense (<see cref="Incense.Ready"/>) the icon is "ready": it pulses gold
    /// with a "!" corner tag, so the player sees there is something to light.
    /// </summary>
    public sealed class CenserBar
    {
        public readonly Button Root;
        readonly Game game;
        readonly Toasts toasts;
        readonly Bar iconBar;
        readonly Label iconCount, iconReady;
        IncensePopup popup;
        long stamp;
        bool ready, pulseOn;
        /// <summary>Half a breath of the ready glow, seconds (USS eases between the two looks).</summary>
        const float PulseSeconds = 0.9f;

        public CenserBar(Game game, Toasts toasts)
        {
            this.game = game;
            this.toasts = toasts;
            Root = Ui.Btn("", Open, "censer-btn");
            Root.Add(Art.Sprite(Icon, 0, "Censer", "censer-btn-icon"));
            iconBar = new Bar("censer-btn-bar");
            iconBar.pickingMode = PickingMode.Ignore;
            Root.Add(iconBar);
            iconCount = Ui.Text("", "censer-btn-count");
            iconCount.pickingMode = PickingMode.Ignore;
            Root.Add(iconCount);
            iconReady = Ui.Text("!", "censer-btn-ready");
            iconReady.pickingMode = PickingMode.Ignore;
            Root.Add(iconReady);
        }

        static UnityEngine.Texture2D Icon { get { return Art.Load("Ui", "icon_censer"); } }

        public void Refresh()
        {
            var st = game.State;
            var c = st.Censer;
            if (new Stamp().Add(c.ItemId).Add((long)c.Burns).Add(c.Auto ? 1L : 0L).Add(st.Bank.Version).Changed(ref stamp))
            {
                var item = c.ItemId != null ? game.Content.Item(c.ItemId) : null;
                var lit = Incense.Lit(game.Content, st);
                ready = Incense.Ready(game.Content, st);
                Root.EnableInClassList("lit", lit != null);
                Root.EnableInClassList("ready", ready);
                Ui.Show(iconReady, ready);
                Ui.Show(iconBar, lit != null);
                Ui.Show(iconCount, lit != null);
                if (lit != null)
                {
                    iconBar.Set(item.Incense.Burns > 0 ? (double)c.Burns / item.Incense.Burns : 0);
                    Ui.SetText(iconCount, Format.Compact(c.Burns));
                }
                HoverCard.Hint(Root, item == null || lit == null
                    ? (ready ? "Censer: nothing burning, and you have incense. Click to light it."
                             : "Censer: nothing burning. Click to light incense.")
                    : "Censer: " + item.Name + "\n" + Incense.Effect(item.Incense) + "\n" + Format.Whole(c.Burns) + " / "
                      + Format.Whole(item.Incense.Burns) + " burns left  ·  Auto-light " + (c.Auto ? "on" : "off") + "\nClick to open");
            }
            bool on = ready && !game.IsSimulating && ((int)(UnityEngine.Time.unscaledTime / PulseSeconds)) % 2 == 0;
            if (on != pulseOn)
            {
                pulseOn = on;
                Root.EnableInClassList("pulse", on);
            }
            if (popup != null)
            {
                if (popup.Layer.parent == null) popup = null;
                else popup.Refresh();
            }
        }

        void Open()
        {
            if (popup != null && popup.Layer.parent != null) Popup.Dismiss(popup.Layer);
            popup = new IncensePopup(game, toasts, Root);
        }

        /// <summary>The Censer window: the lit stick's card (like a pyre's node card on its side: the art in a deep well
        /// with a CENSER badge and a skill-colour bottom edge, then the name, the effect and the burns left), Auto-light
        /// and Put out, then every incense: its effect, how many you hold (or the level that makes it), and Light.</summary>
        sealed class IncensePopup
        {
            public readonly VisualElement Layer;
            readonly Game game;
            readonly List<ItemDef> items = new List<ItemDef>();
            readonly List<Row> rows = new List<Row>();
            VisualElement card, well;
            Label name, effect, burns;
            Bar bar;
            Button autoOn, autoOff, putOut;
            string shownItem;
            long stamp, cardStamp;

            sealed class Row
            {
                public VisualElement Root;
                public Label Count;
                public Button Light;
            }

            public IncensePopup(Game game, Toasts toasts, VisualElement from)
            {
                this.game = game;
                var body = Ui.Div("censer-popup-body");
                body.Add(BuildCard());
                var ctl = Ui.Div("row", "censer-controls");
                ctl.Add(Ui.Text("Auto-light", "censer-auto-label"));
                var seg = Banner.Seg("censer-auto");
                autoOn = SegBtn("Auto", true);
                autoOff = SegBtn("Off", false);
                seg.Add(autoOn);
                seg.Add(autoOff);
                HoverCard.Hint(seg, "Auto-light: when a stick burns out, light the next one of the same incense from your bank.");
                ctl.Add(seg);
                putOut = Ui.Btn("Put out", () => game.PutOutIncense(), "btn-ghost", "btn-small", "censer-put-out");
                HoverCard.Hint(putOut, "Put the censer out. An untouched stick goes back to your bank; a started one is used up.");
                ctl.Add(putOut);
                body.Add(ctl);
                body.Add(Banner.Section("Incense", "light one from your bank"));
                foreach (var it in game.Content.ItemList)
                {
                    if (it.Incense == null) continue;
                    items.Add(it);
                    var item = it;
                    var r = new Row();
                    r.Root = Banner.DimCard("row", "censer-row");
                    r.Root.Add(Banner.Diamond());
                    r.Root.Add(Banner.Well(Art.Sprite(Art.Item(it.Id), 0, it.Name), "censer-row-well"));
                    var col = Ui.Div("censer-col");
                    col.Add(Ui.Text(it.Name, "censer-row-name"));
                    col.Add(Ui.Text(Incense.Describe(it.Incense), "censer-row-effect"));
                    r.Root.Add(col);
                    r.Count = Ui.Text("", "censer-row-count");
                    r.Root.Add(r.Count);
                    r.Light = Ui.Btn("Light", () =>
                    {
                        string why;
                        if (!game.LightIncense(item.Id, out why) && why != null) toasts.Show(why, "toast-danger");
                    }, "btn-small");
                    r.Root.Add(r.Light);
                    rows.Add(r);
                    body.Add(r.Root);
                }
                Layer = Popup.Open(from, Icon, "Censer", Ui.Text("One stick burns at a time and loses a burn each time a pyre burns, offline too. Incense only helps Devotion."), body, "censer-popup");
                Refresh();
            }

            VisualElement BuildCard()
            {
                var color = Theme.Skill(Devotion.SkillId);
                card = Banner.Card("row", "censer-bar");
                var art = Ui.Div("node-art", "censer-art");
                art.style.borderBottomColor = color;
                var scene = Ui.Div("node-scene");
                scene.style.unityBackgroundImageTintColor = color;
                scene.pickingMode = PickingMode.Ignore;
                art.Add(scene);
                var soil = Ui.Div("node-soil");
                soil.pickingMode = PickingMode.Ignore;
                art.Add(soil);
                well = Ui.Div("censer-well");
                art.Add(well);
                var corner = Ui.Div("node-corner");
                corner.Add(Ui.Text("CENSER", "level-badge", "censer-badge"));
                art.Add(corner);
                card.Add(art);
                var col = Ui.Div("censer-col");
                name = Ui.Text("", "node-title", "censer-name");
                col.Add(name);
                effect = Ui.Text("", "censer-effect");
                col.Add(effect);
                bar = new Bar("censer-burns-bar");
                burns = Ui.Text("", "censer-burns");
                burns.pickingMode = PickingMode.Ignore;
                bar.Add(burns);
                col.Add(bar);
                card.Add(col);
                return card;
            }

            Button SegBtn(string text, bool on)
            {
                var b = new Button(() => game.SetIncenseAuto(on)) { text = text };
                b.AddToClassList("seg-btn");
                return b;
            }

            void RefreshCard()
            {
                var st = game.State;
                var c = st.Censer;
                if (!new Stamp().Add(c.ItemId).Add((long)c.Burns).Add(c.Auto ? 1L : 0L).Add(st.Bank.Version).Changed(ref cardStamp)) return;
                var item = c.ItemId != null ? game.Content.Item(c.ItemId) : null;
                var lit = Incense.Lit(game.Content, st);
                if (shownItem != (c.ItemId ?? ""))
                {
                    shownItem = c.ItemId ?? "";
                    well.Clear();
                    well.Add(item != null ? Art.Sprite(Art.Item(item.Id), Art.Px2, item.Name, "node-sprite")
                        : Art.Sprite(Icon, Art.Px2, "Censer", "node-sprite"));
                }
                well.EnableInClassList("off", lit == null);
                card.EnableInClassList("lit", lit != null);
                Ui.SetText(name, item == null ? "Nothing burning" : item.Name);
                Ui.SetText(effect, item == null ? "Light incense below to help every pyre burn. Make it under Incense in Devotion."
                    : Incense.Effect(item.Incense));
                effect.EnableInClassList("off", lit == null);
                Ui.Show(bar, item != null);
                bar.Set(item != null && item.Incense.Burns > 0 ? (double)c.Burns / item.Incense.Burns : 0);
                long held = item != null ? st.Bank.Count(item.Id) : 0;
                Ui.SetText(burns, item == null ? "" : lit != null
                    ? Format.Whole(c.Burns) + " / " + Format.Whole(item.Incense.Burns) + " burns left  ·  " + Format.Compact(held) + " in bank"
                    : "Burnt out  ·  " + Format.Compact(held) + " in bank");
                autoOn.EnableInClassList("selected", c.Auto);
                autoOff.EnableInClassList("selected", !c.Auto);
                putOut.SetEnabled(item != null);
            }

            public void Refresh()
            {
                RefreshCard();
                var st = game.State;
                if (!new Stamp().Add(st.Censer.ItemId).Add(st.Censer.Burns > 0 ? 1L : 0L).Add(st.Bank.Version).Changed(ref stamp)) return;
                for (int i = 0; i < items.Count; i++)
                {
                    var it = items[i];
                    var r = rows[i];
                    long held = st.Bank.Count(it.Id);
                    bool lit = st.Censer.ItemId == it.Id && st.Censer.Burns > 0;
                    string why = game.CanLightIncense(it.Id);
                    r.Root.EnableInClassList("picked", lit);
                    r.Root.EnableInClassList("empty", held == 0 && !lit);
                    Ui.SetText(r.Count, held > 0 ? Format.Compact(held) + " in bank" : "made at Devotion " + MakeLevel(it.Id));
                    Ui.SetText(r.Light, lit ? "Lit" : "Light");
                    r.Light.SetEnabled(why == null);
                    r.Light.EnableInClassList("btn-primary", why == null);
                    r.Light.EnableInClassList("btn-secondary", why != null);
                    HoverCard.Hint(r.Light, why);
                }
            }

            string MakeLevel(string itemId)
            {
                var dev = game.Content.Skill(Devotion.SkillId);
                foreach (var n in dev.Nodes)
                    foreach (var o in n.Outputs)
                        if (o.ItemId == itemId) return "LV " + n.LevelRequired;
                return "";
            }
        }
    }
}
