using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Every pet: found ones with when/how, missing ones as silhouettes with training time so far.</summary>
    public sealed class PetsPanel : Panel
    {
        readonly Game game;
        readonly Label sub;
        readonly Bar bar;
        readonly VisualElement grid;
        int builtFor = -1;
        float nextTick;
        /// <summary>Missing pets' "Trained" values, updated in place once a second.</summary>
        readonly List<KeyValuePair<Label, string>> trainedLines = new List<KeyValuePair<Label, string>>();

        public PetsPanel(Game game) : base("panel", "pets-panel")
        {
            this.game = game;
            Root.Add(LogUi.Header("pets", "Pets", "tone-pet", out sub, out bar));
            Root.Add(Ui.Text("Each skill has a pet, found very rarely while training it (about one per "
                + GameRules.PetAverageHours + "h). A pet gives +" + Math.Round(GameRules.PetXpBonus * 100) + "% XP in its skill.", "hint"));
            var scroll = new Carousel("panel-scroll");
            grid = Ui.Div("card-grid");
            scroll.Add(grid);
            Root.Add(scroll);
        }

        public override void OnShow() { builtFor = -1; }

        public override void Refresh()
        {
            var st = game.State;
            int found = st.Pets.Count;
            if (found != builtFor)
            {
                builtFor = found;
                Ui.SetText(sub, found + " / " + game.Content.PetList.Count + " found");
                bar.Set(game.Content.PetList.Count == 0 ? 0 : (double)found / game.Content.PetList.Count);
                Build();
                nextTick = 0;
            }
            // Training time on missing pets ticks up: update those lines once a second.
            if (UnityEngine.Time.unscaledTime < nextTick) return;
            nextTick = UnityEngine.Time.unscaledTime + 1f;
            foreach (var kv in trainedLines)
                Ui.SetText(kv.Key, Format.Duration(st.Stats.Get(Stat.SkillSeconds(kv.Value))));
        }

        void Build()
        {
            grid.Clear();
            trainedLines.Clear();
            var st = game.State;
            var now = DateTime.UtcNow;
            foreach (var pet in game.Content.PetList)
            {
                PetRecord rec;
                bool has = st.Pets.TryGetValue(pet.Id, out rec);
                var skill = game.Content.Skill(pet.SkillId);
                var card = Ui.Div("card", "pet-card");
                card.EnableInClassList("found", has);

                var art = Ui.Div("pet-art");
                // Hover card only once found: it shows the pet's name.
                var sprite = Art.Sprite(Art.Load("Pets", pet.Id), Art.Px3, has ? pet.Name : "???", "pet-sprite");
                if (has) HoverCard.Attach(sprite, WikiKind.Pet, pet.Id);
                sprite.EnableInClassList("locked-sprite", !has);
                art.Add(sprite);
                card.Add(art);

                // Simple card: name, skill, then label / value rows like the hover cards.
                var body = Ui.Div("node-body");
                body.Add(Ui.Text(has ? pet.Name : "???", "node-title"));
                body.Add(Ui.Text(skill.Name, "dim", "small"));
                var bonus = Line(body, "Bonus", "+" + Math.Round(pet.XpBonus * 100) + "% XP");
                if (has) bonus.AddToClassList("good-text");
                if (has) Line(body, "Found", Format.Ago(rec.FoundUtc, now)).AddToClassList("good-text");
                else
                {
                    Line(body, "Found", "Not yet").AddToClassList("danger-text");
                    trainedLines.Add(new KeyValuePair<Label, string>(Line(body, "Trained", ""), skill.Id));
                }
                card.Add(body);
                grid.Add(card);
            }
        }

        /// <summary>A "label  value" row (hover-card style); returns the value label.</summary>
        static Label Line(VisualElement into, string label, string value)
        {
            var row = Ui.Div("tooltip-line");
            row.Add(Ui.Text(label, "tooltip-label"));
            var v = Ui.Text(value, "tooltip-value");
            row.Add(v);
            into.Add(row);
            return v;
        }
    }
}
