using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Hitpoints page's Vitals popup, opened by the icon at the top left of its Survival tree: your HP (with the auto-eat line) and what Hitpoints
    /// does for you now: the after-kill eat line, damage taken, food healing, the auto-eat line, the knock-out and the share of combat
    /// level. Each box shows its base, and in green what the tree adds (rules in Core <see cref="PlayerHealth"/>).
    /// </summary>
    public sealed class VitalsCard
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly Label hpValue, hpMax, hpSub;
        readonly Bar hpBar;
        readonly VisualElement eatTick;
        readonly Box restEat, damage, food, eat, knockout, combat;
        long stamp;

        /// <summary>One stat box: icon well, label, value (gold), then the base (dim) and the tree's bonus (green).</summary>
        sealed class Box
        {
            public readonly VisualElement Root, Icon;
            public readonly Label Value, Unit, Base, Bonus;

            public Box(Texture2D icon, string label, string hint)
            {
                Root = Ui.Div("row", "vitals-box");
                Icon = Art.Sprite(icon, 0, label, "vitals-icon");
                Root.Add(Banner.Well(Icon, "vitals-well"));
                var col = Ui.Div("vitals-col");
                col.Add(Ui.Text(label.ToUpperInvariant(), "vitals-label"));
                var line = Ui.Div("row", "vitals-value-row");
                Value = Ui.Text("", "vitals-value");
                line.Add(Value);
                Unit = Ui.Text("", "vitals-unit");
                line.Add(Unit);
                col.Add(line);
                var sub = Ui.Div("row", "vitals-sub-row");
                Base = Ui.Text("", "vitals-base");
                sub.Add(Base);
                Bonus = Ui.Text("", "vitals-bonus");
                sub.Add(Bonus);
                col.Add(sub);
                Root.Add(col);
                HoverCard.Hint(Root, hint);
            }

            public void Set(string value, string unit, string baseText, string bonus)
            {
                Ui.SetText(Value, value);
                Ui.SetText(Unit, unit);
                Ui.SetText(Base, baseText);
                Ui.SetText(Bonus, bonus ?? "");
                Ui.Show(Bonus, !string.IsNullOrEmpty(bonus));
            }
        }

        public VitalsCard(Game game)
        {
            this.game = game;
            Root = Ui.Div("vitals-body");
            var row = Ui.Div("row", "vitals-row");

            // HP: "HP 3,379 / 3,379" over a bar with the auto-eat line.
            var hp = Ui.Div("vitals-box", "vitals-hp");
            var hpLine = Ui.Div("row", "vitals-value-row");
            hpLine.Add(Ui.Text("HP", "vitals-label", "vitals-hp-label"));
            hpValue = Ui.Text("", "vitals-value");
            hpLine.Add(hpValue);
            hpMax = Ui.Text("", "vitals-unit");
            hpLine.Add(hpMax);
            hpLine.Add(Ui.Div("spacer"));
            hpSub = Ui.Text("", "vitals-base");
            hpLine.Add(hpSub);
            hp.Add(hpLine);
            hpBar = new Bar("vitals-hp-bar", "tone-danger").Ease(true);
            eatTick = Ui.Div("food-eat-tick");
            hpBar.Add(eatTick);
            hp.Add(hpBar);
            HoverCard.Hint(hp, "Your HP: " + GameRules.StartingHp + ", +" + GameRules.HpPerHitpointsLevel + " a Hitpoints level, more with Thick Hide. Food is eaten below the line.");
            row.Add(hp);

            restEat = Add(row, Art.Talent(TalentEffect.RestEat), "After a kill", "Steady Breath: after each kill you take a bite while under this share of max HP, never wasting one (in a fight it waits " + Format.Seconds(GameRules.EatSeconds) + " after your last bite). HP doesn't regenerate on its own");
            damage = Add(row, Art.Talent(TalentEffect.Toughness), "Damage taken", "Hardy, Crocskin Boots and a full Bearhide set cut every hit you take; Last Stand cuts more while you're low");
            food = Add(row, Art.Talent(TalentEffect.FoodHeal), "Food heals", "HP one bite of your chosen food heals (Hearty Appetite and your style's food talent). Light Eater sometimes saves the bite");
            eat = Add(row, Art.Talent(TalentEffect.AutoEat), "Auto-eat", "You eat when HP falls below this share of max HP (Watchful raises it)");
            knockout = Add(row, Art.Talent(TalentEffect.Knockout), "Knock-out", "How long you're out at 0 Stature while thieving (Shake It Off shortens it)");
            combat = Add(row, Art.Skill("combat"), "Combat level", "Hitpoints counts for " + Format.Percent(CombatStyle.HitpointsWeight) + " of your combat level");
            Ui.MarkEnds(row);
            Root.Add(row);
        }

        static Box Add(VisualElement row, Texture2D icon, string label, string hint)
        {
            var b = new Box(icon, label, hint);
            row.Add(b.Root);
            return b;
        }

        public const string Subtitle = "What Hitpoints and its Survival tree do for you now";

        /// <summary>The Vitals popup, opened from <paramref name="from"/>; refresh the card it returns while it is open.</summary>
        public static VitalsCard Open(Game game, VisualElement from)
        {
            var v = new VitalsCard(game);
            v.Refresh();
            Popup.Open(from, Art.Load("Ui", "icon_graph"), "Vitals", Ui.Text(Subtitle), v.Root, "vitals-popup");
            return v;
        }

        /// <summary>Per frame from the style page while the popup is open: the HP bar always, the numbers only when they change.</summary>
        public void Refresh()
        {
            var c = game.Content;
            var st = game.State;
            double max = PlayerHealth.Max(c, st), eatAt = PlayerHealth.AutoEatAt(c, st);
            hpBar.Set(PlayerHealth.Current(c, st) / max);
            hpBar.EnableInClassList("low", PlayerHealth.IsLow(c, st));
            var foodItem = c.Item(st.FoodItemId);
            int level = st.Level(SkillIds.Hitpoints);
            if (!new Stamp().Add(PlayerHealth.Shown(c, st)).Add(max).Add(eatAt).Add(foodItem).Add((long)level)
                .Add((long)st.Talents.Count).Add((long)Talents.PointsSpent(c, st, SkillIds.Hitpoints)).Add(CombatStyle.Of(c, st)).Changed(ref stamp)) return;

            Ui.SetText(hpValue, Format.Whole(PlayerHealth.Shown(c, st)));
            Ui.SetText(hpMax, "/ " + Format.Whole(max));
            double thick = Talents.Survival(c, st, TalentEffect.MaxHp);
            Ui.SetText(hpSub, thick > 0 ? "+" + Format.Percent(thick) + " max (Thick Hide)" : Format.Whole(CombatFormulas.PlayerMaxHp(level)) + " from level " + level);
            eatTick.style.left = Length.Percent((float)(eatAt * 100));

            double restAt = PlayerHealth.RestEatAt(c, st);
            restEat.Set(restAt > 0 ? Format.Percent(restAt) : "—", "", restAt > 0 ? "of max HP" : "needs Steady Breath", null);

            double hardy = Talents.Survival(c, st, TalentEffect.Toughness), last = Talents.Survival(c, st, TalentEffect.LastStand);
            double cut = 1 - PlayerHealth.DamageTakenSteady(c, st);
            damage.Set(cut > 0 ? "−" + Format.Percent(cut) : "—", "", last > 0 ? "−" + Format.Percent(last) + " more under " + Format.Percent(GameRules.LastStandFraction)
                : cut > hardy + 1e-9 ? (hardy > 0 ? "from Hardy and your gear" : "from your gear") : "from Hardy", null);

            double heal = PlayerHealth.FoodHealBonus(c, st), light = Talents.Survival(c, st, TalentEffect.LightEater);
            if (foodItem != null && foodItem.Heal > 0)
            {
                Art.Set(food.Icon, Art.Item(foodItem.Id));
                food.Set(Format.Whole(PlayerHealth.FoodHeal(c, st, foodItem)), " HP", foodItem.Name + " " + Format.Whole(foodItem.Heal),
                    heal > 0 ? "+" + Format.Percent(heal) : null);
            }
            else
            {
                Art.Set(food.Icon, Art.Talent(TalentEffect.FoodHeal));
                food.Set(heal > 0 ? "+" + Format.Percent(heal) : "—", "", "no food chosen", null);
            }
            if (light > 0) Ui.SetText(food.Base, food.Base.text + "  ·  " + Format.Percent(light) + " saved");

            double watch = eatAt - GameRules.AutoEatThreshold;
            eat.Set(Format.Percent(eatAt), "", "of max HP", watch > 0 ? "+" + Format.Percent(watch) : null);

            double ko = PlayerHealth.KnockoutSeconds(c, st), off = GameRules.KnockoutStunSeconds - ko;
            knockout.Set(Format.Whole(ko) + "s", "", "at 0 Stature", off > 0 ? "−" + Format.Whole(off) + "s" : null);

            combat.Set("+" + (CombatStyle.HitpointsWeight * level).ToString("0.#", System.Globalization.CultureInfo.InvariantCulture), "",
                Format.Percent(CombatStyle.HitpointsWeight) + " of Hitpoints level", null);
        }
    }
}
