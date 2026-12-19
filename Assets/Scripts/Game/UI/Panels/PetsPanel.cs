using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>Every pet: found ones with when/how, missing ones as silhouettes with training time so far.</summary>
    public sealed class PetsPanel : Panel
    {
        readonly Game game;
        readonly Label sub;
        readonly Bar bar;
        readonly VisualElement grid;
        int builtFor = -1;
        Throttle tick;
        /// <summary>Missing pets' "Trained" values, updated in place once a second.</summary>
        readonly List<KeyValuePair<Label, string>> trainedLines = new List<KeyValuePair<Label, string>>();
        /// <summary>Found pets' "Found" values ("3h ago"), updated in place once a second.</summary>
        readonly List<KeyValuePair<Label, DateTime>> foundLines = new List<KeyValuePair<Label, DateTime>>();
        /// <summary>Found pets' Train buttons (pet id), their ready look updated once a second.</summary>
        readonly List<KeyValuePair<Button, string>> trainButtons = new List<KeyValuePair<Button, string>>();

        public PetsPanel(Game game) : base("panel", "pets-panel")
        {
            this.game = game;
            Root.Add(LogUi.Header("pets", "Pets", "tone-pet", out sub, out bar));
            Root.Add(Ui.Text("Each skill has a pet, found very rarely while training it (about one per "
                + GameRules.PetAverageHours + "h). A pet gives +" + Math.Round(GameRules.PetXpBonus * 100) + "% XP in its skill; training it with coins adds +" + Math.Round(GameRules.PetTrainingXp * 100)
                + "% a level, up to " + PetTraining.MaxLevel + " levels.", "hint"));
            var scroll = new Carousel("panel-scroll");
            grid = Ui.Div("card-grid");
            scroll.Add(grid);
            Root.Add(scroll);
        }

        // The cards are kept between openings (rebuilt when a pet is found); their times update in place.
        public override void OnShow() { tick.Reset(); }

        public override void Refresh()
        {
            var st = game.State;
            int found = st.Pets.Count;
            // Rebuilt when a pet is found or trained.
            int key = found;
            foreach (var kv in st.Pets) key += kv.Value.Training * 1000;
            if (key != builtFor)
            {
                builtFor = key;
                Ui.SetText(sub, found + " / " + game.Content.PetList.Count + " found");
                bar.Set(game.Content.PetList.Count == 0 ? 0 : (double)found / game.Content.PetList.Count);
                Build();
                tick.Reset();
            }
            // Training time on missing pets ticks up, and found ones get older: update those lines once a second.
            if (!tick.Due(1f)) return;
            foreach (var kv in trainedLines)
                Ui.SetText(kv.Key, Format.Duration(st.Stats.Get(Stat.SkillSeconds(kv.Value))));
            var now = DateTime.UtcNow;
            foreach (var kv in foundLines) Ui.SetText(kv.Key, Format.Ago(kv.Value, now));
            foreach (var kv in trainButtons) SetTrainLook(kv.Key, kv.Value);
        }

        void SetTrainLook(Button b, string petId)
        {
            string why = game.CanTrainPet(petId);
            bool can = why == null;
            b.SetEnabled(can);
            b.EnableInClassList("btn-primary", can);
            b.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(b, can ? "+" + Format.Percent(GameRules.PetTrainingXp) + " XP from this pet" : why);
        }

        void Build()
        {
            grid.Clear();
            trainedLines.Clear();
            foundLines.Clear();
            trainButtons.Clear();
            var st = game.State;
            var now = DateTime.UtcNow;
            foreach (var pet in game.Content.PetList)
            {
                PetRecord rec;
                bool has = st.Pets.TryGetValue(pet.Id, out rec);
                var skill = game.Content.Skill(pet.SkillId);
                // Banner card: the pet in a gold portrait frame (its skill in the tag on top), its name on a plank, then
                // label / value rows like the hover cards. Missing pets are a silhouette on a dim card.
                var card = has ? Banner.Card("pet-card") : Banner.Card("dim", "pet-card");
                card.EnableInClassList("found", has);
                // Hover card only once found: it shows the pet's name.
                var sprite = Art.Sprite(Art.Load("Pets", pet.Id), Art.Px3, has ? pet.Name : "???", "pet-sprite");
                if (has) HoverCard.Attach(sprite, WikiKind.Pet, pet.Id);
                sprite.EnableInClassList("locked-sprite", !has);
                Label skillTag;
                card.Add(Banner.Portrait(sprite, skill != null ? skill.Name.ToUpperInvariant() : "EVERY STYLE", out skillTag, "pet-portrait"));
                skillTag.AddToClassList("small");
                skillTag.EnableInClassList("off", !has);
                card.Add(Banner.Plank(has ? pet.Name : "???", true, "pet-plank"));
                var body = Ui.Div("pet-lines");
                var bonus = Line(body, "Bonus", "+" + Format.Percent(PetTraining.Bonus(pet, has ? rec : null)) + " " + (pet.AllCombat ? "combat " : "") + "XP");
                if (has) bonus.AddToClassList("good-text");
                if (has)
                {
                    var found = Line(body, "Found", Format.Ago(rec.FoundUtc, now));
                    found.AddToClassList("good-text");
                    foundLines.Add(new KeyValuePair<Label, DateTime>(found, rec.FoundUtc));
                    Line(body, "Training", rec.Training + " / " + PetTraining.MaxLevel);
                }
                else
                {
                    Line(body, "Found", "Not yet").AddToClassList("danger-text");
                    if (skill != null) trainedLines.Add(new KeyValuePair<Label, string>(Line(body, "Trained", ""), skill.Id));
                    else Line(body, "From", "The Reaper's Hall");
                }
                card.Add(body);
                if (has && rec.Training < PetTraining.MaxLevel)
                {
                    string id = pet.Id;
                    var train = Ui.Btn("Train · " + Format.Whole(PetTraining.NextCost(rec.Training)) + " coins", () =>
                    {
                        string why;
                        game.TrainPet(id, out why);
                    }, "btn-small", "pet-train");
                    SetTrainLook(train, id);
                    trainButtons.Add(new KeyValuePair<Button, string>(train, id));
                    card.Add(train);
                }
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
