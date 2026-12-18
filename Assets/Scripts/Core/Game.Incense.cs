using System;

namespace Lemrov
{
    // Devotion's censer (Incense.cs): one stick burns at a time and helps every pyre burn.
    public sealed partial class Game
    {
        /// <summary>The censer changed: a stick lit, put out or burnt out, or Auto-light switched (UI refresh).</summary>
        public event Action CenserChanged;

        void RaiseCenser() { if (CenserChanged != null) CenserChanged(); }

        /// <summary>Null if this incense can be lit now, else why not.</summary>
        public string CanLightIncense(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Incense == null) return "Not incense";
            var p = State.Censer;
            if (p.ItemId == itemId && p.Actions > 0) return "Already burning";
            if (!State.Bank.Has(itemId, 1)) return "None in your bank";
            return null;
        }

        /// <summary>Lights a stick from the bank. An untouched stick it replaces goes back to the bank; a started one is used up.</summary>
        public bool LightIncense(string itemId, out string reason)
        {
            reason = CanLightIncense(itemId);
            if (reason != null) return false;
            var p = State.Censer;
            RefundStick(p);
            p.ItemId = itemId;
            LightStick(p);
            InvalidateStats();
            RaiseCenser();
            return true;
        }

        /// <summary>Puts the censer out (an untouched stick goes back to the bank). Its Auto-light choice stays.</summary>
        public void PutOutIncense()
        {
            var p = State.Censer;
            if (p.ItemId == null) return;
            RefundStick(p);
            p.ItemId = null;
            InvalidateStats();
            RaiseCenser();
        }

        /// <summary>Auto-light: when a stick burns out, light the next one of the same incense from the bank.</summary>
        public void SetIncenseAuto(bool on)
        {
            if (State.Censer.Auto == on) return;
            State.Censer.Auto = on;
            RaiseCenser();
        }

        void RefundStick(CenserState p)
        {
            var it = p.ItemId != null ? Content.Item(p.ItemId) : null;
            if (it != null && it.Incense != null && p.Actions >= it.Incense.Actions) State.Bank.Add(p.ItemId, 1);
            p.Actions = 0;
        }

        bool LightStick(CenserState p)
        {
            var it = p.ItemId != null ? Content.Item(p.ItemId) : null;
            if (it == null || it.Incense == null || !State.Bank.TryRemove(p.ItemId, 1)) return false;
            p.Actions = it.Incense.Actions;
            State.Stats.Add(Stat.IncenseLit, 1);
            return true;
        }

        /// <summary>Before a Devotion action: an empty censer with Auto-light on lights its incense again if the bank has one
        /// (made since the last burnt out).</summary>
        internal void RefillIncense()
        {
            var p = State.Censer;
            if (p.ItemId == null || p.Actions > 0 || !p.Auto) return;
            if (!LightStick(p)) return;
            InvalidateStats();
            RaiseCenser();
        }

        /// <summary>After a Devotion action (a pyre burn or incense made): the lit stick loses a charge; when it burns out the next is lit if Auto-light is on.</summary>
        internal void SpendIncense()
        {
            var p = State.Censer;
            if (p.ItemId == null || p.Actions <= 0) return;
            State.Stats.Add(Stat.IncenseActions, 1);
            if (--p.Actions > 0) return;
            if (!p.Auto || !LightStick(p)) InvalidateStats(); // the bonus ends
            RaiseCenser();
        }

        /// <summary>The lit incense's effects (zeros when none is lit).</summary>
        IncenseDef LitIncense() { return Incense.Lit(Content, State) ?? noIncense; }

        static readonly IncenseDef noIncense = new IncenseDef();
    }
}
