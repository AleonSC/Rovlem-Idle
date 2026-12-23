using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// You in what you wear, as you stand in a fight: the fight scene (<see cref="CombatScene"/>) and the Gear window.
    /// Stacked layers that share one 48px frame (Tools/ArtGen art/worn/looks.py), back to front: the cape, your body
    /// ("player_fight_body[_&lt;covered&gt;]": the outfit where no gear hides it; "h" head, "b" body, "l" legs), the
    /// worn legs, boots, body, head, shield and weapon ("gear_&lt;item&gt;"), and your hands: the worn gloves'
    /// "glove_&lt;item&gt;", else the worn body's, else the outfit's "player_fight_&lt;style&gt;_arm".
    /// A skilling outfit is one layer that hides all three parts. Gear with no such strip shows nothing.
    /// Two layouts. Arm (hands, shield, weapon; the frame <see cref="Show"/> takes): attack 0-6 = ready, raise, raise,
    /// high, swing, impact, recover; idle 7-8; hurt 9-11. Body (the rest): idle 0-1 (0 also while attacking), hurt 2-4.
    /// "glove_" strips hold the arm layout three times: Melee, Archery, Sorcery.
    /// </summary>
    public sealed class Fighter : VisualElement
    {
        /// <summary>First idle frame (of 2) and first hurt frame (of 3) in the arm layout.</summary>
        public const int Idle = 7, Hurt = 9;
        const int ArmFrames = 12;

        /// <summary>The worn layers, back to front; your own body goes in after the cape, your hands on top.</summary>
        static readonly EquipSlot[] Order = { EquipSlot.Cape, EquipSlot.Legs, EquipSlot.Boots, EquipSlot.Body, EquipSlot.Head, EquipSlot.Shield, EquipSlot.Weapon };
        /// <summary>Body clip suffix by covered parts (bit 1 head, 2 body, 4 legs); anim.py COVERS.</summary>
        static readonly string[] CoveredSuffix = { "", "_h", "_b", "_hb", "_l", "_hl", "_bl", "_hbl" };

        readonly AnimSprite[] sprites = new AnimSprite[Order.Length];
        readonly Clip[] clips = new Clip[Order.Length];
        readonly string[] worn = new string[Order.Length];
        readonly AnimSprite body, hands;
        Clip bodyClip, handClip;
        string gloves, fighting;
        int handStart;
        bool synced;

        public Fighter(int px)
        {
            pickingMode = PickingMode.Ignore;
            style.width = px;
            style.height = px;
            for (int i = 0; i < Order.Length; i++)
            {
                Add(sprites[i] = Layer(px));
                if (Order[i] == EquipSlot.Cape) Add(body = Layer(px));
            }
            Add(hands = Layer(px));
        }

        static AnimSprite Layer(int px) { return new AnimSprite(px, "combat-sprite", "combat-layer"); }

        /// <summary>Look the layers up again when what you wear (or the style it fights with) changes. Inside
        /// <see cref="Game.PreviewGearSet(string, Action)"/> it dresses in that set.</summary>
        public void Sync(Game game)
        {
            var s = game.State;
            string fights = CombatStyle.Of(game.Content, s), onHands = Gear.Worn(s, EquipSlot.Gloves);
            bool same = synced && fights == fighting && (object)onHands == (object)gloves;
            for (int i = 0; i < Order.Length; i++)
            {
                var id = Gear.Worn(s, Order[i]);
                if ((object)id == (object)worn[i]) continue;
                worn[i] = id;
                same = false;
            }
            if (same) return;
            synced = true;
            fighting = fights;
            gloves = onHands;

            string torso = Gear.Worn(s, EquipSlot.Body);
            int covered = 0;
            for (int i = 0; i < Order.Length; i++)
            {
                clips[i] = worn[i] != null ? Clip.Load("gear_" + worn[i]) : null;
                int part = Order[i] == EquipSlot.Head ? 1 : Order[i] == EquipSlot.Body ? 2 : Order[i] == EquipSlot.Legs ? 4 : 0;
                if (clips[i] != null) covered |= part;
                if ((part == 1 || part == 4) && worn[i] == torso) clips[i] = null; // an outfit: the body's layer shows it all
                Ui.Show(sprites[i], clips[i] != null);
            }
            bodyClip = Clip.Load("player_fight_body" + CoveredSuffix[covered]) ?? Clip.Load("player_fight_body");
            handClip = (gloves != null ? Clip.Load("glove_" + gloves) : null) ?? (torso != null ? Clip.Load("glove_" + torso) : null);
            handStart = handClip == null ? 0 : ArmFrames * Math.Max(0, Array.IndexOf(CombatStyle.Skills, fighting));
            if (handClip == null) handClip = Clip.Load("player_fight_" + fighting + "_arm");
        }

        /// <summary>Every layer at one moment: <paramref name="arm"/> in the arm layout, the rest follow (body layout).</summary>
        public void Show(int arm)
        {
            int still = arm < Idle ? 0 : arm - Idle;
            body.Show(bodyClip, still);
            hands.Show(handClip, handStart + arm);
            for (int i = 0; i < Order.Length; i++)
                if (clips[i] != null) sprites[i].Show(clips[i], Order[i] == EquipSlot.Weapon || Order[i] == EquipSlot.Shield ? arm : still);
        }

        /// <summary>The scene's light on you.</summary>
        public void Light(Color light)
        {
            body.style.unityBackgroundImageTintColor = light;
            hands.style.unityBackgroundImageTintColor = light;
            foreach (var s in sprites) s.style.unityBackgroundImageTintColor = light;
        }
    }
}
