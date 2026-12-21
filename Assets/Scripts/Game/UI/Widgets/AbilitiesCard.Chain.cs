using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Abilities tab's ability chain: every unlock of the style in proficiency order (its abilities and the rotation
    /// slots that open at <see cref="Abilities.SlotLevels"/>) as one sideways <see cref="Carousel"/>. Each link has a
    /// ◆ node with its proficiency over its tile; the line between two nodes fills gold as proficiency climbs from one
    /// to the next. The first time the tab is built, the chain scrolls so the next unlock is in view.
    /// </summary>
    public sealed partial class AbilitiesCard
    {
        /// <summary>One link of the chain: an ability, or a rotation slot opening (<see cref="Slot"/> ≥ 0).</summary>
        sealed class Link
        {
            public int Req, Order, Slot = -1;
            public AbilityDef Ability;
        }

        static readonly string[] SlotWords = { "first", "second", "third", "fourth", "fifth", "sixth" };

        VisualElement scrollTo;
        bool scrolledOnce;

        /// <summary>Rebuilds the chain. <paramref name="full"/>: why an unlocked ability can't be switched on, if one can't.</summary>
        void BuildChain(int level, List<AbilityDef> rotation, out string full)
        {
            var c = game.Content;
            var st = game.State;
            full = null;
            var links = new List<Link>();
            foreach (var a in c.AbilitiesFor(skill.Id)) links.Add(new Link { Req = a.Proficiency, Ability = a, Order = links.Count });
            for (int i = 0; i < Abilities.SlotLevels.Length; i++)
                if (Abilities.SlotLevels[i] > 1) links.Add(new Link { Req = Abilities.SlotLevels[i], Slot = i, Order = 1000 + i });
            links.Sort((x, y) => x.Req != y.Req ? x.Req.CompareTo(y.Req) : x.Order.CompareTo(y.Order));

            // How far proficiency has come from each link's previous node to it (0..1); the line is half in each link.
            var reach = new float[links.Count];
            int next = -1;
            for (int i = 0; i < links.Count; i++)
            {
                int from = i > 0 ? links[i - 1].Req : 0;
                reach[i] = links[i].Req <= from ? (level >= links[i].Req ? 1 : 0) : UnityEngine.Mathf.Clamp01((float)(level - from) / (links[i].Req - from));
                if (next < 0 && level < links[i].Req) next = i;
            }

            chain.Clear();
            var items = new List<VisualElement>();
            for (int i = 0; i < links.Count; i++)
            {
                var l = links[i];
                bool done = level >= l.Req, isNext = i == next;
                var item = Ui.Div("ability-link");
                item.EnableInClassList("done", done);
                item.EnableInClassList("next", isNext);
                var head = Ui.Div("ability-link-head");
                head.Add(Line("left", UnityEngine.Mathf.Clamp01(reach[i] * 2 - 1)));
                head.Add(Line("right", i + 1 < links.Count ? UnityEngine.Mathf.Clamp01(reach[i + 1] * 2) : done ? 1 : 0));
                head.Add(Ui.Div("ability-link-gem"));
                head.Add(Ui.Text("P " + l.Req, "ability-link-req"));
                item.Add(head);
                if (l.Ability != null)
                {
                    var a = l.Ability;
                    string why = Abilities.Unlocked(st, a) && !Abilities.IsOn(st, a) ? Abilities.CanSwitchOn(c, st, a) : null;
                    if (why != null && full == null) full = a.Name + " is unlocked but " + char.ToLowerInvariant(why[0]) + why.Substring(1) + ".";
                    item.Add(Tile(a, rotation.IndexOf(a), isNext, why, level));
                }
                else item.Add(SlotTile(l.Slot, l.Req, done, isNext, level));
                chain.Add(item);
                items.Add(item);
            }
            if (!scrolledOnce && items.Count > 0)
            {
                scrolledOnce = true;
                int at = next < 0 ? items.Count - 1 : System.Math.Max(0, next - 1); // the last one reached, then the next
                scrollTo = at > 0 ? items[at] : null;
            }
        }

        /// <summary>Half of the line between two nodes, <paramref name="fill"/> (0..1) of it gold from the left.</summary>
        static VisualElement Line(string side, float fill)
        {
            var line = Ui.Div("ability-link-line", side);
            var f = Ui.Div("ability-link-fill");
            f.style.width = Length.Percent(fill * 100f);
            line.Add(f);
            return line;
        }

        /// <summary>A rotation slot opening, as a link of the chain.</summary>
        VisualElement SlotTile(int slot, int req, bool open, bool isNext, int level)
        {
            var tile = Ui.Div("ability-tile", "ability-tile-slot");
            tile.EnableInClassList("on", open);
            tile.EnableInClassList("next", isNext);
            tile.EnableInClassList("locked", !open && !isNext);
            var prof = Banner.Tag("P " + req, "ability-tile-prof");
            prof.EnableInClassList("off", !open);
            tile.Add(prof);
            var well = Ui.Div("banner-well", "ability-slot-tile-well");
            if (open) well.Add(Ui.Text((slot + 1).ToString(), "ability-slot-tile-num"));
            else well.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-more-lock"));
            tile.Add(well);
            tile.Add(Ui.Text("Rotation slot " + (slot + 1), "ability-tile-name"));
            tile.Add(Ui.Text("SLOT", "ability-tile-kind"));
            string word = slot < SlotWords.Length ? SlotWords[slot] : (slot + 1) + "th";
            tile.Add(Ui.Text("A " + word + " ability fits in your rotation", "ability-tile-desc"));
            var foot = Ui.Div("ability-tile-foot");
            if (open) foot.Add(Ui.Text("Open", "ability-slot-open-text"));
            else if (isNext)
            {
                var line = Ui.Div("row", "ability-next-line");
                line.Add(Ui.Text("Proficiency " + level + " / " + req, "ability-next-text"));
                line.Add(Ui.Text((req - level) + " to go", "ability-next-text", "right"));
                foot.Add(line);
                var bar = new Bar("bar-skill-prof", "ability-next-bar");
                bar.Set(req > 0 ? (double)level / req : 0);
                foot.Add(bar);
            }
            else
            {
                var line = Ui.Div("row", "ability-locked-line");
                line.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-chip-icon"));
                line.Add(Ui.Text("Proficiency " + req, "ability-locked-text"));
                foot.Add(line);
            }
            tile.Add(foot);
            HoverCard.Hint(tile, open ? "Rotation slot " + (slot + 1) + " is open" : skill.Name + " proficiency " + req + " opens rotation slot " + (slot + 1));
            return tile;
        }
    }
}
