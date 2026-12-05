using System;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Title screen: profile cards (continue, play, delete with confirm) and a new-profile slot.</summary>
    public sealed class ProfileScreen : Panel
    {
        readonly GameRunner runner;
        readonly VisualElement list;
        readonly Label error;
        string confirmDeleteId;

        public ProfileScreen(GameRunner runner) : base("screen", "profile-screen")
        {
            this.runner = runner;
            var brand = Ui.Div("brand");
            brand.Add(Ui.Text("ROVLEM", "brand-title"));
            brand.Add(Ui.Text("an idle adventure", "brand-subtitle"));
            Root.Add(brand);

            list = Ui.Div("profile-list");
            Root.Add(list);
            error = Ui.Text("", "error-text");
            Root.Add(error);
        }

        public override void OnShow() { Rebuild(); }

        public override void Refresh() { }

        void Rebuild()
        {
            list.Clear();
            var pm = runner.Profiles;
            var now = DateTime.UtcNow;
            foreach (var p in pm.List())
            {
                var id = p.Id;
                var card = Ui.Div("card", "profile-card");
                if (id == pm.LastProfileId) card.AddToClassList("last-played");

                var avatar = Ui.Text(p.Name.Substring(0, 1).ToUpperInvariant(), "avatar");
                card.Add(avatar);

                var info = Ui.Div("profile-info");
                info.Add(Ui.Text(p.Name, "h2"));
                info.Add(Ui.Text("Total level " + p.TotalLevel + "  ·  " + Format.Duration(p.PlayTimeSeconds) + " played", "dim"));
                info.Add(Ui.Text(p.Activity ?? "Idle", "activity"));
                info.Add(Ui.Text("Last played " + Format.Ago(p.LastSavedUtc, now), "dim", "small"));
                card.Add(info);

                var actions = Ui.Div("profile-actions");
                if (confirmDeleteId == id)
                {
                    actions.Add(Ui.Text("Delete forever?", "danger-text"));
                    actions.Add(Ui.Btn("Delete", () => { runner.DeleteProfile(id); confirmDeleteId = null; Rebuild(); }, "btn-danger"));
                    actions.Add(Ui.Btn("Keep", () => { confirmDeleteId = null; Rebuild(); }, "btn-ghost"));
                }
                else
                {
                    actions.Add(Ui.Btn(id == pm.LastProfileId ? "Continue" : "Play", () => Try(() => runner.LoadProfile(id)), "btn-primary"));
                    actions.Add(Ui.Btn("Delete", () => { confirmDeleteId = id; Rebuild(); }, "btn-ghost"));
                }
                card.Add(actions);
                list.Add(card);
            }

            var slots = Ui.Text(pm.List().Count + " / " + pm.MaxProfiles + " profiles", "dim", "small", "slots-text");
            if (pm.CanCreate)
            {
                var create = Ui.Div("card", "profile-card", "new-profile");
                var field = new TextField { maxLength = 24, value = "" };
                field.AddToClassList("name-field");
                var placeholder = Ui.Text("Name your adventurer", "dim", "field-label");
                var col = Ui.Div("profile-info");
                col.Add(placeholder);
                col.Add(field);
                create.Add(Ui.Text("+", "avatar", "avatar-new"));
                create.Add(col);
                var actions = Ui.Div("profile-actions");
                actions.Add(Ui.Btn("Begin", () => Try(() => runner.CreateProfile(field.value)), "btn-primary"));
                create.Add(actions);
                list.Add(create);
            }
            list.Add(slots);
        }

        void Try(Action a)
        {
            try { a(); Ui.SetText(error, ""); }
            catch (Exception e) { Ui.SetText(error, e.Message); UnityEngine.Debug.LogException(e); }
        }
    }
}
